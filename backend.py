import json
import faiss
import numpy as np
import pandas as pd
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from sentence_transformers import SentenceTransformer

# --- Global Variables ---
model = None
index = None
df = pd.DataFrame()

# --- Pydantic Models ---
class OccasionRequest(BaseModel):
    occasion: str
    top_k: int = 9

class ProductResponse(BaseModel):
    id: str
    name: str
    brand: str
    price: str
    mainImage: str
    description: str
    score: float

# --- Lifecycle & Indexing ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, index, df
    print("Loading model and dataset...")
    
    # 1. Load Model
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # 2. Load Data
    try:
        with open('products.json', 'r') as f:
            data = json.load(f)
        df = pd.DataFrame(data)
        df.fillna("", inplace=True)
    except FileNotFoundError:
        print("Error: products.json not found. Please ensure it is in the root directory.")
        yield
        return

    # 3. Create Searchable Text (Combine Name, Brand, Short Desc, and Desc)
    search_texts = (
        df['name'] + " " + 
        df['brand'] + " " + 
        df['shortDescription'] + " " + 
        df['description']
    )
    
    # 4. Generate Embeddings & Normalize (for Cosine Similarity)
    embeddings = model.encode(search_texts.tolist(), show_progress_bar=True)
    faiss.normalize_L2(embeddings)
    
    # 5. Build FAISS Index using Inner Product (equivalent to Cosine Sim on normalized vectors)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)
    
    print(f"Successfully indexed {len(df)} products.")
    yield
    print("Shutting down...")

# --- FastAPI Initialization ---
app = FastAPI(title="Occasion Recommendation API", lifespan=lifespan)

# --- Routes ---
@app.post("/recommend", response_model=List[ProductResponse])
def recommend_products(request: OccasionRequest):
    if index is None or df.empty:
        raise HTTPException(status_code=500, detail="Engine not initialized.")
        
    query = request.occasion.strip().lower()
    query_words = set(query.split()) # Get individual words like ['office', 'party']

    query_vec = model.encode([query])
    faiss.normalize_L2(query_vec)
    
    fetch_k = min(20, len(df))
    similarities, indices = index.search(query_vec, fetch_k)
    
    results = []
    for i in range(len(indices[0])):
        idx = indices[0][i]
        sim_score = float(similarities[0][i])
        row = df.iloc[idx]
        
        # --- Improved Hybrid Boosting ---
        boost = 0.0
        title_lower = str(row['name']).lower()
        
        # 1. Full Phrase Match (Big Boost)
        if query in title_lower:
            boost += 0.25
        else:
            # 2. Individual Word Match (Partial Boost)
            # If "office" is in "Office wears", give a small boost
            matched_words = [word for word in query_words if word in title_lower]
            boost += (len(matched_words) / len(query_words)) * 0.15

        final_score = sim_score + boost
        
        results.append({
            "id": str(row['id']),
            "name": str(row['name']),
            "brand": str(row['brand']),
            "price": str(row['price']),
            "mainImage": str(row['mainImage']),
            "description": str(row.get('shortDescription', row.get('description', ''))),
            "score": final_score
        })
        
    results = sorted(results, key=lambda x: x['score'], reverse=True)[:request.top_k]
    return results
# Occasion-Based Product Recommendation System

An intelligent, AI-powered recommendation engine that suggests relevant products from a catalog based on user-entered occasions (e.g., "Wedding," "Diwali," "Romantic Date"). This project uses **Semantic Search** to understand the intent behind a query rather than relying on simple keyword matching.

## 🚀 Features
- **Semantic Understanding**: Uses Deep Learning (Sentence Embeddings) to find conceptually related products (e.g., matching the intent of "Marriage" to "Wedding" products).
- **Hybrid Scoring**: Combines vector similarity with keyword-based boosting for high accuracy and relevance.
- **Vector Search Engine**: Implements **FAISS** (Facebook AI Similarity Search) for high-performance product retrieval.
- **Premium UI**: A polished, responsive e-commerce interface built with Streamlit featuring custom CSS grid layouts, hover animations, and an interactive "Quick View" pop-up modal.
- **FastAPI Backend**: A high-performance asynchronous API to handle recommendation requests.

---

## 🛠️ Tech Stack

**Backend (API & Logic):**
- **Python**: Core programming language.
- **FastAPI**: Modern web framework for the backend API.
- **Sentence-Transformers**: Used the `all-MiniLM-L6-v2` model for generating 384-dimensional text embeddings.
- **FAISS**: Local vector search library for efficient similarity searching.
- **Pandas**: For structured data processing.

**Frontend (UI):**
- **Streamlit**: For building the interactive web application.
- **Custom HTML/CSS**: Injected into Streamlit to provide a professional, e-commerce look and feel.
- **Requests**: For handling HTTP communication between frontend and backend.

---

## 🧠 Recommendation Logic & Design Decisions

This system implements a **Semantic Search Pipeline** to ensure users find products even when they don't use exact keywords:

1.  **Data Enrichment**: We combine `name`, `brand`, `shortDescription`, and `description` into a single "Search Vector" for every product to provide maximum context to the AI model.
2.  **Vectorization**: Using a pre-trained Transformer model, we convert product text into mathematical vectors. This allows the system to understand that "Romantic" is related to "Rose" or "Perfume."
3.  **Indexing**: These vectors are stored in a **FAISS Index**. FAISS allows us to perform "Nearest Neighbor" searches, which is significantly more powerful than traditional SQL `LIKE` queries.
4.  **Hybrid Scoring (Re-ranking)**:
    - **Base Score**: The Cosine Similarity between the user's occasion and the product.
    - **Keyword Boost**: If the user's exact keyword appears in the product title, we apply a **+20% boost**. This ensures that an explicit search for "Diwali" always puts "Diwali Hampers" at the absolute top of the results.

---
---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.9+
- `products.json` placed in the root directory

### 1. Install Dependencies
```bash
pip install fastapi uvicorn sentence-transformers faiss-cpu pandas streamlit requests
```

### 2. Run the Backend
```bash
uvicorn backend:app --reload
```
The Rest-API will be available at `http://localhost:8000`

### 3. Run the Frontend (in a separate terminal)
```bash
streamlit run frontend.py
```
The UI will open at `http://localhost:8501`

---

## 📡 API Usage

**Endpoint:** `POST /recommend`

**Request Body:**
```json
{
  "occasion": "Diwali",
  "top_k": 9
}
```

**Response:**
```json
[
  {
    "id": "123",
    "name": "Diwali Gift Hamper",
    "brand": "BrandName",
    "price": "499",
    "mainImage": "https://...",
    "description": "Premium festive hamper...",
    "score": 0.91
  }
]
```

---

import streamlit as st
import requests

# --- Configuration ---
API_URL = "http://localhost:8000/recommend"

st.set_page_config(
    page_title="Recommendation System",
    page_icon="🎁",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Pop-up Modal Function ---
# This runs when the "View Details" button is clicked
@st.dialog("🎁 Gift Details", width="large")
def show_product_details(product):
    # Two columns inside the pop-up: Image on left, text on right
    img_col, details_col = st.columns([1, 1.2])
    
    with img_col:
        # Full, uncropped image
        st.image(product['mainImage'], use_container_width=True)
        
    with details_col:
        st.title(product['name'])
        st.markdown(f"**Brand:** {product['brand']}")
        st.markdown(f"<h2 style='color: #10b981; margin-top: 0;'>₹{product['price']}</h2>", unsafe_allow_html=True)
        
        # Calculate match percentage again for the pop-up
        match_percentage = min(int((product['score'] / 1.2) * 100), 99)
        st.markdown(f"<span style='background-color: #ecfdf5; color: #059669; padding: 4px 10px; border-radius: 9999px; font-weight: bold;'>🎯 {match_percentage}% Match</span>", unsafe_allow_html=True)
        
        st.divider()
        st.markdown("### Description")
        # Full description shown here
        st.write(product.get('description', 'No description available for this item.'))


# --- Premium Custom CSS ---
st.markdown("""
    <style>
    /* Main Background & Fonts */
    .stApp {
        background-color: #f8f9fa;
    }
    
    /* Center the Hero Section */
    .hero-text {
        text-align: center;
        padding-top: 2rem;
        padding-bottom: 1rem;
    }
    .hero-title {
        font-size: 3rem;
        font-weight: 800;
        color: #111827;
        margin-bottom: 0px;
    }
    .hero-subtitle {
        font-size: 1.2rem;
        color: #6b7280;
        margin-bottom: 2rem;
    }

    /* Product Card Styling - ADJUSTED FOR BUTTON */
    .gift-card {
        background-color: #ffffff;
        border-radius: 16px 16px 0 0; /* Flat bottom so the button sits flush */
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        overflow: hidden;
        display: flex;
        flex-direction: column;
        height: 380px; /* Slightly shorter to make room for the button */
        border: 1px solid #f3f4f6;
        border-bottom: none;
    }
    .gift-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }
    
    /* Image Container (Forces uniform aspect ratio) */
    .card-img-container {
        height: 200px;
        width: 100%;
        overflow: hidden;
        background-color: #f3f4f6;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .card-img-container img {
        width: 100%;
        height: 100%;
        object-fit: cover; /* Prevents stretching */
    }

    /* Card Content */
    .card-content {
        padding: 1.25rem;
        display: flex;
        flex-direction: column;
        flex-grow: 1;
    }
    .brand-tag {
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #6366f1;
        font-weight: 600;
        margin-bottom: 0.25rem;
    }
    .product-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #111827;
        margin-bottom: 0.5rem;
        line-height: 1.3;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }
    .product-price {
        font-size: 1.4rem;
        font-weight: 800;
        color: #10b981;
        margin-bottom: 0.75rem;
    }
    .product-desc {
        font-size: 0.875rem;
        color: #6b7280;
        line-height: 1.5;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        flex-grow: 1;
    }
    </style>
""", unsafe_allow_html=True)

# --- Hero Section ---
st.markdown("""
    <div class="hero-text">
        <h1 class="hero-title">🎁 Occasion Based Product Recommendation System </h1>
        <p class="hero-subtitle">Find the perfect gift by analyzing our catalog based on your specific occasion.</p>
    </div>
""", unsafe_allow_html=True)

# --- Search Bar Centering ---
# 2, 3, 1, 2 makes the search bar shorter and keeps the button on the same line!
spacer1, search_col, btn_col, spacer2 = st.columns([2, 3, 1, 2])

with search_col:
    occasion = st.text_input(
        "Occasion Search", 
        label_visibility="collapsed", 
        placeholder="e.g., Diwali, Office Party, Anniversary..."
    )
with btn_col:
    search_button = st.button("✨ Discover Gifts", use_container_width=True, type="primary")

st.markdown("<br><hr style='border: 1px solid #f3f4f6;'><br>", unsafe_allow_html=True)

# --- Results Rendering ---
if search_button or occasion:
    if occasion.strip():
        with st.spinner(f"Analyzing catalog for {occasion}."):
            try:
                # Call FastAPI Backend
                response = requests.post(API_URL, json={"occasion": occasion, "top_k": 9})
                
                if response.status_code == 200:
                    results = response.json()
                    
                    if not results:
                        st.info("No matching products found. Try a different occasion.")
                    else:
                        st.markdown(f"### 🔥 Top Recommendations for **{occasion}**")
                        st.markdown("<br>", unsafe_allow_html=True)
                        
                        # Create a 3-column grid
                        cols = st.columns(3, gap="large")
                        
                        for index, product in enumerate(results):
                            match_percentage = min(int((product['score'] / 1.2) * 100), 99)
                            
                            desc = product.get('description', '')
                            if not desc:
                                desc = "Premium gift selected for your occasion."

                            # HTML Card (Now without the bottom rounded corners)
                            card_html = f"""
                            <div class="gift-card">
                                <div class="card-img-container">
                                    <img src="{product['mainImage']}" alt="{product['name']}">
                                </div>
                                <div class="card-content">
                                    <div class="brand-tag">{product['brand']}</div>
                                    <div class="product-title">{product['name']}</div>
                                    <div class="product-price">₹{product['price']}</div>
                                    <div class="match-badge">🎯 {match_percentage}% Match</div>
                                    <div class="product-desc">{desc}</div>
                                </div>
                            </div>
                            """
                            
                            with cols[index % 3]:
                                # 1. Render the Card
                                st.markdown(card_html, unsafe_allow_html=True)
                                
                                # 2. Render the Button flush against the bottom of the card
                                if st.button("🔍 View Details", key=f"btn_{product['id']}_{index}", use_container_width=True):
                                    show_product_details(product) # <-- This opens the pop-up!
                                
                                st.markdown("<br>", unsafe_allow_html=True) # Space before next row
                                
                else:
                    st.error(f"Backend Error: {response.status_code} - Ensure the FastAPI server is running.")
            except requests.exceptions.ConnectionError:
                st.error("Failed to connect to the backend. Please make sure `backend.py` is running on port 8000.")
    else:
        st.warning("Please enter an occasion to get recommendations.")
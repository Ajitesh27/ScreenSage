import streamlit as st
import os
import json
from pathlib import Path
import pandas as pd
from PIL import Image
import base64
from io import BytesIO

from complete_image_processor import ImageProcessor
from complete_search_engine import SearchEngine
from utils import save_uploaded_files, load_processed_data, save_processed_data

# Initialize session state
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = None
if 'search_engine' not in st.session_state:
    st.session_state.search_engine = None
if 'processing_complete' not in st.session_state:
    st.session_state.processing_complete = False

st.set_page_config(
    page_title="ScreenSage",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Professional CSS with seamless transitions
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
    }
    
    .upload-section {
        background: transparent;
        padding: 2rem 1rem;
        margin-bottom: 2rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .search-section {
        background: transparent;
        padding: 2rem 1rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .preview-container {
        background: transparent;
        padding: 1.5rem 0;
        margin: 1.5rem 0;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .result-card {
        background: transparent;
        padding: 1.5rem 0;
        margin-bottom: 2rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        border-bottom: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .result-card:hover {
        transform: translateY(-2px);
        border-bottom: 1px solid rgba(255, 255, 255, 0.4);
    }
    
    .confidence-high {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 25px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 0.75rem;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .confidence-high:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
    }
    
    .confidence-medium {
        background: linear-gradient(135deg, #a855f7 0%, #9333ea 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 25px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 0.75rem;
        box-shadow: 0 4px 15px rgba(168, 85, 247, 0.3);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .confidence-medium:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(168, 85, 247, 0.4);
    }
    
    .confidence-low {
        background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 25px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 0.75rem;
        box-shadow: 0 4px 15px rgba(139, 92, 246, 0.3);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .confidence-low:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(139, 92, 246, 0.4);
    }
    
    .main-title {
        color: white;
        text-align: center;
        font-size: 3.5rem;
        font-weight: 700;
        margin-bottom: 1rem;
        font-family: 'Inter', sans-serif;
        letter-spacing: -0.02em;
        text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        animation: fadeInUp 1s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .subtitle {
        text-align: center;
        color: rgba(255, 255, 255, 0.9);
        font-size: 1.2rem;
        margin-bottom: 3rem;
        font-weight: 400;
        line-height: 1.6;
        animation: fadeInUp 1s cubic-bezier(0.4, 0, 0.2, 1) 0.2s both;
    }
    
    .section-header {
        color: white;
        font-weight: 600;
        font-size: 1.5rem;
        margin-bottom: 1.5rem;
        position: relative;
        padding-bottom: 0.5rem;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
    }
    
    .section-header::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 0;
        width: 60px;
        height: 3px;
        background: rgba(255, 255, 255, 0.8);
        border-radius: 2px;
        transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .section-header:hover::after {
        width: 120px;
        background: rgba(255, 255, 255, 1);
    }
    
    .stats-container {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        padding: 1rem;
        border-radius: 25px;
        text-align: center;
        margin: 1.5rem 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        color: white;
        font-weight: 500;
    }
    
    .stats-container:hover {
        background: rgba(255, 255, 255, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.3);
        transform: translateY(-2px);
    }
    
    /* Smooth transitions for Streamlit components */
    .stButton > button {
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        border-radius: 25px;
        border: 2px solid rgba(255, 255, 255, 0.3);
        font-weight: 500;
        padding: 0.6rem 1.5rem;
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        color: white;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        background: rgba(255, 255, 255, 0.2);
        border: 2px solid rgba(255, 255, 255, 0.5);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
    }
    
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 2px solid rgba(255, 255, 255, 0.3);
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        color: white;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .stTextInput > div > div > input::placeholder {
        color: rgba(255, 255, 255, 0.7);
    }
    
    .stTextInput > div > div > input:focus {
        border-color: rgba(255, 255, 255, 0.8);
        background: rgba(255, 255, 255, 0.15);
        box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.1);
        transform: translateY(-1px);
    }
    
    .stSelectbox > div > div > div {
        border-radius: 12px;
        border: 2px solid rgba(255, 255, 255, 0.3);
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    /* Image hover effects */
    .stImage > img {
        border-radius: 12px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        border: 2px solid rgba(255, 255, 255, 0.2);
    }
    
    .stImage > img:hover {
        transform: scale(1.05);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.4);
        border: 2px solid rgba(255, 255, 255, 0.4);
    }
    
    /* Progress bar styling */
    .stProgress > div > div > div > div {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }
    
    /* Loading spinner */
    .stSpinner {
        color: #667eea;
    }
    
    /* File uploader styling */
    .stFileUploader > div > div {
        border-radius: 15px;
        border: 2px dashed rgba(255, 255, 255, 0.5);
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .stFileUploader > div > div:hover {
        border-color: rgba(255, 255, 255, 0.8);
        background: rgba(255, 255, 255, 0.15);
        transform: translateY(-2px);
    }
    
    /* File uploader styling for glass-morphism */
    .stFileUploader > div > div {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(10px) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    .stFileUploader > div > div:hover {
        background: rgba(255, 255, 255, 0.15) !important;
        border-color: rgba(255, 255, 255, 0.3) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3) !important;
    }
    
    .stFileUploader label {
        color: white !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
    }
    
    /* Text input styling for glass-morphism */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        color: white !important;
        font-size: 1.1rem !important;
        padding: 0.75rem 1rem !important;
        backdrop-filter: blur(10px) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    .stTextInput > div > div > input:focus {
        background: rgba(255, 255, 255, 0.15) !important;
        border-color: rgba(255, 255, 255, 0.4) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4) !important;
        outline: none !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: rgba(255, 255, 255, 0.6) !important;
    }
    
    .stTextInput label {
        color: white !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
        margin-bottom: 0.75rem !important;
    }
    
    /* Button styling for glass-morphism */
    .stButton > button {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        color: white !important;
        font-weight: 600 !important;
        backdrop-filter: blur(10px) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        padding: 0.75rem 1.5rem !important;
    }
    
    .stButton > button:hover {
        background: rgba(255, 255, 255, 0.15) !important;
        border-color: rgba(255, 255, 255, 0.3) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4) !important;
    }
    
    .stButton > button:active {
        transform: translateY(0px) !important;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-title">📱 ScreenSage</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Your intelligent screenshot companion - search your visual memories with AI-powered analysis</p>', unsafe_allow_html=True)

# Check for API keys
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
openai_api_key = os.getenv("OPENAI_API_KEY")

if not anthropic_api_key and not openai_api_key:
    st.error("API key required. Please set either ANTHROPIC_API_KEY or OPENAI_API_KEY environment variable.")
    st.stop()

# Initialize processor with available API key
image_processor = ImageProcessor(anthropic_api_key=anthropic_api_key, openai_api_key=openai_api_key)

# API configured - no need to show which one

# Upload Section with improved styling
st.markdown('<div class="upload-section">', unsafe_allow_html=True)
st.markdown('<h2 class="section-header">📤 Upload Screenshots</h2>', unsafe_allow_html=True)

uploaded_files = st.file_uploader(
    "Choose screenshot files",
    type=['png', 'jpg', 'jpeg', 'webp'],
    accept_multiple_files=True,
    help="Upload your screenshot collection. Supported formats: PNG, JPG, JPEG, WEBP"
)
if uploaded_files:
    st.info(f"{len(uploaded_files)} files uploaded")
    # Mark that user has uploaded files in this session
    st.session_state.user_uploaded_files = True
    
    # Show image previews - small thumbnails with expand functionality
    st.markdown('<div class="preview-container">', unsafe_allow_html=True)
    st.markdown('<p style="color: white; font-weight: 600; font-size: 1.1rem; margin-bottom: 1rem;">📸 Preview</p>', unsafe_allow_html=True)
    
    # Create a compact grid layout with smaller columns
    num_per_row = 6
    rows_needed = (len(uploaded_files) + num_per_row - 1) // num_per_row
    
    for row in range(rows_needed):
        start_idx = row * num_per_row
        end_idx = min(start_idx + num_per_row, len(uploaded_files))
        files_in_row = uploaded_files[start_idx:end_idx]
        
        cols = st.columns(len(files_in_row))
        for i, uploaded_file in enumerate(files_in_row):
            with cols[i]:
                image = Image.open(uploaded_file)
                # Use container width with many columns for small size but preserve expand
                st.image(image, caption=uploaded_file.name, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Process uploaded files automatically
    # Create a unique identifier for this set of uploads
    upload_key = str(hash(tuple(sorted([f.name for f in uploaded_files]))))
    
    if f'processed_{upload_key}' not in st.session_state:
        st.info("Processing screenshots...")
        
        # Create temp directory for uploaded files
        temp_dir = Path("temp_uploads")
        temp_dir.mkdir(exist_ok=True)
        
        # Save uploaded files
        file_paths = save_uploaded_files(uploaded_files, temp_dir)
        
        # Initialize progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        results_container = st.container()
        
        processed_images = []
        total_files = len(file_paths)
        
        for i, file_path in enumerate(file_paths):
            try:
                status_text.text(f"Processing {file_path.name}... ({i+1}/{total_files})")
                
                # Process image
                result = image_processor.process_image(file_path)
                if result:
                    processed_images.append(result)
                    
                    # Show progress
                    with results_container:
                        st.write(f"✓ Processed: **{file_path.name}**")
                
            except Exception as e:
                st.error(f"Error processing {file_path.name}: {str(e)}")
            
            # Update progress
            progress_bar.progress((i + 1) / total_files)
        
        if processed_images:
            # Create persistent data directory and copy images there
            data_dir = Path("data")
            data_dir.mkdir(exist_ok=True)
            images_dir = data_dir / "images"
            images_dir.mkdir(exist_ok=True)
            
            # Copy images to persistent location and update file paths
            for img_data in processed_images:
                original_path = Path(img_data['file_path'])
                persistent_path = images_dir / original_path.name
                
                # Copy image to persistent location
                import shutil
                shutil.copy2(original_path, persistent_path)
                
                # Update the file path in the data
                img_data['file_path'] = str(persistent_path)
            
            # Save processed data
            save_processed_data(processed_images)
            st.session_state.processed_data = processed_images
            st.session_state.processing_complete = True
            
            # Initialize search engine
            st.session_state.search_engine = SearchEngine(processed_images)
            
            # Clear processing status
            status_text.empty()
            progress_bar.empty()
            results_container.empty()
            
            # Mark this set as processed
            st.session_state[f'processed_{upload_key}'] = True
            
            # Show success message
            st.markdown(f'<div class="stats-container"><strong>✅ Successfully processed {len(processed_images)} screenshots!</strong></div>', unsafe_allow_html=True)
            
            # Clean up temp files and directory
            import shutil
            try:
                shutil.rmtree(temp_dir)
            except Exception as e:
                print(f"Warning: Could not clean up temp directory: {e}")
        else:
            st.error("No images were successfully processed.")
    else:
        st.markdown('<div class="stats-container"><strong>✅ Screenshots already processed and ready for search!</strong></div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Search section with improved styling
st.markdown('<div class="search-section">', unsafe_allow_html=True)
st.markdown('<h2 class="section-header">🔍 Search Your Screenshots</h2>', unsafe_allow_html=True)

# Load existing data if available but don't show success message until user uploads
if st.session_state.processed_data is None:
    existing_data = load_processed_data()
    if existing_data:
        st.session_state.processed_data = existing_data
        st.session_state.search_engine = SearchEngine(existing_data)
        st.session_state.processing_complete = True
        # Mark that we loaded existing data, not user uploaded
        st.session_state.loaded_existing = True

# Only show the ready message if user has uploaded files or if they have existing data and have interacted
if not st.session_state.processing_complete:
    st.info("Please upload and process screenshots first above.")
elif st.session_state.get('user_uploaded_files', False) or not st.session_state.get('loaded_existing', False):
    st.markdown(f'<div class="stats-container"><strong>🎯 {len(st.session_state.processed_data)} screenshots ready for search</strong></div>', unsafe_allow_html=True)
    
    # Search interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        query = st.text_input(
            "Enter your search query",
            placeholder="e.g., 'error message about authentication' or 'screenshot with blue button'",
            help="Search for text content, visual elements, colors, UI components, or any combination"
        )
    
    with col2:
        search_button = st.button("Search", type="primary")
    
    # Generate example queries based on uploaded content
    st.markdown("**Example queries:**")
    
    # Generate dynamic example queries based on processed data
    example_queries = []
    if st.session_state.processed_data:
        # Extract key terms from visual descriptions and OCR text
        content_keywords = set()
        for item in st.session_state.processed_data:
            # Extract key terms from visual description
            desc = item.get('visual_description', '').lower()
            ocr = item.get('ocr_text', '').lower()
            
            # Look for common UI elements and content types
            if 'button' in desc:
                content_keywords.add("button")
            if 'flight' in desc or 'flight' in ocr:
                content_keywords.add("flight booking")
            if 'price' in desc or '$' in ocr:
                content_keywords.add("pricing")
            if 'orange' in desc:
                content_keywords.add("orange elements")
            if 'logo' in desc:
                content_keywords.add("logo")
            if 'booking' in desc or 'booking' in ocr:
                content_keywords.add("booking interface")
            if 'travel' in desc or 'travel' in ocr:
                content_keywords.add("travel")
            if 'chicago' in ocr.lower() or 'san francisco' in ocr.lower():
                content_keywords.add("Chicago to San Francisco")
        
        # Create relevant example queries
        if 'flight booking' in content_keywords:
            example_queries.append("flight booking screen")
        if 'pricing' in content_keywords:
            example_queries.append("price comparison")
        if 'orange elements' in content_keywords:
            example_queries.append("orange buttons")
        if 'Chicago to San Francisco' in content_keywords:
            example_queries.append("Chicago San Francisco flight")
        if 'booking interface' in content_keywords:
            example_queries.append("booking options")
        if 'travel' in content_keywords:
            example_queries.append("travel website")
    
    # Fallback to generic queries if no specific content detected
    if not example_queries:
        example_queries = [
            "error message about auth",
            "screenshot with blue button", 
            "login screen",
            "chart or graph",
            "red error text",
            "settings page"
        ]
    
    # Limit to 6 queries max
    example_queries = example_queries[:6]
    
    cols = st.columns(3)
    for i, example in enumerate(example_queries):
        with cols[i % 3]:
            if st.button(f"{example}", key=f"example_{i}"):
                query = example
                search_button = True
    
    # Perform search
    if search_button and query and st.session_state.search_engine:
        with st.spinner("Searching..."):
            results = st.session_state.search_engine.search(query, top_k=5)
        
        if results:
            st.subheader(f"Top {len(results)} Results")
            
            for i, result in enumerate(results, 1):
                st.markdown(f'<div class="result-card">', unsafe_allow_html=True)
                st.markdown(f'<p style="color: white; font-weight: 600; font-size: 1.1rem; margin-bottom: 1rem;">🎯 Result #{i}</p>', unsafe_allow_html=True)
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                        # Display filename and image directly
                        st.markdown(f'<p style="color: white; font-weight: 600; margin-bottom: 0.5rem;">📄 {result["filename"]}</p>', unsafe_allow_html=True)
                        image_displayed = False
                        
                        # Try original file path first
                        if os.path.exists(result['file_path']):
                            try:
                                img = Image.open(result['file_path'])
                                st.image(img, use_container_width=True)
                                image_displayed = True
                            except Exception as e:
                                st.error(f"Error loading image: {e}")
                        
                        # Try looking in data/images directory if original path doesn't work
                        if not image_displayed:
                            data_images_path = Path("data") / "images" / result['filename']
                            if data_images_path.exists():
                                try:
                                    img = Image.open(data_images_path)
                                    st.image(img, use_container_width=True)
                                    image_displayed = True
                                except Exception as e:
                                    st.error(f"Error loading image from data/images: {e}")
                        
                        # Also try data directory directly
                        if not image_displayed:
                            data_path = Path("data") / result['filename']
                            if data_path.exists():
                                try:
                                    img = Image.open(data_path)
                                    st.image(img, use_container_width=True)
                                    image_displayed = True
                                except Exception as e:
                                    st.error(f"Error loading image from data directory: {e}")
                        
                        # If still no image, show placeholder
                        if not image_displayed:
                            st.error(f"Image not found: {result['filename']}")
                            st.info("Image may have been deleted or moved. Try re-uploading and processing the screenshots.")
                    
                with col2:
                    # Display confidence score with styled badge
                    confidence = result.get('confidence', 0)
                    confidence_pct = confidence * 100
                    
                    if confidence_pct >= 70:
                        badge_class = "confidence-high"
                    elif confidence_pct >= 40:
                        badge_class = "confidence-medium"
                    else:
                        badge_class = "confidence-low"
                    
                    st.markdown(f'<span class="{badge_class}">🎯 {confidence_pct:.1f}% Match</span>', unsafe_allow_html=True)
                    
                    # Display image description
                    st.markdown("**📝 Description:**", unsafe_allow_html=True)
                    description = result['visual_description'][:400] + "..." if len(result['visual_description']) > 400 else result['visual_description']
                    st.markdown(f'<p style="color: rgba(255, 255, 255, 0.9); line-height: 1.6;">{description}</p>', unsafe_allow_html=True)
                
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align: center; padding: 2rem; color: rgba(255, 255, 255, 0.8);"><h3 style="color: white; font-weight: 300;">🔍 No matching screenshots found</h3><p style="color: rgba(255, 255, 255, 0.7);">Try different keywords or check your query</p></div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown('<div style="text-align: center; color: rgba(255, 255, 255, 0.7); padding: 1rem;"><strong>📱 ScreenSage</strong> - Your intelligent screenshot companion</div>', unsafe_allow_html=True)
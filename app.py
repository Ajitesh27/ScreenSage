import streamlit as st
import os
import json
from pathlib import Path
import pandas as pd
from PIL import Image
import base64
from io import BytesIO

from image_processor import ImageProcessor
from search_engine import SearchEngine
from utils import save_uploaded_files, load_processed_data, save_processed_data

# Initialize session state
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = None
if 'search_engine' not in st.session_state:
    st.session_state.search_engine = None
if 'processing_complete' not in st.session_state:
    st.session_state.processing_complete = False

st.set_page_config(
    page_title="Visual Memory Search",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 Visual Memory Search")
st.markdown("Search your screenshot history using natural language queries for both text content and visual elements.")

# Check for Anthropic API key
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
if not anthropic_api_key:
    st.error("⚠️ Anthropic API key not found. Please set the ANTHROPIC_API_KEY environment variable.")
    st.stop()

# Initialize processors
image_processor = ImageProcessor(anthropic_api_key)

# Create tabs
tab1, tab2 = st.tabs(["📁 Upload & Process", "🔍 Search"])

with tab1:
    st.header("Upload Screenshots")
    
    uploaded_files = st.file_uploader(
        "Choose screenshot files",
        type=['png', 'jpg', 'jpeg', 'webp'],
        accept_multiple_files=True,
        help="Upload your screenshot collection. Supported formats: PNG, JPG, JPEG, WEBP"
    )
    
    if uploaded_files:
        st.info(f"📸 {len(uploaded_files)} files uploaded")
        
        if st.button("🚀 Process Screenshots", type="primary"):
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
                            col1, col2 = st.columns([1, 3])
                            with col1:
                                # Display thumbnail
                                img = Image.open(file_path)
                                img.thumbnail((150, 150))
                                st.image(img, caption=file_path.name)
                            with col2:
                                st.write(f"**Text found:** {result['ocr_text'][:100]}..." if result['ocr_text'] else "No text detected")
                                st.write(f"**Visual description:** {result['visual_description'][:100]}...")
                    
                except Exception as e:
                    st.error(f"Error processing {file_path.name}: {str(e)}")
                
                # Update progress
                progress_bar.progress((i + 1) / total_files)
            
            if processed_images:
                # Save processed data
                save_processed_data(processed_images)
                st.session_state.processed_data = processed_images
                st.session_state.processing_complete = True
                
                # Initialize search engine
                st.session_state.search_engine = SearchEngine(processed_images)
                
                status_text.text("✅ Processing complete!")
                st.success(f"🎉 Successfully processed {len(processed_images)} screenshots!")
                
                # Clean up temp files
                for file_path in file_paths:
                    file_path.unlink(missing_ok=True)
                temp_dir.rmdir()
            else:
                st.error("❌ No images were successfully processed.")

with tab2:
    st.header("Search Your Screenshots")
    
    # Load existing data if available
    if st.session_state.processed_data is None:
        existing_data = load_processed_data()
        if existing_data:
            st.session_state.processed_data = existing_data
            st.session_state.search_engine = SearchEngine(existing_data)
            st.session_state.processing_complete = True
    
    if not st.session_state.processing_complete:
        st.info("📋 Please upload and process screenshots first in the 'Upload & Process' tab.")
    else:
        st.success(f"📊 {len(st.session_state.processed_data)} screenshots ready for search")
        
        # Search interface
        col1, col2 = st.columns([3, 1])
        
        with col1:
            query = st.text_input(
                "Enter your search query",
                placeholder="e.g., 'error message about authentication' or 'screenshot with blue button'",
                help="Search for text content, visual elements, colors, UI components, or any combination"
            )
        
        with col2:
            search_button = st.button("🔍 Search", type="primary")
        
        # Example queries
        st.markdown("**Example queries:**")
        example_queries = [
            "error message about auth",
            "screenshot with blue button",
            "login screen",
            "chart or graph",
            "red error text",
            "settings page"
        ]
        
        cols = st.columns(3)
        for i, example in enumerate(example_queries):
            with cols[i % 3]:
                if st.button(f"💡 {example}", key=f"example_{i}"):
                    query = example
                    search_button = True
        
        # Perform search
        if search_button and query and st.session_state.search_engine:
            with st.spinner("Searching..."):
                results = st.session_state.search_engine.search(query, top_k=5)
            
            if results:
                st.subheader(f"🎯 Top {len(results)} Results")
                
                for i, result in enumerate(results, 1):
                    with st.container():
                        st.markdown(f"### Result #{i} (Confidence: {result['confidence']:.2f})")
                        
                        col1, col2 = st.columns([1, 2])
                        
                        with col1:
                            # Display image
                            if os.path.exists(result['file_path']):
                                img = Image.open(result['file_path'])
                                st.image(img, caption=result['filename'], use_column_width=True)
                            else:
                                st.error("Image file not found")
                        
                        with col2:
                            # Display match details
                            st.write(f"**Filename:** {result['filename']}")
                            
                            if result.get('text_match'):
                                st.write("**📝 Text Content:**")
                                st.write(result['ocr_text'][:300] + "..." if len(result['ocr_text']) > 300 else result['ocr_text'])
                            
                            if result.get('visual_match'):
                                st.write("**👁️ Visual Description:**")
                                st.write(result['visual_description'][:300] + "..." if len(result['visual_description']) > 300 else result['visual_description'])
                            
                            # Match explanation
                            st.write(f"**🎯 Match Type:** {result.get('match_type', 'Combined')}")
                        
                        st.divider()
            else:
                st.warning("🤷 No matching screenshots found. Try different keywords or check your query.")

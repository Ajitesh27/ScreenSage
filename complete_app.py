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
    page_title="Visual Memory Search",
    layout="wide"
)

st.title("Visual Memory Search")
st.markdown("Search your screenshot history using natural language queries for both text content and visual elements.")

# Check for API keys
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
openai_api_key = os.getenv("OPENAI_API_KEY")

if not anthropic_api_key and not openai_api_key:
    st.error("⚠️ API key required. Please set either ANTHROPIC_API_KEY or OPENAI_API_KEY environment variable.")
    st.stop()

# Initialize processor with available API key
image_processor = ImageProcessor(anthropic_api_key=anthropic_api_key, openai_api_key=openai_api_key)

# Show which API is being used
if anthropic_api_key:
    st.success("Using Anthropic Claude for visual analysis")
elif openai_api_key:
    st.success("Using OpenAI GPT-4 for visual analysis")

# Create tabs
tab1, tab2 = st.tabs(["Upload & Process", "Search"])

with tab1:
    st.header("Upload Screenshots")
    
    uploaded_files = st.file_uploader(
        "Choose screenshot files",
        type=['png', 'jpg', 'jpeg', 'webp'],
        accept_multiple_files=True,
        help="Upload your screenshot collection. Supported formats: PNG, JPG, JPEG, WEBP"
    )
    
    if uploaded_files:
        st.info(f"{len(uploaded_files)} files uploaded")
        
        # Show preview
        cols = st.columns(min(len(uploaded_files), 4))
        for i, uploaded_file in enumerate(uploaded_files[:4]):
            with cols[i]:
                image = Image.open(uploaded_file)
                st.image(image, caption=uploaded_file.name, width=150)
        
        if len(uploaded_files) > 4:
            st.write(f"... and {len(uploaded_files) - 4} more files")
        
        if st.button("Process Screenshots", type="primary"):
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
                
                status_text.text("Processing complete!")
                st.success(f"Successfully processed {len(processed_images)} screenshots!")
                
                # Clean up temp files
                for file_path in file_paths:
                    file_path.unlink(missing_ok=True)
                temp_dir.rmdir()
            else:
                st.error("No images were successfully processed.")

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
        st.info("Please upload and process screenshots first in the 'Upload & Process' tab.")
    else:
        st.success(f"{len(st.session_state.processed_data)} screenshots ready for search")
        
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
                    with st.container():
                        st.markdown(f"### Result #{i} (Confidence: {result['confidence']:.2f})")
                        
                        col1, col2 = st.columns([1, 2])
                        
                        with col1:
                            # Display image - try multiple approaches to find the image
                            image_displayed = False
                            
                            # Try original file path first
                            if os.path.exists(result['file_path']):
                                try:
                                    img = Image.open(result['file_path'])
                                    st.image(img, caption=result['filename'], use_container_width=True)
                                    image_displayed = True
                                except Exception as e:
                                    st.error(f"Error loading image: {e}")
                            
                            # Try looking in data/images directory if original path doesn't work
                            if not image_displayed:
                                data_images_path = Path("data") / "images" / result['filename']
                                if data_images_path.exists():
                                    try:
                                        img = Image.open(data_images_path)
                                        st.image(img, caption=result['filename'], use_container_width=True)
                                        image_displayed = True
                                    except Exception as e:
                                        st.error(f"Error loading image from data/images: {e}")
                            
                            # Also try data directory directly
                            if not image_displayed:
                                data_path = Path("data") / result['filename']
                                if data_path.exists():
                                    try:
                                        img = Image.open(data_path)
                                        st.image(img, caption=result['filename'], use_container_width=True)
                                        image_displayed = True
                                    except Exception as e:
                                        st.error(f"Error loading image from data directory: {e}")
                            
                            # If still no image, show placeholder
                            if not image_displayed:
                                st.error(f"Image not found: {result['filename']}")
                                st.info("Image may have been deleted or moved. Try re-uploading and processing the screenshots.")
                        
                        with col2:
                            # Display match details
                            st.write(f"**Filename:** {result['filename']}")
                            
                            if result.get('text_match'):
                                st.write("**Text Content:**")
                                st.write(result['ocr_text'][:300] + "..." if len(result['ocr_text']) > 300 else result['ocr_text'])
                            
                            if result.get('visual_match'):
                                st.write("**Visual Description:**")
                                st.write(result['visual_description'][:300] + "..." if len(result['visual_description']) > 300 else result['visual_description'])
                            
                            # Match explanation
                            st.write(f"**Match Type:** {result.get('match_type', 'Combined')}")
                        
                        st.divider()
            else:
                st.warning("No matching screenshots found. Try different keywords or check your query.")

# Footer
st.markdown("---")
st.markdown("**Visual Memory Search** - Powered by AI vision and semantic search")
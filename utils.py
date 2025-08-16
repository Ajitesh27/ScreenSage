import os
import json
import shutil
from pathlib import Path
from PIL import Image

def save_uploaded_files(uploaded_files, temp_dir):
    """Save uploaded files to temporary directory"""
    file_paths = []
    
    for uploaded_file in uploaded_files:
        # Create file path
        file_path = temp_dir / uploaded_file.name
        
        # Write file
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        file_paths.append(file_path)
    
    return file_paths

def save_processed_data(processed_images, filename="processed_data.json"):
    """Save processed image data to JSON file"""
    try:
        # Create data directory
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        
        # Prepare data for JSON serialization
        json_data = []
        for img_data in processed_images:
            json_data.append({
                'file_path': img_data['file_path'],
                'filename': img_data['filename'],
                'ocr_text': img_data['ocr_text'],
                'visual_description': img_data['visual_description'],
                'combined_content': img_data['combined_content'],
                'file_size': img_data['file_size']
            })
        
        # Save to JSON file
        json_path = data_dir / filename
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        
        print(f"Processed data saved to {json_path}")
        return True
        
    except Exception as e:
        print(f"Error saving processed data: {str(e)}")
        return False

def load_processed_data(filename="processed_data.json"):
    """Load processed image data from JSON file"""
    try:
        data_dir = Path("data")
        json_path = data_dir / filename
        
        if not json_path.exists():
            return None
        
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Loaded {len(data)} processed images from {json_path}")
        return data
        
    except Exception as e:
        print(f"Error loading processed data: {str(e)}")
        return None

def validate_image_file(file_path):
    """Validate if file is a supported image format"""
    try:
        with Image.open(file_path) as img:
            # Check if it's a valid image
            img.verify()
        
        # Check file extension
        valid_extensions = {'.png', '.jpg', '.jpeg', '.webp'}
        return file_path.suffix.lower() in valid_extensions
        
    except Exception:
        return False

def get_image_info(file_path):
    """Get basic information about an image file"""
    try:
        with Image.open(file_path) as img:
            return {
                'width': img.width,
                'height': img.height,
                'format': img.format,
                'mode': img.mode,
                'size_bytes': os.path.getsize(file_path)
            }
    except Exception:
        return None

def cleanup_temp_files(temp_dir):
    """Clean up temporary files and directories"""
    try:
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
        return True
    except Exception as e:
        print(f"Error cleaning up temp files: {str(e)}")
        return False

def create_thumbnail(image_path, thumbnail_size=(150, 150)):
    """Create a thumbnail of an image"""
    try:
        with Image.open(image_path) as img:
            img.thumbnail(thumbnail_size, Image.Resampling.LANCZOS)
            return img.copy()
    except Exception as e:
        print(f"Error creating thumbnail for {image_path}: {str(e)}")
        return None

def estimate_processing_time(num_files):
    """Estimate processing time based on number of files"""
    # Rough estimates: OCR ~2s, Vision API ~3s per image
    estimated_seconds = num_files * 5
    
    if estimated_seconds < 60:
        return f"~{estimated_seconds} seconds"
    elif estimated_seconds < 3600:
        minutes = estimated_seconds // 60
        return f"~{minutes} minutes"
    else:
        hours = estimated_seconds // 3600
        minutes = (estimated_seconds % 3600) // 60
        return f"~{hours}h {minutes}m"

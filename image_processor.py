import os
import json
import base64
from pathlib import Path
from PIL import Image
import pytesseract
import anthropic
from io import BytesIO

class ImageProcessor:
    def __init__(self, anthropic_api_key):
        self.anthropic_client = anthropic.Anthropic(api_key=anthropic_api_key)
    
    def extract_text_ocr(self, image_path):
        """Extract text from image using OCR (Tesseract)"""
        try:
            # Open and process image
            image = Image.open(image_path)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Extract text using pytesseract
            text = pytesseract.image_to_string(image, lang='eng')
            
            # Clean up text
            text = ' '.join(text.split())  # Remove extra whitespace
            return text.strip()
            
        except Exception as e:
            print(f"OCR extraction failed for {image_path}: {str(e)}")
            return ""
    
    def generate_visual_description(self, image_path):
        """Generate visual description using Anthropic Claude Vision API"""
        try:
            # Load and encode image
            with open(image_path, "rb") as image_file:
                image_data = image_file.read()
            
            # Convert to base64
            base64_image = base64.b64encode(image_data).decode('utf-8')
            
            # Determine image format
            image_format = "image/jpeg"
            if image_path.suffix.lower() == ".png":
                image_format = "image/png"
            elif image_path.suffix.lower() == ".webp":
                image_format = "image/webp"
            
            # Create prompt for screenshot analysis
            prompt = """Analyze this screenshot image and provide a detailed description focusing on:

1. UI elements (buttons, forms, menus, navigation)
2. Colors and visual design
3. Text content and layout
4. Any error messages or notifications
5. Application type or context
6. Visual hierarchy and structure

Provide a comprehensive description that would help someone search for this screenshot later using natural language queries."""

            # Use Anthropic Claude 3.5 Sonnet with vision capabilities
            response = self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": image_format,
                                    "data": base64_image
                                }
                            }
                        ]
                    }
                ]
            )
            
            return response.content[0].text.strip()
            
        except Exception as e:
            print(f"Visual description generation failed for {image_path}: {str(e)}")
            return ""
    
    def process_image(self, image_path):
        """Process a single image: extract text and generate visual description"""
        try:
            # Validate image file
            if not os.path.exists(image_path):
                return None
            
            # Extract text using OCR
            ocr_text = self.extract_text_ocr(image_path)
            
            # Generate visual description
            visual_description = self.generate_visual_description(image_path)
            
            # Combine text and visual content for search
            combined_content = f"{ocr_text} {visual_description}".strip()
            
            result = {
                'file_path': str(image_path),
                'filename': image_path.name,
                'ocr_text': ocr_text,
                'visual_description': visual_description,
                'combined_content': combined_content,
                'file_size': os.path.getsize(image_path)
            }
            
            return result
            
        except Exception as e:
            print(f"Error processing image {image_path}: {str(e)}")
            return None
    
    def batch_process_images(self, image_paths, progress_callback=None):
        """Process multiple images in batch"""
        results = []
        total = len(image_paths)
        
        for i, image_path in enumerate(image_paths):
            if progress_callback:
                progress_callback(i, total, image_path.name)
            
            result = self.process_image(image_path)
            if result:
                results.append(result)
        
        return results

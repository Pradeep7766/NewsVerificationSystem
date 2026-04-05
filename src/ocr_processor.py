"""
OCR Module - Extract text from images using Tesseract
"""

import pytesseract
from PIL import Image
import io
from typing import Dict, Any

class OCRProcessor:
    """Extract text from images using Tesseract OCR"""
    
    def __init__(self):
        """Initialize OCR processor"""
        self.tesseract_available = False
        try:
            # Test if tesseract is available
            pytesseract.get_tesseract_version()
            self.tesseract_available = True
            print("✓ Tesseract OCR is available")
        except Exception as e:
            print(f"⚠ Warning: Tesseract OCR not found. Please install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki")
            print(f"  Error: {e}")
    
    def extract_text_from_image(self, image_file) -> Dict[str, Any]:
        """
        Extract text from an image file
        
        Args:
            image_file: File object or file path
            
        Returns:
            Dict with extracted text and metadata
        """
        # Check if Tesseract is available
        if not self.tesseract_available:
            return {
                'error': 'Tesseract OCR is not installed. Please install it from: https://github.com/UB-Mannheim/tesseract/wiki'
            }
        
        try:
            # Open image
            if isinstance(image_file, str):
                # File path
                image = Image.open(image_file)
            else:
                # File object (from Flask upload)
                image = Image.open(io.BytesIO(image_file.read()))
            
            # Convert to RGB if necessary (for PNG with transparency, etc.)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Extract text using Tesseract
            extracted_text = pytesseract.image_to_string(image)
            
            if not extracted_text.strip():
                return {
                    'error': 'No text found in the image',
                    'text': '',
                    'confidence': 0
                }
            
            # Get image details
            image_details = pytesseract.image_to_data(image, output_type='dict')
            
            # Calculate approximate confidence from detected words
            confidences = [int(conf) for conf in image_details.get('confidence', []) if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return {
                'success': True,
                'text': extracted_text.strip(),
                'confidence': round(avg_confidence, 2),
                'char_count': len(extracted_text.strip()),
                'word_count': len(extracted_text.strip().split())
            }
            
        except FileNotFoundError:
            return {
                'error': 'Image file not found'
            }
        except Exception as e:
            return {
                'error': f'Failed to extract text from image: {str(e)}'
            }
    
    def validate_image_file(self, file) -> Dict[str, Any]:
        """
        Validate image file before processing
        
        Args:
            file: File object
            
        Returns:
            Validation result
        """
        # Check file extension
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}
        filename = file.filename.lower()
        
        if '.' not in filename:
            return {'valid': False, 'error': 'No file extension'}
        
        ext = filename.rsplit('.', 1)[1]
        if ext not in allowed_extensions:
            return {'valid': False, 'error': f'File type .{ext} not allowed. Allowed: {", ".join(allowed_extensions)}'}
        
        # Check file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        if file_size > max_size:
            return {'valid': False, 'error': f'File size {file_size / (1024*1024):.1f}MB exceeds 10MB limit'}
        
        if file_size == 0:
            return {'valid': False, 'error': 'File is empty'}
        
        return {'valid': True}

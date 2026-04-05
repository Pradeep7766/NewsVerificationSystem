"""
Flask Web Application
User interface for the News Verification System
"""

from flask import Flask, render_template, request, jsonify, send_file, send_from_directory, Response
from flask_cors import CORS
import asyncio
import json
from io import StringIO, BytesIO
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from dotenv import load_dotenv
from src.news_verification_system import NewsVerificationSystem
from src.ocr_processor import OCRProcessor
import pytesseract
import uuid
from werkzeug.utils import secure_filename


load_dotenv()
tesseract_path = os.getenv('TESSERACT_CMD', r'C:\Program Files\Tesseract-OCR\tesseract.exe')
pytesseract.pytesseract.pytesseract_cmd = tesseract_path


app = Flask(__name__)
CORS(app)


UPLOAD_FOLDER = 'static/uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size


ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}

def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


verification_system = NewsVerificationSystem()
ocr_processor = OCRProcessor()


executor = ThreadPoolExecutor(max_workers=2)

def run_async_task(coro):
    """Helper function to run async code in a separate thread"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

recent_verifications = []
MAX_RECENT = 20


@app.route('/', methods=['GET'])
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/checknews', methods=['GET'])
def checknews():
    return render_template('checknews.html')

@app.route('/about', methods=['GET'])  
def about():
    return render_template('about.html')


@app.route('/verify', methods=['POST'])
def verify():
    """
    API endpoint to verify news
    Accepts JSON with 'input' and 'type' fields
    """
    try:
        try:
            data = request.get_json()
            if data is None:
                return jsonify({'error': 'Invalid JSON format'}), 400
        except Exception as e:
            return jsonify({'error': f'Invalid JSON format: {str(e)}'}), 400
        
        user_input = data.get('input', '').strip()
        input_type = data.get('type', 'text')  # 'text' or 'url'
        
        if not user_input:
            return jsonify({'error': 'No input provided'}), 400
        
        if input_type not in ['text', 'url']:
            return jsonify({'error': 'Invalid input type'}), 400
        
        result = executor.submit(run_async_task, verification_system.verify_claim(user_input, input_type)).result(timeout=300)
        
        if 'error' in result:
            return jsonify(result), 400
        
        if 'claim' in result and 'verdict' in result:
            recent_verifications.insert(0, {
                'claim': result.get('claim', 'Unknown'),
                'verdict': result.get('verdict', 'UNKNOWN'),
                'timestamp': result.get('timestamp', '')
            })
            if len(recent_verifications) > MAX_RECENT:
                recent_verifications.pop()
        
        return jsonify(result), 200
    
    except TimeoutError:
        return jsonify({'error': 'Verification timeout - took too long to complete'}), 504
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Verification failed: {str(e)}'}), 500


@app.route('/extract-text', methods=['POST'])
def extract_text():
    """
    Extract text from uploaded image using OCR
    Then verify the extracted text
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed. Allowed types: PNG, JPG, JPEG, GIF, BMP, TIFF'}), 400
        
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        try:
            validation = ocr_processor.validate_image_file(file)
            if not validation['valid']:
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify({'error': validation['error']}), 400
            
            ocr_result = ocr_processor.extract_text_from_image(file)
            
            if 'error' in ocr_result:
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify(ocr_result), 400
            
            extracted_text = ocr_result['text']
            
            if len(extracted_text) < 10:
                # Clean up file
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify({'error': 'Extracted text is too short (minimum 10 characters)'}), 400
            
            verification_result = executor.submit(
                run_async_task, 
                verification_system.verify_claim(extracted_text, 'text')
            ).result(timeout=300)
            
            if 'error' in verification_result:
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify({
                    'error': verification_result['error'],
                    'extracted_text': extracted_text,
                    'ocr_confidence': ocr_result['confidence']
                }), 400
            
            result = {
                'ocr': {
                    'text': extracted_text,
                    'confidence': ocr_result['confidence'],
                    'char_count': ocr_result['char_count'],
                    'word_count': ocr_result['word_count'],
                    'image_filename': unique_filename
                },
                'verification': verification_result
            }
            
            if 'claim' in verification_result and 'verdict' in verification_result:
                recent_verifications.insert(0, {
                    'claim': verification_result.get('claim', 'Unknown'),
                    'verdict': verification_result.get('verdict', 'UNKNOWN'),
                    'timestamp': verification_result.get('timestamp', ''),
                    'source': 'image',
                    'image_filename': unique_filename
                })
                if len(recent_verifications) > MAX_RECENT:
                    recent_verifications.pop()
            
            return jsonify(result), 200
            
        except Exception as e:
            if os.path.exists(filepath):
                os.remove(filepath)
            raise e
        
    except TimeoutError:
        return jsonify({'error': 'Processing timeout - took too long to complete'}), 504
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Text extraction failed: {str(e)}'}), 500


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/report/<format>', methods=['POST'])
def get_report(format):
    """
    Generate report in specified format
    Expects verdict data in request body
    """
    try:
        verdict = request.get_json()
        
        if format not in ['html', 'text', 'json']:
            return jsonify({'error': 'Invalid format'}), 400
        
        report = verification_system.generate_report(verdict, format)
        
        if format == 'html':
            return report, 200, {'Content-Type': 'text/html; charset=utf-8'}
        elif format == 'text':
            return report, 200, {'Content-Type': 'text/plain; charset=utf-8'}
        else:  # json
            return report, 200, {'Content-Type': 'application/json'}
    
    except Exception as e:
        return jsonify({'error': f'Report generation failed: {str(e)}'}), 500


@app.route('/download-report', methods=['POST'])
def download_report():
    """
    Generate and download .txt report
    Expects verdict data in request body
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Extract verification data
        verdict = data.get('verdict', 'UNKNOWN')
        confidence = data.get('confidence', 0)
        claim = data.get('claim', '')
        sources_found = data.get('sources_found', 0)
        matched_articles = data.get('matched_articles', [])
        
        # Generate text report
        report_lines = [
            "=" * 80,
            "FAKE NEWS DETECTION REPORT",
            "=" * 80,
            f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "\n" + "-" * 80,
            "VERIFICATION RESULT",
            "-" * 80,
            f"Verdict: {verdict}",
            f"Confidence Score: {confidence}%",
            f"Sources Found: {sources_found}",
            f"\nClaim: {claim}",
            "\n" + "-" * 80,
            "MATCHED ARTICLES",
            "-" * 80,
        ]
        
        if matched_articles:
            for idx, article in enumerate(matched_articles[:4], 1):
                report_lines.extend([
                    f"\n[Article {idx}]",
                    f"Source: {article.get('source', 'Unknown')}",
                    f"Title: {article.get('title', 'No Title')}",
                    f"Published: {article.get('published', 'Unknown')}",
                    f"Similarity: {article.get('similarity', 0)}%",
                    f"URL: {article.get('url', 'N/A')}",
                ])
        else:
            report_lines.append("\nNo matching articles found.")
        
        report_lines.extend([
            "\n" + "-" * 80,
            "ANALYSIS SUMMARY",
            "-" * 80,
            f"This claim was found in {sources_found} matching articles from our news sources.",
            "The story is reported by news sources.",
            "Analysis based on search of multiple news sources.",
            "\nVerification Process:",
            "✓ Multi-source verification",
            "✓ Current reporting with consistent scoring",
            "✓ Source reliability verification",
            "✓ Editorial oversight verification",
            "\n" + "=" * 80,
            "NEWS VERIFICATION SYSTEM",
            "=" * 80,
        ])
        
        report_text = "\n".join(report_lines)
        
        # Create response with proper headers
        filename = f"verification_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        response = Response(report_text, mimetype='text/plain')
        response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Report download failed: {str(e)}'}), 500


@app.route('/recent', methods=['GET'])
def get_recent():
    """Get recent verifications"""
    return jsonify({
        'count': len(recent_verifications),
        'verifications': recent_verifications
    }), 200


@app.route('/stats', methods=['GET'])
def get_stats():
    """Get verification statistics"""
    real_count = len([v for v in recent_verifications if v['verdict'] == 'REAL'])
    fake_count = len([v for v in recent_verifications if v['verdict'] == 'FAKE'])
    unverified_count = len([v for v in recent_verifications if v['verdict'] == 'UNVERIFIED'])
    
    return jsonify({
        'total_verifications': len(recent_verifications),
        'real': real_count,
        'fake': fake_count,
        'unverified': unverified_count
    }), 200


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'News Verification System',
        'version': '1.0'
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


def cleanup_old_files():
    """Cleanup files older than 24 hours"""
    import time
    current_time = time.time()
    for filename in os.listdir(app.config['UPLOAD_FOLDER']):
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.isfile(filepath):
            file_age = current_time - os.path.getmtime(filepath)
            if file_age > 86400:  # 24 hours in seconds
                os.remove(filepath)


if __name__ == '__main__':
    # Create directories if not exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    os.makedirs('static/uploads', exist_ok=True)
    

    cleanup_old_files()
    

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
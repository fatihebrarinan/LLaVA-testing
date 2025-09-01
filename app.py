<<<<<<< HEAD
import os
import time
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from config import Config
from local_llava_client import LocalLLaVAClient, MockLLaVAClient

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize LLaVA client
llava_client = None

def initialize_client():
    """Initialize the LLaVA client based on configuration."""
    global llava_client
    
    if app.config['USE_MOCK_CLIENT']:
        print("🎭 Using Mock Client (Demo Mode)")
        llava_client = MockLLaVAClient()
        return
    
    try:
        print("🚀 Initializing Local LLaVA Critic R1 Client...")
        llava_client = LocalLLaVAClient(
            model_name=app.config['MODEL_NAME'],
            device=app.config['DEVICE'],
            load_in_4bit=app.config['LOAD_IN_4BIT'],
            load_in_8bit=app.config['LOAD_IN_8BIT']
        )
        print("✅ Local LLaVA client initialized successfully!")
        
    except Exception as e:
        print(f"❌ Failed to initialize local client: {e}")
        print("🎭 Falling back to Mock Client")
        llava_client = MockLLaVAClient()

@app.route('/')
def index():
    """Main page with chat interface."""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_image():
    """Handle image upload."""
    if 'image' not in request.files:
        return jsonify({"error": "No image file provided"}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if file and Config.allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to avoid conflicts
        timestamp = str(int(time.time()))
        filename = f"{timestamp}_{filename}"
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({
            "success": True,
            "filename": filename,
            "filepath": filepath
        })
    
    return jsonify({"error": "Invalid file type"}), 400

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat requests with image and question."""
    if not llava_client:
        return jsonify({
            "error": "LLaVA client not initialized. Please check your setup."
        }), 500
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    image_filename = data.get('image_filename')
    question = data.get('question')
    
    if not image_filename or not question:
        return jsonify({"error": "Both image and question are required"}), 400
    
    # Construct full image path
    image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
    
    if not os.path.exists(image_path):
        return jsonify({"error": "Image file not found"}), 404
    
    # Query the model
    result = llava_client.query_model(
        image_path, 
        question,
        max_new_tokens=app.config['MAX_TOKENS'],
        temperature=app.config['TEMPERATURE']
    )
    
    if "error" in result:
        return jsonify(result), 500
    
    return jsonify(result)

@app.route('/health')
def health():
    """Health check endpoint."""
    model_info = llava_client.get_model_info() if llava_client else {}
    
    return jsonify({
        "status": "healthy",
        "llava_client_initialized": llava_client is not None,
        "model_info": model_info
    })

@app.route('/model-info')
def model_info():
    """Get detailed model information."""
    if not llava_client:
        return jsonify({"error": "Client not initialized"}), 500
    
    return jsonify(llava_client.get_model_info())

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error."""
    return jsonify({"error": "File too large. Maximum size is 16MB."}), 413

if __name__ == '__main__':
    print("🚀 Starting Visual Chat with Local LLaVA Critic R1")
    print("=" * 60)
    
    # Initialize the client
    initialize_client()
    
    print(f"🌟 Application starting on port {app.config['PORT']}")
    print(f"🔗 Open your browser to: http://localhost:{app.config['PORT']}")
    print("=" * 60)
    
    if llava_client:
        model_info = llava_client.get_model_info()
        print("📊 Model Information:")
        for key, value in model_info.items():
            print(f"   {key}: {value}")
        print("=" * 60)
    
    app.run(
        host='0.0.0.0',
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
=======
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
import base64
import os
from dotenv import load_dotenv
from PIL import Image
import io
import json

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

class LLaVAService:
    def __init__(self):
        self.ezml_client_key = os.getenv('EZML_CLIENT_KEY')
        self.ezml_client_secret = os.getenv('EZML_CLIENT_SECRET')
        self.access_token = None
        self.authenticate()
    
    def authenticate(self):
        """Authenticate with ezML and get access token"""
        try:
            url = "https://gateway.ezml.io/api/v1/auth"
            payload = {
                "client_key": self.ezml_client_key,
                "client_secret": self.ezml_client_secret,
                "ttl": 24  # Token validity in hours
            }
            
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                self.access_token = response.json()["access_token"]
                print("Successfully authenticated with ezML")
            else:
                print(f"Authentication failed: {response.text}")
                
        except Exception as e:
            print(f"Authentication error: {str(e)}")
    
    def image_to_base64(self, image_file):
        """Convert image to base64 string"""
        try:
            # Open and process the image
            image = Image.open(image_file)
            
            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'P'):
                image = image.convert('RGB')
            
            # Resize image if too large (optional optimization)
            max_size = (1024, 1024)
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Convert to base64
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG', quality=85)
            img_str = base64.b64encode(buffer.getvalue()).decode('utf-8')
            
            return img_str
            
        except Exception as e:
            print(f"Image processing error: {str(e)}")
            return None
    
    def ask_question(self, image_base64, question):
        """Send VQA request to ezML API"""
        try:
            if not self.access_token:
                self.authenticate()
            
            url = "https://gateway.ezml.io/api/v1/functions/visual_question_answering"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            payload = {
                "image": image_base64,
                "prompt": question
            }
            
            response = requests.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                return result.get("result", "No response received")
            elif response.status_code == 401:
                # Token expired, re-authenticate
                self.authenticate()
                if self.access_token:
                    headers["Authorization"] = f"Bearer {self.access_token}"
                    response = requests.post(url, json=payload, headers=headers)
                    if response.status_code == 200:
                        result = response.json()
                        return result.get("result", "No response received")
            
            return f"Error: {response.status_code} - {response.text}"
            
        except Exception as e:
            return f"Request error: {str(e)}"

# Initialize the LLaVA service
llava_service = LLaVAService()

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_image():
    """Handle image upload and initial analysis"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Convert image to base64
        image_base64 = llava_service.image_to_base64(file)
        if not image_base64:
            return jsonify({'error': 'Failed to process image'}), 400
        
        # Get initial description
        initial_question = "Describe this image in detail. What do you see?"
        description = llava_service.ask_question(image_base64, initial_question)
        
        return jsonify({
            'success': True,
            'image_data': image_base64,
            'initial_description': description
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages about the uploaded image"""
    try:
        data = request.get_json()
        
        if not data.get('image_data'):
            return jsonify({'error': 'No image data provided'}), 400
        
        if not data.get('message'):
            return jsonify({'error': 'No message provided'}), 400
        
        # Get response from LLaVA
        response = llava_service.ask_question(
            data['image_data'], 
            data['message']
        )
        
        return jsonify({
            'success': True,
            'response': response
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'LLaVA Visual Chat',
        'authenticated': llava_service.access_token is not None
    })

if __name__ == '__main__':
    # Check if API keys are configured
    if not os.getenv('EZML_CLIENT_KEY') or not os.getenv('EZML_CLIENT_SECRET'):
        print("⚠️  Warning: ezML API keys not configured. Please check your .env file.")
        print("   Copy .env.example to .env and add your API credentials.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
>>>>>>> 4aea1dd (Added the app that uses ezML API)

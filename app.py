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
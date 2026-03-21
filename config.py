import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the Visual Chat application."""
    
    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    PORT = int(os.environ.get('FLASK_PORT', 5000))
    
    # Local Model Configuration
    MODEL_NAME = os.environ.get('MODEL_NAME', 'lmms-lab/LLaVA-Critic-R1-7B')
    DEVICE = os.environ.get('DEVICE', 'auto')  # auto, cuda, cpu
    LOAD_IN_4BIT = os.environ.get('LOAD_IN_4BIT', 'False').lower() == 'true'
    LOAD_IN_8BIT = os.environ.get('LOAD_IN_8BIT', 'False').lower() == 'true'
    USE_MOCK_CLIENT = os.environ.get('USE_MOCK_CLIENT', 'False').lower() == 'true'
    
    # Upload Configuration
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
    
    # Model Configuration
    MAX_TOKENS = int(os.environ.get('MAX_TOKENS', 512))
    TEMPERATURE = float(os.environ.get('TEMPERATURE', 0.7))
    
    @staticmethod
    def allowed_file(filename):
        """Check if file extension is allowed."""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS
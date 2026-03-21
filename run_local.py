#!/usr/bin/env python3
"""
Local runner script for the Visual Chat application with LLaVA Critic R1.
This script provides an easy way to start the application with local model support.
"""

import os
import sys
import torch
from dotenv import load_dotenv

def check_system_requirements():
    """Check system requirements for local model inference."""
    print("🔍 Checking System Requirements...")
    print("=" * 40)
    
    # Check Python version
    python_version = sys.version_info
    print(f"🐍 Python Version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    # Check PyTorch
    try:
        print(f"🔥 PyTorch Version: {torch.__version__}")
    except:
        print("❌ PyTorch not found. Please install PyTorch first.")
        return False
    
    # Check CUDA availability
    if torch.cuda.is_available():
        print(f"🚀 CUDA Available: Yes")
        print(f"💾 GPU Count: {torch.cuda.device_count()}")
        for i in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(i)
            memory_gb = props.total_memory / (1024**3)
            print(f"   GPU {i}: {props.name} ({memory_gb:.1f} GB)")
    else:
        print("⚠️  CUDA Available: No (CPU-only inference)")
    
    print("=" * 40)
    return True

def check_requirements():
    """Check if all requirements are met."""
    try:
        import flask
        import PIL
        import transformers
        import accelerate
        print("✅ All required packages are installed.")
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False
    return True

def recommend_configuration():
    """Recommend optimal configuration based on system specs."""
    print("💡 Configuration Recommendations:")
    print("=" * 40)
    
    if torch.cuda.is_available():
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        print(f"🎯 Detected GPU Memory: {gpu_memory:.1f} GB")
        
        if gpu_memory >= 16:
            print("✅ Recommended: Full precision model")
            print("   LOAD_IN_4BIT=false")
            print("   LOAD_IN_8BIT=false")
        elif gpu_memory >= 8:
            print("✅ Recommended: 8-bit quantization")
            print("   LOAD_IN_8BIT=true")
        elif gpu_memory >= 4:
            print("✅ Recommended: 4-bit quantization")
            print("   LOAD_IN_4BIT=true")
        else:
            print("⚠️  Recommended: CPU inference (will be slower)")
            print("   DEVICE=cpu")
    else:
        print("⚠️  No GPU detected. Recommended:")
        print("   DEVICE=cpu")
        print("   Consider using USE_MOCK_CLIENT=true for demo")
    
    print("=" * 40)

def setup_env_file():
    """Help user set up .env file if it doesn't exist."""
    if not os.path.exists('.env'):
        print("📝 Creating .env file...")
        
        # Copy example file
        if os.path.exists('.env.example'):
            import shutil
            shutil.copy('.env.example', '.env')
            print("✅ Created .env from .env.example")
        else:
            # Create basic .env file
            with open('.env', 'w') as f:
                f.write("""# Local LLaVA Model Configuration
MODEL_NAME=lmms-lab/LLaVA-Critic-R1-7B
DEVICE=auto
LOAD_IN_4BIT=false
LOAD_IN_8BIT=false
USE_MOCK_CLIENT=false

# Flask Configuration
FLASK_DEBUG=true
FLASK_PORT=5000

# Model Parameters
MAX_TOKENS=512
TEMPERATURE=0.7
""")
            print("✅ Created basic .env file")
        
        print("📝 Please edit .env file to customize your configuration")
    else:
        print("✅ .env file already exists")

def main():
    """Main function to run the application."""
    print("🚀 Visual Chat with Local LLaVA Critic R1")
    print("=" * 60)
    
    # Check system requirements
    if not check_system_requirements():
        sys.exit(1)
    
    # Check Python packages
    if not check_requirements():
        sys.exit(1)
    
    # Recommend configuration
    recommend_configuration()
    
    # Setup environment file
    setup_env_file()
    
    # Load environment variables
    load_dotenv()
    
    print("🎬 Starting application...")
    print("=" * 60)
    
    # Import and run the app
    try:
        from app import app, initialize_client
        
        # Initialize client before starting server
        print("🔄 Initializing LLaVA client...")
        initialize_client()
        
        port = int(os.environ.get('FLASK_PORT', 5000))
        debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
        
        print(f"🌟 Application ready!")
        print(f"🔗 Open your browser to: http://localhost:{port}")
        print("=" * 60)
        
        app.run(host='0.0.0.0', port=port, debug=debug)
        
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user.")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

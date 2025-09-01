#!/usr/bin/env python3
"""
<<<<<<< HEAD
Simple runner script for the Visual Chat application.
This script provides an easy way to start the application with proper error handling.
=======
LLaVA Visual Chat Application Runner
Simple script to run the Flask application with proper configuration
>>>>>>> 4aea1dd (Added the app that uses ezML API)
"""

import os
import sys
<<<<<<< HEAD
from dotenv import load_dotenv

def check_requirements():
    """Check if all requirements are met before starting the application."""
    try:
        import flask
        import PIL
        import requests
        print("✅ All required packages are installed.")
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False
    return True

def check_env_setup():
    """Check if environment is properly configured."""
    load_dotenv()
    
    token = os.environ.get('HUGGINGFACE_API_TOKEN')
    if not token:
        print("⚠️  Warning: HUGGINGFACE_API_TOKEN not found in environment!")
        print("Please create a .env file with your Hugging Face API token.")
        print("Get your token from: https://huggingface.co/settings/tokens")
        print("\nExample .env file:")
        print("HUGGINGFACE_API_TOKEN=your_token_here")
        print("FLASK_DEBUG=True")
        print("FLASK_PORT=5000")
        return False
    
    print("✅ Environment configuration looks good.")
    return True

def main():
    """Main function to run the application."""
    print("🚀 Starting Visual Chat with LLaVA Critic R1...")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check environment setup
    if not check_env_setup():
        print("\n❓ Do you want to continue anyway? (y/n): ", end="")
        response = input().lower().strip()
        if response not in ['y', 'yes']:
            print("Exiting. Please set up your environment first.")
            sys.exit(1)
    
    # Import and run the app
    try:
        from app import app
        port = int(os.environ.get('FLASK_PORT', 5000))
        debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
        
        print(f"🌟 Application starting on port {port}")
        print(f"🔗 Open your browser to: http://localhost:{port}")
        print("=" * 50)
        
        app.run(host='0.0.0.0', port=port, debug=debug)
        
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user.")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
=======
from app import app

def check_environment():
    """Check if required environment variables are set"""
    required_vars = ['EZML_CLIENT_KEY', 'EZML_CLIENT_SECRET']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n📝 Please:")
        print("   1. Copy .env.example to .env")
        print("   2. Add your ezML API credentials")
        print("   3. Run the application again")
        return False
    
    return True

def main():
    """Main function to run the application"""
    print("🚀 Starting LLaVA Visual Chat Application...")
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    print("✅ Environment configuration looks good!")
    print("🌐 Starting Flask server...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("🔄 Press Ctrl+C to stop the server")
    
    try:
        app.run(
            debug=os.getenv('FLASK_DEBUG', 'True').lower() == 'true',
            host='0.0.0.0',
            port=int(os.getenv('FLASK_PORT', 5000)),
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n👋 Shutting down the server...")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
>>>>>>> 4aea1dd (Added the app that uses ezML API)
    main()

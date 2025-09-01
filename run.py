#!/usr/bin/env python3
"""
LLaVA Visual Chat Application Runner
Simple script to run the Flask application with proper configuration
"""

import os
import sys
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
    main()

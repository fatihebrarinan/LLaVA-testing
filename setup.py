#!/usr/bin/env python3
"""
Setup script for LLaVA Visual Chat Application
Installs dependencies and sets up the environment
"""

import os
import subprocess
import sys

def run_command(command):
    """Run a shell command and return success status"""
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True

def install_dependencies():
    """Install required Python packages"""
    print("📦 Installing Python dependencies...")
    success, output = run_command("pip install -r requirements.txt")
    if success:
        print("✅ Dependencies installed successfully")
        return True
    else:
        print(f"❌ Failed to install dependencies: {output}")
        return False

def setup_environment():
    """Set up environment file if it doesn't exist"""
    if not os.path.exists('.env'):
        if os.path.exists('.env.example'):
            print("📝 Creating .env file from template...")
            success, _ = run_command("copy .env.example .env" if os.name == 'nt' else "cp .env.example .env")
            if success:
                print("✅ .env file created")
                print("⚠️  Please edit .env file and add your ezML API credentials")
                return True
            else:
                print("❌ Failed to create .env file")
                return False
        else:
            print("❌ .env.example file not found")
            return False
    else:
        print("✅ .env file already exists")
        return True

def main():
    """Main setup function"""
    print("🔧 Setting up LLaVA Visual Chat Application...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Setup environment
    if not setup_environment():
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("   1. Edit .env file with your ezML API credentials")
    print("   2. Run: python run.py")
    print("   3. Open http://localhost:5000 in your browser")
    print("\n💡 For ezML API credentials:")
    print("   - Sign up at: https://gateway.ezml.io")
    print("   - Get your client_key and client_secret from settings")

if __name__ == '__main__':
    main()

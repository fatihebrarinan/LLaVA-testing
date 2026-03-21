#!/usr/bin/env python3
"""
Test script for the local LLaVA setup.
This script tests the local model loading and inference capabilities.
"""

import os
import sys
import torch
from PIL import Image
import time

def create_test_image():
    """Create a simple test image for testing."""
    # Create a simple red square image
    img = Image.new('RGB', (200, 200), color='red')
    test_path = "test_image.jpg"
    img.save(test_path, 'JPEG')
    return test_path

def test_imports():
    """Test if all required packages can be imported."""
    print("🧪 Testing Package Imports...")
    try:
        import flask
        print("✅ Flask imported successfully")
        
        import PIL
        print("✅ Pillow imported successfully")
        
        import transformers
        print(f"✅ Transformers imported successfully (v{transformers.__version__})")
        
        import torch
        print(f"✅ PyTorch imported successfully (v{torch.__version__})")
        
        import accelerate
        print("✅ Accelerate imported successfully")
        
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_cuda():
    """Test CUDA availability and GPU memory."""
    print("\n🚀 Testing CUDA Setup...")
    
    if torch.cuda.is_available():
        print("✅ CUDA is available")
        print(f"📊 GPU Count: {torch.cuda.device_count()}")
        
        for i in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(i)
            memory_gb = props.total_memory / (1024**3)
            print(f"   GPU {i}: {props.name} ({memory_gb:.1f} GB)")
        
        return True
    else:
        print("⚠️  CUDA not available - will use CPU")
        return False

def test_mock_client():
    """Test the mock client functionality."""
    print("\n🎭 Testing Mock Client...")
    
    try:
        from local_llava_client import MockLLaVAClient
        
        # Create test image
        test_image_path = create_test_image()
        
        # Initialize mock client
        client = MockLLaVAClient()
        
        # Test query
        result = client.query_model(test_image_path, "What color is this image?")
        
        if "error" not in result:
            print("✅ Mock client working correctly")
            print(f"📝 Response: {result['response'][:100]}...")
            
            # Clean up
            os.remove(test_image_path)
            return True
        else:
            print(f"❌ Mock client error: {result['error']}")
            return False
            
    except Exception as e:
        print(f"❌ Mock client test failed: {e}")
        return False

def test_model_loading():
    """Test actual model loading (if possible)."""
    print("\n🤖 Testing Model Loading...")
    
    try:
        from local_llava_client import LocalLLaVAClient
        
        print("⏳ Attempting to load LLaVA model (this may take a while)...")
        print("💡 This will download the model if not already cached")
        
        # Try to load with conservative settings
        client = LocalLLaVAClient(
            model_name="llava-hf/llava-1.5-7b-hf",  # Fallback model
            device="auto",
            load_in_4bit=True  # Use quantization to reduce memory
        )
        
        # Create test image
        test_image_path = create_test_image()
        
        # Test inference
        print("🔍 Testing inference...")
        start_time = time.time()
        result = client.query_model(test_image_path, "What color is this image?")
        end_time = time.time()
        
        if "error" not in result:
            print(f"✅ Model inference successful!")
            print(f"⏱️  Inference time: {end_time - start_time:.2f} seconds")
            print(f"📝 Response: {result['response'][:100]}...")
            
            # Model info
            info = client.get_model_info()
            print("📊 Model Info:")
            for key, value in info.items():
                print(f"   {key}: {value}")
            
            # Clean up
            os.remove(test_image_path)
            return True
        else:
            print(f"❌ Model inference failed: {result['error']}")
            return False
            
    except Exception as e:
        print(f"❌ Model loading failed: {e}")
        print("💡 This is normal if you don't have enough GPU memory or the model isn't downloaded")
        return False

def test_flask_app():
    """Test if the Flask app can be imported and configured."""
    print("\n🌐 Testing Flask App...")
    
    try:
        # Set mock client for testing
        os.environ['USE_MOCK_CLIENT'] = 'true'
        
        from app import app
        
        # Test app configuration
        if app:
            print("✅ Flask app imported successfully")
            print(f"📊 Debug mode: {app.config['DEBUG']}")
            print(f"🔧 Upload folder: {app.config['UPLOAD_FOLDER']}")
            return True
        else:
            print("❌ Flask app not properly configured")
            return False
            
    except Exception as e:
        print(f"❌ Flask app test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Local LLaVA Setup Test Suite")
    print("=" * 50)
    
    results = []
    
    # Test imports
    results.append(("Package Imports", test_imports()))
    
    # Test CUDA
    results.append(("CUDA Setup", test_cuda()))
    
    # Test mock client
    results.append(("Mock Client", test_mock_client()))
    
    # Test Flask app
    results.append(("Flask App", test_flask_app()))
    
    # Test model loading (optional)
    print("\n❓ Do you want to test actual model loading?")
    print("   This will download ~13GB model if not cached.")
    response = input("   Test model loading? (y/n): ").lower().strip()
    
    if response in ['y', 'yes']:
        results.append(("Model Loading", test_model_loading()))
    else:
        print("⏭️  Skipping model loading test")
    
    # Summary
    print("\n📊 Test Results Summary")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:20} {status}")
        if result:
            passed += 1
    
    print("=" * 50)
    print(f"Tests passed: {passed}/{len(results)}")
    
    if passed == len(results):
        print("🎉 All tests passed! Your setup is ready.")
    elif passed >= len(results) - 1:
        print("✅ Setup looks good! You can run the application.")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
        print("💡 Try using mock client mode: USE_MOCK_CLIENT=true")
    
    print("\n🚀 To start the application, run:")
    print("   python run_local.py")

if __name__ == "__main__":
    main()

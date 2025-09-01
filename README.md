<<<<<<< HEAD
# Visual Chat with Local LLaVA Critic R1

A modern web-based Visual Question Answering (VQA) application powered by **LLaVA Critic R1** running **locally**. This application allows users to upload images and have natural conversations about them using state-of-the-art multimodal AI without requiring cloud services.

## 🌟 Features

- 🖼️ **Local Image Processing**: Upload and analyze images locally
- 💬 **Natural Conversations**: Ask questions about images in natural language
- 🤖 **LLaVA Critic R1**: Powered by the latest LLaVA Critic R1 model running locally
- 🎨 **Modern UI**: Beautiful, responsive interface with dark mode support
- 📱 **Mobile Friendly**: Works seamlessly on desktop and mobile devices
- ⚡ **GPU Acceleration**: Supports CUDA for fast inference
- 🔧 **Flexible Configuration**: Multiple quantization options for different hardware
- 🎭 **Demo Mode**: Mock client for testing without downloading models

## 🔧 System Requirements

### Minimum Requirements
- Python 3.8+
- 8GB RAM
- 10GB free disk space

### Recommended for GPU Inference
- CUDA-compatible GPU with 4GB+ VRAM
- 16GB system RAM
- 20GB free disk space

### Supported Configurations
- **Full Precision**: 16GB+ GPU VRAM (best quality)
- **8-bit Quantization**: 8GB+ GPU VRAM (good quality, faster)
- **4-bit Quantization**: 4GB+ GPU VRAM (decent quality, fastest)
- **CPU-only**: Any system (slower but works without GPU)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd LLaVA-testing

# Create virtual environment (recommended)
python -m venv llava_env
source llava_env/bin/activate  # On Windows: llava_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example configuration
cp .env.example .env

# Edit .env file to match your system
# See configuration options below
```

### 3. Run the Application

```bash
# Easy start with automatic configuration
python run_local.py

# Or run directly
python app.py
```

### 4. Open in Browser

Visit `http://localhost:5000` to start using the application!

## ⚙️ Configuration Options

Edit your `.env` file to customize the application:

### Model Configuration
```env
# Primary model (will fallback to LLaVA-1.5 if not available)
MODEL_NAME=lmms-lab/LLaVA-Critic-R1-7B

# Device selection
DEVICE=auto          # auto, cuda, cpu

# Memory optimization
LOAD_IN_4BIT=false   # Enable 4-bit quantization (4GB+ GPU)
LOAD_IN_8BIT=false   # Enable 8-bit quantization (8GB+ GPU)

# Demo mode (no model download required)
USE_MOCK_CLIENT=false
```

### Performance Recommendations

**High-end GPU (16GB+ VRAM):**
```env
MODEL_NAME=lmms-lab/LLaVA-Critic-R1-7B
DEVICE=auto
LOAD_IN_4BIT=false
LOAD_IN_8BIT=false
```

**Mid-range GPU (8-16GB VRAM):**
```env
MODEL_NAME=lmms-lab/LLaVA-Critic-R1-7B
DEVICE=auto
LOAD_IN_8BIT=true
```

**Entry-level GPU (4-8GB VRAM):**
```env
MODEL_NAME=lmms-lab/LLaVA-Critic-R1-7B
DEVICE=auto
LOAD_IN_4BIT=true
```

**CPU-only (no GPU):**
```env
MODEL_NAME=llava-hf/llava-1.5-7b-hf
DEVICE=cpu
```

**Demo mode (testing):**
```env
USE_MOCK_CLIENT=true
```

## 📖 How to Use

1. **Start the Application**: Run `python run_local.py`

2. **Upload an Image**: 
   - Drag and drop an image onto the upload area, or
   - Click the upload area to select a file

3. **Ask Questions**:
   - "What do you see in this image?"
   - "How many people are in the picture?"
   - "What colors are prominent in this image?"
   - "Can you read the text in this image?"
   - "Describe the scene in detail"

4. **Continue the Conversation**: Ask follow-up questions about the same image

## 🎯 Example Questions

### General Description
- "Describe what you see in this image"
- "What is the main subject of this image?"
- "What's happening in this scene?"

### Object Detection & Counting
- "How many people are in this image?"
- "What objects can you identify?"
- "Are there any animals in this picture?"

### Visual Details
- "What colors are most prominent?"
- "What's the weather like in this photo?"
- "What time of day is it?"

### Text Recognition
- "Can you read any text in this image?"
- "What does the sign say?"
- "Are there any numbers visible?"

### Contextual Analysis
- "Where was this photo taken?"
- "What activity is taking place?"
- "What's the mood or atmosphere?"

## 🔧 Troubleshooting

### Common Issues

**"CUDA out of memory" error:**
- Enable quantization: `LOAD_IN_4BIT=true` or `LOAD_IN_8BIT=true`
- Switch to CPU: `DEVICE=cpu`
- Use a smaller model: `MODEL_NAME=llava-hf/llava-1.5-7b-hf`

**Model download fails:**
- Check internet connection
- Ensure sufficient disk space (20GB+)
- Try fallback model: `MODEL_NAME=llava-hf/llava-1.5-7b-hf`

**Slow responses:**
- First inference is always slower (model loading)
- Consider GPU acceleration if available
- Reduce `MAX_TOKENS` for faster responses

**Application won't start:**
- Check Python version (3.8+ required)
- Install dependencies: `pip install -r requirements.txt`
- Try demo mode: `USE_MOCK_CLIENT=true`

### Performance Tips

- **First Run**: Model download may take 10-30 minutes
- **GPU Memory**: Monitor usage with `nvidia-smi`
- **CPU Inference**: Expect 30-60 seconds per response
- **Quantization**: 4-bit is fastest, full precision is highest quality

## 📁 Project Structure

```
LLaVA-testing/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── local_llava_client.py  # Local model client
├── run_local.py           # Easy startup script
├── requirements.txt       # Python dependencies
├── .env.example          # Configuration template
├── README.md             # This file
├── static/
│   ├── style.css         # Additional styles
│   └── uploads/          # Uploaded images
├── templates/
│   └── index.html        # Chat interface
└── LLaVA-NeXT/          # Cloned repository (reference)
```

## 🔧 Advanced Configuration

### Custom Models

You can use different LLaVA models:

```env
# LLaVA Critic R1 variants
MODEL_NAME=lmms-lab/LLaVA-Critic-R1-7B
MODEL_NAME=lmms-lab/LLaVA-Critic-R1-7B-Plus-Qwen

# LLaVA 1.5 models
MODEL_NAME=llava-hf/llava-1.5-7b-hf
MODEL_NAME=llava-hf/llava-1.5-13b-hf

# LLaVA-NeXT models
MODEL_NAME=llava-hf/llava-v1.6-mistral-7b-hf
MODEL_NAME=llava-hf/llava-v1.6-vicuna-7b-hf
```

### API Endpoints

- `GET /`: Main chat interface
- `POST /upload`: Upload image
- `POST /chat`: Send question about image
- `GET /health`: Health check
- `GET /model-info`: Model information

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- [LLaVA Team](https://github.com/LLaVA-VL) for the amazing multimodal models
- [Hugging Face](https://huggingface.co/) for the transformers library
- [Flask](https://flask.palletsprojects.com/) for the web framework
- [Bootstrap](https://getbootstrap.com/) for the UI components

## 📞 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review your `.env` configuration
3. Try demo mode: `USE_MOCK_CLIENT=true`
4. Check system requirements
5. Create an issue with detailed error information

---

**Enjoy exploring visual AI with local LLaVA Critic R1!** 🚀

*No internet required for inference once models are downloaded!*
=======
# LLaVA Visual Chat/VQA Application

A modern web-based Visual Question Answering (VQA) application powered by LLaVA using cloud-based LLM services. This application allows users to upload images and have conversations about them using natural language.

## Features

- 🖼️ **Image Upload**: Support for various image formats (JPG, PNG, WEBP, etc.)
- 💬 **Visual Chat**: Interactive chat interface for asking questions about images
- 🤖 **LLaVA Integration**: Powered by LLaVA models via cloud APIs
- 🎨 **Modern UI**: Beautiful, responsive web interface
- ⚡ **Real-time Processing**: Fast image analysis and response generation

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure API Keys**:
   - Copy `.env.example` to `.env`
   - Add your cloud LLM service API credentials

3. **Run the Application**:
   ```bash
   python app.py
   ```

4. **Access the Interface**:
   Open your browser and navigate to `http://localhost:5000`

## Usage

1. Upload an image using the file upload button
2. Type your question about the image in the chat input
3. Get detailed responses about the image content
4. Continue the conversation with follow-up questions

## Architecture

- **Backend**: Flask API with image processing and LLM integration
- **Frontend**: Modern HTML/CSS/JavaScript interface
- **Vision Processing**: Cloud-based LLaVA models
- **Image Handling**: Base64 encoding for API compatibility

## Supported Cloud Services

- ezML Visual Question Answering API
- OpenAI GPT-4V (configurable)
- Other multimodal LLM services (extensible)
>>>>>>> 4aea1dd (Added the app that uses ezML API)

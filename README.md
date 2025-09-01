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

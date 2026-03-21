"""
Local LLaVA Critic R1 client for visual question answering.
This module provides a local implementation using Hugging Face transformers.
"""

import os
import torch
from PIL import Image
import requests
from transformers import AutoProcessor, AutoModelForVision2Seq
from transformers import BitsAndBytesConfig
import warnings

# Suppress warnings
warnings.filterwarnings("ignore", category=UserWarning)

class LocalLLaVAClient:
    """Local client for LLaVA Critic R1 model inference."""
    
    def __init__(self, model_name="lmms-lab/LLaVA-Critic-R1-7B", device="auto", load_in_4bit=False, load_in_8bit=False):
        """
        Initialize the local LLaVA client.
        
        Args:
            model_name (str): Name of the model to load from Hugging Face
            device (str): Device to use ("auto", "cuda", "cpu")
            load_in_4bit (bool): Whether to load model in 4-bit precision
            load_in_8bit (bool): Whether to load model in 8-bit precision
        """
        self.model_name = model_name
        self.device = self._get_device(device)
        self.load_in_4bit = load_in_4bit
        self.load_in_8bit = load_in_8bit
        
        print(f"🤖 Initializing Local LLaVA Critic R1...")
        print(f"📱 Device: {self.device}")
        print(f"🔧 Model: {model_name}")
        
        # Initialize model and processor
        self.processor = None
        self.model = None
        self._load_model()
    
    def _get_device(self, device):
        """Determine the best device to use."""
        if device == "auto":
            if torch.cuda.is_available():
                return "cuda"
            else:
                return "cpu"
        return device
    
    def _load_model(self):
        """Load the model and processor."""
        try:
            # Configure quantization if requested
            quantization_config = None
            if self.load_in_4bit:
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4"
                )
            elif self.load_in_8bit:
                quantization_config = BitsAndBytesConfig(load_in_8bit=True)
            
            # Load processor
            print("📥 Loading processor...")
            self.processor = AutoProcessor.from_pretrained(self.model_name)
            
            # Load model
            print("📥 Loading model... (this may take a while)")
            model_kwargs = {
                "torch_dtype": torch.float16 if self.device == "cuda" else torch.float32,
                "device_map": "auto" if self.device == "cuda" else None,
            }
            
            if quantization_config:
                model_kwargs["quantization_config"] = quantization_config
            
            self.model = AutoModelForVision2Seq.from_pretrained(
                self.model_name,
                **model_kwargs
            )
            
            if self.device == "cpu":
                self.model = self.model.to("cpu")
            
            print("✅ Model loaded successfully!")
            
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            # Fallback to a simpler model if LLaVA Critic R1 is not available
            print("🔄 Falling back to LLaVA-1.5-7B...")
            try:
                self.model_name = "llava-hf/llava-1.5-7b-hf"
                self.processor = AutoProcessor.from_pretrained(self.model_name)
                
                model_kwargs = {
                    "torch_dtype": torch.float16 if self.device == "cuda" else torch.float32,
                    "device_map": "auto" if self.device == "cuda" else None,
                }
                
                if quantization_config:
                    model_kwargs["quantization_config"] = quantization_config
                
                self.model = AutoModelForVision2Seq.from_pretrained(
                    self.model_name,
                    **model_kwargs
                )
                
                if self.device == "cpu":
                    self.model = self.model.to("cpu")
                
                print("✅ Fallback model loaded successfully!")
                
            except Exception as fallback_error:
                print(f"❌ Fallback model also failed: {fallback_error}")
                raise Exception("Failed to load any compatible model")
    
    def preprocess_image(self, image_path, max_size=(512, 512)):
        """Preprocess image by resizing if needed."""
        try:
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Resize if image is too large
                if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                return img
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return None
    
    def query_model(self, image_path, question, max_new_tokens=512, temperature=0.7):
        """
        Query the local LLaVA model with an image and question.
        
        Args:
            image_path (str): Path to the image file
            question (str): Question to ask about the image
            max_new_tokens (int): Maximum number of tokens to generate
            temperature (float): Temperature for generation
            
        Returns:
            dict: Response containing the answer or error
        """
        try:
            if not self.model or not self.processor:
                return {"error": "Model not properly initialized"}
            
            # Load and preprocess image
            image = self.preprocess_image(image_path)
            if image is None:
                return {"error": "Failed to load image"}
            
            # Create the conversation prompt
            conversation = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image"},
                        {"type": "text", "text": question}
                    ]
                }
            ]
            
            # Apply chat template
            prompt = self.processor.apply_chat_template(conversation, add_generation_prompt=True)
            
            # Process inputs
            inputs = self.processor(images=image, text=prompt, return_tensors="pt")
            
            # Move inputs to device
            if self.device == "cuda":
                inputs = {k: v.to("cuda") for k, v in inputs.items()}
            
            # Generate response
            print("🤔 Generating response...")
            with torch.no_grad():
                output = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    do_sample=True,
                    pad_token_id=self.processor.tokenizer.eos_token_id
                )
            
            # Decode response
            generated_ids = output[0][inputs["input_ids"].shape[1]:]
            response = self.processor.decode(generated_ids, skip_special_tokens=True)
            
            return {"response": response.strip()}
            
        except Exception as e:
            error_msg = f"Error during inference: {str(e)}"
            print(f"❌ {error_msg}")
            return {"error": error_msg}
    
    def get_model_info(self):
        """Get information about the loaded model."""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "quantization": "4-bit" if self.load_in_4bit else "8-bit" if self.load_in_8bit else "full precision",
            "cuda_available": torch.cuda.is_available(),
            "gpu_memory": torch.cuda.get_device_properties(0).total_memory if torch.cuda.is_available() else None
        }

class MockLLaVAClient:
    """Mock client for demonstration when model loading fails."""
    
    def __init__(self):
        print("🎭 Initializing Mock LLaVA Client (Demo Mode)")
        self.model_name = "mock-llava-client"
    
    def query_model(self, image_path, question, **kwargs):
        """Mock query that provides demo responses."""
        try:
            # Load image to get basic info
            with Image.open(image_path) as img:
                width, height = img.size
                mode = img.mode
            
            # Generate a mock response based on common questions
            if "color" in question.lower():
                response = f"I can see this is a {width}x{height} image in {mode} mode. The image appears to have various colors, though I'm running in demo mode so I can't provide specific color analysis."
            elif "what" in question.lower() and ("see" in question.lower() or "describe" in question.lower()):
                response = f"I can see this is a {width}x{height} image. In demo mode, I can tell you the image dimensions are {width}x{height} pixels and it's in {mode} color mode, but I cannot provide detailed visual analysis without the full model loaded."
            elif "how many" in question.lower():
                response = "I'm running in demo mode and cannot count objects in images. Please ensure the LLaVA model is properly installed for full functionality."
            else:
                response = f"I received your question: '{question}'. I can see you've uploaded a {width}x{height} image in {mode} mode, but I'm running in demo mode and cannot provide detailed visual analysis. Please install the full LLaVA model for complete functionality."
            
            return {"response": response}
            
        except Exception as e:
            return {"error": f"Mock client error: {str(e)}"}
    
    def get_model_info(self):
        """Get mock model information."""
        return {
            "model_name": "mock-llava-client",
            "device": "demo",
            "quantization": "demo mode",
            "cuda_available": torch.cuda.is_available(),
            "status": "This is a demo client. Install the full model for complete functionality."
        }

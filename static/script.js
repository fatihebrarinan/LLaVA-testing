// Global variables
let currentImageData = null;
let messageHistory = [];

// DOM elements
const uploadSection = document.getElementById('uploadSection');
const chatInterface = document.getElementById('chatInterface');
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const uploadedImage = document.getElementById('uploadedImage');
const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');
const loadingOverlay = document.getElementById('loadingOverlay');
const loadingText = document.getElementById('loadingText');
const errorModal = document.getElementById('errorModal');
const errorMessage = document.getElementById('errorMessage');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    checkHealth();
});

// Setup event listeners
function setupEventListeners() {
    // File input change
    imageInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // Message input
    messageInput.addEventListener('input', handleMessageInput);
    messageInput.addEventListener('keypress', handleKeyPress);
    
    // Send button
    sendButton.addEventListener('click', sendMessage);
    
    // Click outside modal to close
    errorModal.addEventListener('click', function(e) {
        if (e.target === errorModal) {
            closeErrorModal();
        }
    });
}

// Check API health
async function checkHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        console.log('API Health:', data);
        
        if (!data.authenticated) {
            showError('API not properly configured. Please check your .env file with ezML credentials.');
        }
    } catch (error) {
        console.error('Health check failed:', error);
        showError('Unable to connect to the API. Please make sure the server is running.');
    }
}

// Handle file selection
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        uploadImage(file);
    }
}

// Handle drag over
function handleDragOver(event) {
    event.preventDefault();
    uploadArea.classList.add('dragover');
}

// Handle drag leave
function handleDragLeave(event) {
    event.preventDefault();
    uploadArea.classList.remove('dragover');
}

// Handle drop
function handleDrop(event) {
    event.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const files = event.dataTransfer.files;
    if (files.length > 0) {
        const file = files[0];
        if (file.type.startsWith('image/')) {
            uploadImage(file);
        } else {
            showError('Please upload a valid image file.');
        }
    }
}

// Upload image
async function uploadImage(file) {
    showLoading('Processing your image...');
    
    try {
        // Validate file size (10MB limit)
        if (file.size > 10 * 1024 * 1024) {
            throw new Error('File size too large. Please upload an image smaller than 10MB.');
        }
        
        // Validate file type
        if (!file.type.startsWith('image/')) {
            throw new Error('Please upload a valid image file.');
        }
        
        const formData = new FormData();
        formData.append('image', file);
        
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to upload image');
        }
        
        if (data.success) {
            currentImageData = data.image_data;
            
            // Display the image
            const reader = new FileReader();
            reader.onload = function(e) {
                uploadedImage.src = e.target.result;
            };
            reader.readAsDataURL(file);
            
            // Switch to chat interface
            uploadSection.style.display = 'none';
            chatInterface.style.display = 'flex';
            
            // Clear previous messages and add initial description
            chatMessages.innerHTML = `
                <div class="system-message">
                    <i class="fas fa-info-circle"></i>
                    <span>Image uploaded successfully! I can see your image and I'm ready to answer questions about it.</span>
                </div>
            `;
            
            // Add initial AI response
            if (data.initial_description) {
                addMessage('ai', data.initial_description);
            }
            
            // Enable message input
            messageInput.disabled = false;
            messageInput.focus();
            
            // Clear message history for new image
            messageHistory = [];
            
        } else {
            throw new Error(data.error || 'Unknown error occurred');
        }
        
    } catch (error) {
        console.error('Upload error:', error);
        showError(error.message);
    } finally {
        hideLoading();
    }
}

// Handle message input changes
function handleMessageInput() {
    const hasText = messageInput.value.trim().length > 0;
    sendButton.disabled = !hasText || !currentImageData;
}

// Handle key press in message input
function handleKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Send message
async function sendMessage() {
    const message = messageInput.value.trim();
    
    if (!message || !currentImageData) {
        return;
    }
    
    // Add user message to chat
    addMessage('user', message);
    
    // Clear input and disable send button
    messageInput.value = '';
    sendButton.disabled = true;
    messageInput.disabled = true;
    
    // Show typing indicator
    const typingId = showTypingIndicator();
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                image_data: currentImageData,
                message: message,
                history: messageHistory
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to get response');
        }
        
        if (data.success) {
            // Add AI response
            addMessage('ai', data.response);
            
            // Add to message history
            messageHistory.push({
                user: message,
                ai: data.response
            });
        } else {
            throw new Error(data.error || 'Unknown error occurred');
        }
        
    } catch (error) {
        console.error('Chat error:', error);
        addMessage('ai', `Sorry, I encountered an error: ${error.message}`);
    } finally {
        // Remove typing indicator
        removeTypingIndicator(typingId);
        
        // Re-enable input
        messageInput.disabled = false;
        messageInput.focus();
    }
}

// Add message to chat
function addMessage(type, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const avatar = document.createElement('div');
    avatar.className = `message-avatar ${type}-avatar`;
    avatar.innerHTML = type === 'user' ? '<i class="fas fa-user"></i>' : '<i class="fas fa-robot"></i>';
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.textContent = content;
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(messageContent);
    
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Show typing indicator
function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message ai-message';
    typingDiv.id = 'typing-indicator';
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar ai-avatar';
    avatar.innerHTML = '<i class="fas fa-robot"></i>';
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.innerHTML = '<i class="fas fa-ellipsis-h"></i> Thinking...';
    
    typingDiv.appendChild(avatar);
    typingDiv.appendChild(messageContent);
    
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return 'typing-indicator';
}

// Remove typing indicator
function removeTypingIndicator(id) {
    const typingDiv = document.getElementById(id);
    if (typingDiv) {
        typingDiv.remove();
    }
}

// Change image
function changeImage() {
    // Reset to upload section
    uploadSection.style.display = 'flex';
    chatInterface.style.display = 'none';
    
    // Clear current data
    currentImageData = null;
    messageHistory = [];
    
    // Reset file input
    imageInput.value = '';
    
    // Clear chat messages
    chatMessages.innerHTML = '';
}

// Show loading overlay
function showLoading(text = 'Loading...') {
    loadingText.textContent = text;
    loadingOverlay.style.display = 'flex';
}

// Hide loading overlay
function hideLoading() {
    loadingOverlay.style.display = 'none';
}

// Show error modal
function showError(message) {
    errorMessage.textContent = message;
    errorModal.style.display = 'flex';
}

// Close error modal
function closeErrorModal() {
    errorModal.style.display = 'none';
}

// Utility functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function isImageFile(file) {
    const acceptedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp', 'image/bmp'];
    return acceptedTypes.includes(file.type);
}

// Add some visual feedback for better UX
document.addEventListener('dragover', function(e) {
    e.preventDefault();
});

document.addEventListener('drop', function(e) {
    e.preventDefault();
});

// Handle window resize for responsive design
window.addEventListener('resize', function() {
    if (chatMessages) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});

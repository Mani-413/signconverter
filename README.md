# 🎯 SignGemma - AI-Powered Sign Language Communication System

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Computer_Vision-orange.svg)](https://mediapipe.dev)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A comprehensive AI-powered bidirectional sign language communication system supporting sign-to-text conversion, text-to-sign generation, and multilingual voice assistance with 100+ language support.

## ✨ Features

### 🤟 Sign Language to Text
- **Real-time Recognition**: Convert sign language gestures to text instantly using MediaPipe
- **Hand Tracking**: Advanced hand landmark detection and pose estimation
- **Multi-language Support**: ASL and other sign language variants
- **Context-aware Processing**: Full-body pose analysis for better accuracy

### 📝 Text to Sign Language  
- **3D Avatar Generation**: Photorealistic 3D avatar rendering with smooth animations
- **Comprehensive Database**: Extensive gesture database with natural movements
- **Fallback Support**: Text-to-speech and visual text display alternatives
- **Multi-platform**: Works across all modern browsers and devices

### � Voice Assistant
- **Speech Recognition**: Google Cloud Speech API for accurate voice input
- **Multi-language Translation**: Support for 100+ languages via Google Translate
- **Text-to-Speech**: Natural voice synthesis in multiple languages
- **Real-time Processing**: WebSocket-based live communication

### 🌐 Web Interface
- **Responsive Design**: Mobile-friendly, accessible interface
- **Real-time Updates**: WebSocket communication for instant feedback
- **Multi-modal Input**: Camera, microphone, and text input support
- **Cross-platform**: Windows, macOS, Linux, iOS, and Android compatible

## 🚀 Quick Start

### Option 1: One-Click Launch (Windows)
```bash
# Double-click the batch file
launch_signgemma.bat
```

### Option 2: Python Setup Script
```bash
cd SignGemma
python run_signgemma.py
```

### Option 3: Manual Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

## 🌐 Access Points
- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs  
- **WebSocket Endpoint**: ws://localhost:8000/ws
- **Health Check**: http://localhost:8000/health

## 🏗️ Architecture

```
SignGemma/
├── backend/                    # Python FastAPI backend
│   ├── main.py                # Main application server
│   ├── config/                # Configuration management
│   ├── sign_to_text/          # Sign language recognition
│   │   ├── processor.py       # Main processing pipeline
│   │   ├── sign_model.py      # ML model interface
│   │   ├── hand_tracker.py    # Hand landmark tracking
│   │   └── pose_detector.py   # Pose estimation
│   ├── text_to_sign/          # Sign language generation
│   │   ├── generator.py       # Text-to-sign conversion
│   │   ├── avatar_renderer.py # 3D avatar rendering
│   │   └── sign_database.py   # Gesture database
│   └── voice_assistant/       # Voice processing
│       ├── assistant.py       # Main voice coordinator
│       └── translator.py      # Language translation
├── frontend/                  # Web interface
│   ├── index.html            # Main web page
│   ├── style.css             # Responsive styling
│   └── app.js                # Client-side logic
├── launch_signgemma.bat      # Windows quick launcher
├── run_signgemma.py          # Cross-platform setup script
└── README.md                 # This file
```

## ⚙️ Configuration

### Environment Setup
The system automatically creates `.env.example`. Configure as needed:

```env
# Google Cloud APIs (Optional - fallbacks provided)
GOOGLE_CLOUD_API_KEY=your_api_key_here
GOOGLE_APPLICATION_CREDENTIALS=path/to/credentials.json

# Server Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8000
RELOAD=True

# Model Configuration  
MODEL_CACHE_DIR=models
ENABLE_GPU=False
```

### System Requirements
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **CPU**: Multi-core processor recommended
- **Storage**: 2GB free space
- **Hardware**: Webcam and microphone for full functionality

## 📡 API Reference

### REST Endpoints
- `GET /` - Main web interface
- `GET /health` - System health status
- `POST /api/sign-to-text` - Process sign language video
- `POST /api/text-to-sign` - Generate sign language animation
- `POST /api/voice/speech-to-text` - Convert speech to text
- `POST /api/voice/text-to-speech` - Convert text to speech
- `POST /api/translate` - Translate text between languages

### WebSocket Communication
- `WS /ws` - Real-time bidirectional communication

### Example Usage
```javascript
// Sign language recognition
const formData = new FormData();
formData.append('video', videoFile);
fetch('/api/sign-to-text', {method: 'POST', body: formData});

// Text to sign language
fetch('/api/text-to-sign', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text: 'Hello World', language: 'ASL'})
});
```

## � Development

### Local Development Setup
```bash
# Clone and setup
git clone <repository-url>
cd SignGemma

# Install development dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn backend.main:app --reload
```

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/ -v
```

## 🐛 Troubleshooting

### Common Issues

**Import/Package Errors**
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

**Camera/Microphone Access**
- Grant browser permissions for camera and microphone
- Ensure no other applications are using the devices
- Try different browsers (Chrome/Firefox recommended)

**Performance Issues**
- Close unnecessary applications
- Enable GPU acceleration if available
- Reduce video resolution in browser settings

**Version Conflicts**
- Some packages may show version warnings (protobuf/TensorFlow)
- These are generally harmless and fallbacks are provided

### Getting Support
- Check browser developer console (F12) for client errors
- Review server terminal output for backend issues
- Ensure all system requirements are met

## 🤝 Contributing

We welcome contributions! Here's how to get started:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature-name`
3. **Make your changes** with proper tests
4. **Submit a pull request** with a clear description

### Development Guidelines
- Follow Python PEP 8 style guidelines
- Add docstrings to all functions and classes
- Include tests for new functionality
- Update documentation as needed

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## � Acknowledgments

- **[MediaPipe](https://mediapipe.dev)** for advanced computer vision capabilities
- **[Google Cloud APIs](https://cloud.google.com)** for speech and translation services  
- **[FastAPI](https://fastapi.tiangolo.com)** for the excellent web framework
- **[OpenCV](https://opencv.org)** for robust image processing
- **The global sign language community** for inspiration and valuable feedback

## 📞 Support & Contact

- **Issues**: Open a GitHub issue for bugs or feature requests
- **Documentation**: Full docs at http://localhost:8000/docs when running
- **Community**: Join our discussions for help and collaboration

---

**SignGemma** - Bridging communication barriers with AI-powered sign language technology 🤟✨
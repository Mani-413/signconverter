# SignGemma Project Structure

## Overview
This document provides a comprehensive overview of the SignGemma project structure and its components.

## Project Structure

```
SignGemma/
├── README.md                           # Main project documentation
├── requirements.txt                    # Python dependencies
├── setup.py                           # Setup and installation script
├── .env                               # Environment configuration
├── .gitignore                         # Git ignore rules
│
├── backend/                           # Python backend services
│   ├── main.py                        # FastAPI main application
│   ├── config/
│   │   └── settings.py               # Configuration settings
│   ├── api/
│   │   └── models.py                 # Pydantic API models
│   ├── sign_to_text/
│   │   ├── processor.py              # Main sign-to-text processor
│   │   ├── sign_model.py             # ML model wrapper
│   │   ├── hand_tracker.py           # MediaPipe hand tracking
│   │   └── pose_detector.py          # MediaPipe pose detection
│   ├── text_to_sign/
│   │   ├── generator.py              # Text-to-sign generator
│   │   ├── avatar_renderer.py        # 3D avatar rendering
│   │   ├── sign_database.py          # Sign language database
│   │   └── animation_generator.py    # Animation generation
│   └── voice_assistant/
│       ├── assistant.py              # Main voice assistant
│       ├── speech_processor.py       # Speech-to-text processing
│       ├── translator.py             # Google Translate integration
│       └── tts_engine.py             # Text-to-speech engine
│
├── frontend/                          # Web frontend
│   ├── index.html                     # Main HTML page
│   └── static/
│       ├── css/
│       │   └── style.css             # Main stylesheet
│       └── js/
│           ├── app.js                # Main application JS
│           ├── sign-to-text.js       # Sign recognition module
│           ├── text-to-sign.js       # Sign generation module
│           ├── voice-assistant.js    # Voice processing module
│           └── websocket.js          # WebSocket management
│
├── models/                            # ML models and data
│   ├── sign_recognition/             # Sign recognition models
│   ├── sign_database/               # Sign language database
│   ├── animation/                   # Animation models
│   └── avatars/                     # 3D avatar assets
│
├── data/                             # Application data
├── logs/                             # Application logs
├── temp/                             # Temporary files
├── uploads/                          # User uploads
│
├── tests/                            # Test files
│   ├── test_sign_to_text.py
│   ├── test_text_to_sign.py
│   └── test_voice_assistant.py
│
└── docs/                             # Documentation
    ├── api.md                        # API documentation
    ├── setup.md                      # Setup instructions
    └── development.md                # Development guide
```

## Key Components

### Backend Architecture

#### 1. **Sign-to-Text Module** (`backend/sign_to_text/`)
- **processor.py**: Main processing pipeline for video input
- **sign_model.py**: SignGemma ML model wrapper
- **hand_tracker.py**: MediaPipe hand landmark detection
- **pose_detector.py**: MediaPipe pose estimation

**Features:**
- Real-time video processing
- Hand and pose landmark detection
- ML-based sign recognition
- Multi-language translation

#### 2. **Text-to-Sign Module** (`backend/text_to_sign/`)
- **generator.py**: Text processing and sign sequence generation
- **avatar_renderer.py**: 3D avatar animation rendering
- **sign_database.py**: Sign language gesture database
- **animation_generator.py**: Animation keyframe generation

**Features:**
- Text parsing and tokenization
- Sign sequence generation
- 3D avatar rendering (3 styles)
- Fingerspelling fallback

#### 3. **Voice Assistant Module** (`backend/voice_assistant/`)
- **assistant.py**: Main voice processing coordinator
- **speech_processor.py**: Google Speech-to-Text integration
- **translator.py**: Google Translate API wrapper
- **tts_engine.py**: Google Text-to-Speech synthesis

**Features:**
- Real-time speech recognition
- Multi-language translation
- Text-to-speech synthesis
- Voice activity detection

### Frontend Architecture

#### 1. **Web Interface** (`frontend/`)
- **index.html**: Single-page application
- **style.css**: Responsive design with dark/light themes
- **app.js**: Main application logic and navigation
- **Module-specific JS**: Individual feature implementations

**Features:**
- Responsive design (mobile/desktop)
- Real-time video display
- WebSocket integration
- Multi-tab interface

### Data Flow

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Video Input   │    │  Audio Input    │    │  Text Input     │
│  (Camera/File)  │    │  (Microphone)   │    │  (Keyboard)     │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          ▼                      ▼                      ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Sign Detection  │    │ Speech-to-Text  │    │ Text Processing │
│   (MediaPipe)   │    │ (Google STT)    │    │   (NLP/Parsing) │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          ▼                      ▼                      ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Sign Recognition│    │   Translation   │    │ Sign Generation │
│ (ML Inference)  │    │(Google Translate│    │  (Database +    │
└─────────┬───────┘    └─────────┬───────┘    │   Animation)    │
          │                      │            └─────────┬───────┘
          ▼                      ▼                      ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Text Output   │    │  Text-to-Speech │    │ Avatar Animation│
│ (Multi-language)│    │  (Google TTS)   │    │   (3D Render)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **MediaPipe**: Computer vision and hand tracking
- **TensorFlow/PyTorch**: Machine learning inference
- **Google Cloud APIs**: Speech, Translation, TTS
- **OpenCV**: Video processing
- **SQLAlchemy**: Database ORM
- **WebSockets**: Real-time communication

### Frontend
- **HTML5**: Modern web standards
- **CSS3**: Responsive design with Flexbox/Grid
- **Vanilla JavaScript**: No framework dependencies
- **WebRTC**: Camera and microphone access
- **Canvas API**: Video overlay and drawing
- **WebSocket API**: Real-time server communication

### Computer Vision
- **MediaPipe Hands**: Hand landmark detection
- **MediaPipe Pose**: Pose estimation
- **OpenCV**: Video processing and manipulation

### Machine Learning
- **SignGemma Models**: Custom sign language recognition
- **TensorFlow**: Model inference
- **NumPy**: Numerical computations
- **Scikit-learn**: Data preprocessing

### APIs and Services
- **Google Speech-to-Text**: Speech recognition
- **Google Cloud Translate**: Multi-language translation  
- **Google Text-to-Speech**: Voice synthesis
- **Custom REST API**: Backend services
- **WebSocket API**: Real-time features

## Configuration

### Environment Variables (.env)
```
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true

# Google Cloud APIs
GOOGLE_APPLICATION_CREDENTIALS=path/to/credentials.json
GOOGLE_CLOUD_PROJECT=your-project-id

# Model Configuration
SIGN_MODEL_PATH=./models/sign_recognition/signgemma_asl_v1.h5
CONFIDENCE_THRESHOLD=0.7

# Media Settings
MAX_UPLOAD_SIZE=50MB
VIDEO_QUALITY=720p
AUDIO_SAMPLE_RATE=16000
```

### Key Configuration Files
- **settings.py**: Central configuration management
- **requirements.txt**: Python dependencies
- **.env**: Environment variables
- **setup.py**: Installation and setup script

## Development Workflow

1. **Setup**: Run `python setup.py` for initial setup
2. **Development**: Start server with `python backend/main.py`
3. **Testing**: Access at `http://localhost:8000`
4. **API Docs**: Available at `http://localhost:8000/docs`
5. **WebSocket**: Connect to `ws://localhost:8000/ws/realtime`

## Deployment Considerations

### Production Setup
- Set `DEBUG=false` in environment
- Configure proper SSL certificates
- Set up Google Cloud credentials
- Use production WSGI server (Gunicorn)
- Configure reverse proxy (Nginx)

### Scalability
- Horizontal scaling with load balancer
- Separate model inference servers
- Redis for session management
- CDN for static assets
- Database optimization

This architecture provides a solid foundation for the SignGemma AI-powered sign language communication system, with clear separation of concerns and modular design for easy maintenance and extension.
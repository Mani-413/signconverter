#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SignConverter - Sign to Text Detection System
Beautiful Modern Design with Real-time Hand Gesture Recognition
"""

import cv2
import mediapipe as mp
import numpy as np
from flask import Flask, render_template_string, Response, jsonify
import threading
import time
from datetime import datetime
import webbrowser

app = Flask(__name__)

# MediaPipe setup
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Global variables
camera = None
is_running = False
current_sign = "👋 Ready to detect signs"
detected_text = []
confidence_level = 0

# Enhanced sign recognition patterns
SIGN_PATTERNS = {
    'HELLO': {'emoji': '👋', 'description': 'Wave your hand'},
    'THANK YOU': {'emoji': '🙏', 'description': 'Hands together'},
    'YES': {'emoji': '👍', 'description': 'Thumbs up'},
    'NO': {'emoji': '👎', 'description': 'Thumbs down'},
    'OK': {'emoji': '👌', 'description': 'OK gesture'},
    'LOVE': {'emoji': '❤️', 'description': 'Heart gesture'},
    'PEACE': {'emoji': '✌️', 'description': 'Peace sign'},
    'PLEASE': {'emoji': '🙏', 'description': 'Palms together'},
    'HELP': {'emoji': '🆘', 'description': 'SOS gesture'},
    'STOP': {'emoji': '✋', 'description': 'Open palm forward'},
}

def detect_hand_gesture(hand_landmarks):
    """Detect hand gestures based on landmark positions"""
    global current_sign, confidence_level
    
    if not hand_landmarks:
        return None
    
    # Get finger states (extended or not)
    fingers = []
    landmarks = hand_landmarks.landmark
    
    # Thumb
    if landmarks[4].x < landmarks[3].x:
        fingers.append(1)
    else:
        fingers.append(0)
    
    # Other fingers
    for i in [8, 12, 16, 20]:
        if landmarks[i].y < landmarks[i-2].y:
            fingers.append(1)
        else:
            fingers.append(0)
    
    # Pattern matching
    total_fingers = sum(fingers)
    
    if total_fingers == 5:
        current_sign = "HELLO"
        confidence_level = 85
    elif total_fingers == 0:
        current_sign = "YES"
        confidence_level = 90
    elif fingers == [1, 0, 0, 0, 0]:
        current_sign = "THANK YOU"
        confidence_level = 88
    elif fingers == [0, 1, 1, 0, 0]:
        current_sign = "PEACE"
        confidence_level = 92
    elif fingers == [1, 1, 0, 0, 1]:
        current_sign = "LOVE"
        confidence_level = 87
    else:
        current_sign = "Detecting..."
        confidence_level = 0
    
    return current_sign

def generate_frames():
    """Generate video frames with hand detection"""
    global camera, is_running
    
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    while is_running:
        success, frame = camera.read()
        if not success:
            break
        
        # Flip frame horizontally
        frame = cv2.flip(frame, 1)
        
        # Convert to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process with MediaPipe
        results = hands.process(rgb_frame)
        
        # Draw hand landmarks
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(
                    frame, 
                    hand_landmarks, 
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=4),
                    mp_drawing.DrawingSpec(color=(255, 0, 255), thickness=2)
                )
                
                # Detect gesture
                detect_hand_gesture(hand_landmarks)
        
        # Encode frame
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    
    camera.release()

# HTML Template with Beautiful Design
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SignConverter - Sign to Text</title>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;800&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        :root {
            --primary: #6366f1;
            --secondary: #8b5cf6;
            --accent: #ec4899;
            --success: #10b981;
            --warning: #f59e0b;
            --dark: #1e293b;
            --light: #f8fafc;
        }
        
        body {
            font-family: 'Poppins', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
            min-height: 100vh;
            padding: 20px;
            position: relative;
            overflow-x: hidden;
        }
        
        /* Animated background particles */
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: radial-gradient(circle at 20% 50%, rgba(255,255,255,0.1) 0%, transparent 50%),
                        radial-gradient(circle at 80% 80%, rgba(255,255,255,0.1) 0%, transparent 50%),
                        radial-gradient(circle at 40% 20%, rgba(255,255,255,0.1) 0%, transparent 50%);
            animation: pulse 8s ease-in-out infinite;
            z-index: 0;
            pointer-events: none;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.8; transform: scale(1.05); }
        }
        
        .container {
            max-width: 1600px;
            margin: 0 auto;
            position: relative;
            z-index: 1;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 40px;
            animation: fadeInDown 0.8s ease-out;
        }
        
        @keyframes fadeInDown {
            from {
                opacity: 0;
                transform: translateY(-30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .header h1 {
            font-size: 3.5rem;
            font-weight: 800;
            margin-bottom: 15px;
            background: linear-gradient(90deg, #fff 0%, #e0e7ff 50%, #fce7f3 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            text-shadow: 0 5px 15px rgba(0,0,0,0.3);
            letter-spacing: -1px;
        }
        
        .header p {
            font-size: 1.3rem;
            opacity: 0.95;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
            font-weight: 300;
        }
        
        .main-grid {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 30px;
            animation: fadeInUp 0.8s ease-out 0.2s backwards;
        }
        
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .card {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border-radius: 25px;
            padding: 30px;
            box-shadow: 0 25px 70px rgba(0, 0, 0, 0.2);
            border: 1px solid rgba(255, 255, 255, 0.3);
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        .card:hover {
            transform: translateY(-8px);
            box-shadow: 0 35px 90px rgba(0, 0, 0, 0.3);
        }
        
        .card h2 {
            color: var(--primary);
            font-size: 1.8rem;
            font-weight: 700;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .video-container {
            position: relative;
            background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
            border-radius: 20px;
            overflow: hidden;
            height: 600px;
            margin-bottom: 25px;
            box-shadow: inset 0 4px 15px rgba(0, 0, 0, 0.4),
                        0 10px 30px rgba(0, 0, 0, 0.3);
            border: 3px solid rgba(255, 255, 255, 0.1);
        }
        
        .video-container::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: radial-gradient(circle at center, transparent 0%, rgba(0,0,0,0.3) 100%);
            pointer-events: none;
            z-index: 1;
        }
        
        #videoFeed {
            width: 100%;
            height: 100%;
            object-fit: cover;
            position: relative;
            z-index: 0;
        }
        
        .video-overlay {
            position: absolute;
            top: 20px;
            left: 20px;
            background: rgba(0, 0, 0, 0.7);
            backdrop-filter: blur(10px);
            color: white;
            padding: 12px 20px;
            border-radius: 12px;
            font-weight: 600;
            z-index: 2;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .status-dot {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: var(--success);
            animation: blink 1.5s ease-in-out infinite;
        }
        
        @keyframes blink {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }
        
        .detection-panel {
            background: linear-gradient(135deg, #e0e7ff 0%, #f0f9ff 50%, #fce7f3 100%);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 25px;
            text-align: center;
            box-shadow: inset 0 2px 10px rgba(99, 102, 241, 0.1);
            border: 2px solid rgba(99, 102, 241, 0.2);
        }
        
        .detected-sign {
            font-size: 6rem;
            margin-bottom: 20px;
            animation: bounce 2s ease-in-out infinite;
            filter: drop-shadow(0 5px 10px rgba(0, 0, 0, 0.2));
        }
        
        @keyframes bounce {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-10px); }
        }
        
        .sign-name {
            font-size: 2rem;
            font-weight: 700;
            color: var(--primary);
            margin-bottom: 15px;
        }
        
        .confidence-container {
            margin: 20px 0;
        }
        
        .confidence-label {
            font-weight: 600;
            color: var(--dark);
            margin-bottom: 10px;
            font-size: 0.95rem;
        }
        
        .confidence-bar {
            width: 100%;
            height: 35px;
            background: rgba(255, 255, 255, 0.5);
            border-radius: 20px;
            overflow: hidden;
            box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.1);
        }
        
        .confidence-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--success) 0%, var(--primary) 100%);
            transition: width 0.5s cubic-bezier(0.4, 0, 0.2, 1);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 700;
            font-size: 1rem;
            box-shadow: 0 2px 10px rgba(99, 102, 241, 0.3);
        }
        
        .controls {
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            justify-content: center;
        }
        
        .btn {
            padding: 16px 32px;
            border: none;
            border-radius: 15px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: inline-flex;
            align-items: center;
            gap: 10px;
            box-shadow: 0 5px 20px rgba(0, 0, 0, 0.15);
            position: relative;
            overflow: hidden;
        }
        
        .btn::before {
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            width: 0;
            height: 0;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.4);
            transform: translate(-50%, -50%);
            transition: width 0.6s, height 0.6s;
        }
        
        .btn:hover::before {
            width: 400px;
            height: 400px;
        }
        
        .btn span {
            position: relative;
            z-index: 1;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            color: white;
        }
        
        .btn-success {
            background: linear-gradient(135deg, var(--success) 0%, #059669 100%);
            color: white;
        }
        
        .btn-warning {
            background: linear-gradient(135deg, var(--warning) 0%, #d97706 100%);
            color: white;
        }
        
        .btn-danger {
            background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
            color: white;
        }
        
        .btn-record {
            background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%);
            color: white;
            animation: pulse 2s infinite;
        }
        
        .btn-record.recording {
            background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
            animation: recordingPulse 1s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.8; }
        }
        
        @keyframes recordingPulse {
            0%, 100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.7); }
            50% { transform: scale(1.05); box-shadow: 0 0 0 10px rgba(220, 38, 38, 0); }
        }
        
        .btn:hover {
            transform: translateY(-4px);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
        }
        
        .btn:active {
            transform: translateY(-2px);
        }
        
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none !important;
        }
        
        .text-output {
            background: white;
            border: 3px solid var(--primary);
            border-radius: 15px;
            padding: 20px;
            min-height: 150px;
            max-height: 250px;
            overflow-y: auto;
            font-size: 1.1rem;
            line-height: 1.8;
            color: var(--dark);
            box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.05);
        }
        
        .text-output:empty::before {
            content: 'Detected text will appear here...';
            color: #9ca3af;
            font-style: italic;
        }
        
        .sign-guide {
            background: white;
            border-radius: 15px;
            padding: 20px;
            max-height: 400px;
            overflow-y: auto;
        }
        
        .guide-item {
            display: flex;
            align-items: center;
            gap: 15px;
            padding: 15px;
            margin-bottom: 10px;
            background: linear-gradient(135deg, #f8fafc 0%, #e0e7ff 100%);
            border-radius: 12px;
            transition: all 0.3s;
            cursor: pointer;
        }
        
        .guide-item:hover {
            transform: translateX(5px);
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        }
        
        .guide-emoji {
            font-size: 2.5rem;
            filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.2));
        }
        
        .guide-text h3 {
            color: var(--primary);
            font-size: 1.2rem;
            margin-bottom: 5px;
        }
        
        .guide-text p {
            color: #64748b;
            font-size: 0.9rem;
        }
        
        @media (max-width: 1200px) {
            .main-grid {
                grid-template-columns: 1fr;
            }
            
            .header h1 {
                font-size: 2.5rem;
            }
        }
        
        /* Scrollbar styling */
        ::-webkit-scrollbar {
            width: 10px;
        }
        
        ::-webkit-scrollbar-track {
            background: #f1f5f9;
            border-radius: 10px;
        }
        
        ::-webkit-scrollbar-thumb {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            border-radius: 10px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: linear-gradient(135deg, var(--secondary), var(--accent));
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤟 SignConverter - Sign to Text</h1>
            <p>Real-time Hand Gesture Recognition with AI</p>
        </div>
        
        <div class="main-grid">
            <!-- Left Column: Video and Detection -->
            <div>
                <div class="card">
                    <h2>📹 Live Camera Feed</h2>
                    <div class="video-container">
                        <img id="videoFeed" src="/video_feed" alt="Camera Feed">
                        <div class="video-overlay">
                            <div class="status-dot"></div>
                            <span>LIVE</span>
                        </div>
                    </div>
                    
                    <div class="controls">
                        <button class="btn btn-success" onclick="startCamera()">
                            <span>▶️ Start Camera</span>
                        </button>
                        <button class="btn btn-danger" onclick="stopCamera()">
                            <span>⏹️ Stop Camera</span>
                        </button>
                        <button class="btn btn-record" id="recordBtn" onclick="toggleRecording()">
                            <span>⏺️ Start Recording</span>
                        </button>
                        <button class="btn btn-warning" onclick="clearText()">
                            <span>🗑️ Clear Text</span>
                        </button>
                        <button class="btn btn-primary" onclick="saveTranscript()">
                            <span>💾 Save</span>
                        </button>
                    </div>
                    
                    <!-- Recording Status -->
                    <div id="recordingStatus" style="display: none; margin-top: 15px; padding: 15px; background: #fee; border-radius: 10px; text-align: center;">
                        <span style="color: #dc3545; font-weight: 600;">⏺️ Recording in Progress...</span>
                        <span id="recordingTime" style="display: block; margin-top: 5px; color: #666;">00:00</span>
                    </div>
                </div>
                
                <div class="card">
                    <h2>📝 Detected Text</h2>
                    <div class="text-output" id="textOutput"></div>
                </div>
            </div>
            
            <!-- Right Column: Detection Info and Guide -->
            <div>
                <div class="card">
                    <h2>🎯 Current Detection</h2>
                    <div class="detection-panel">
                        <div class="detected-sign" id="detectedSign">👋</div>
                        <div class="sign-name" id="signName">Ready</div>
                        <div class="confidence-container">
                            <div class="confidence-label">Confidence Level</div>
                            <div class="confidence-bar">
                                <div class="confidence-fill" id="confidenceFill" style="width: 0%">
                                    <span id="confidenceText">0%</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="card">
                    <h2>📚 Sign Guide</h2>
                    <div class="sign-guide">
                        <div class="guide-item">
                            <div class="guide-emoji">👋</div>
                            <div class="guide-text">
                                <h3>HELLO</h3>
                                <p>Wave your hand with all fingers extended</p>
                            </div>
                        </div>
                        <div class="guide-item">
                            <div class="guide-emoji">🙏</div>
                            <div class="guide-text">
                                <h3>THANK YOU</h3>
                                <p>Bring hands together in prayer position</p>
                            </div>
                        </div>
                        <div class="guide-item">
                            <div class="guide-emoji">👍</div>
                            <div class="guide-text">
                                <h3>YES</h3>
                                <p>Thumbs up gesture</p>
                            </div>
                        </div>
                        <div class="guide-item">
                            <div class="guide-emoji">✌️</div>
                            <div class="guide-text">
                                <h3>PEACE</h3>
                                <p>Index and middle finger extended</p>
                            </div>
                        </div>
                        <div class="guide-item">
                            <div class="guide-emoji">❤️</div>
                            <div class="guide-text">
                                <h3>LOVE</h3>
                                <p>Thumb, index, and pinky extended</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let updateInterval = null;
        
        function startCamera() {
            fetch('/start_camera', {method: 'POST'})
                .then(response => response.json())
                .then(data => {
                    console.log('Camera started');
                    startUpdates();
                });
        }
        
        function stopCamera() {
            fetch('/stop_camera', {method: 'POST'})
                .then(response => response.json())
                .then(data => {
                    console.log('Camera stopped');
                    stopUpdates();
                });
        }
        
        function clearText() {
            document.getElementById('textOutput').innerHTML = '';
        }
        
        function saveTranscript() {
            const text = document.getElementById('textOutput').innerText;
            const blob = new Blob([text], {type: 'text/plain'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'sign_transcript_' + new Date().getTime() + '.txt';
            a.click();
        }
        
        function startUpdates() {
            updateInterval = setInterval(updateDetection, 500);
        }
        
        function stopUpdates() {
            if (updateInterval) {
                clearInterval(updateInterval);
            }
        }
        
        function updateDetection() {
            fetch('/get_detection')
                .then(response => response.json())
                .then(data => {
                    if (data.sign && data.sign !== 'Detecting...') {
                        const signInfo = data.sign_info;
                        document.getElementById('detectedSign').textContent = signInfo.emoji;
                        document.getElementById('signName').textContent = data.sign;
                        
                        const confidence = data.confidence;
                        document.getElementById('confidenceFill').style.width = confidence + '%';
                        document.getElementById('confidenceText').textContent = confidence + '%';
                        
                        // Add to text output
                        if (confidence > 70) {
                            const output = document.getElementById('textOutput');
                            if (!output.textContent.includes(data.sign)) {
                                output.textContent += data.sign + ' ';
                            }
                        }
                    }
                });
        }
        
        // Auto-start updates when page loads
        setTimeout(startUpdates, 1000);
        
        // Video Recording Variables
        let mediaRecorder = null;
        let recordedChunks = [];
        let isRecording = false;
        let recordingStartTime = null;
        let recordingTimer = null;
        
        function toggleRecording() {
            if (!isRecording) {
                startRecording();
            } else {
                stopRecording();
            }
        }
        
        async function startRecording() {
            try {
                // Get the video stream from the camera feed
                const canvas = document.createElement('canvas');
                const ctx = canvas.getContext('2d');
                const videoFeed = document.getElementById('videoFeed');
                
                // Set canvas dimensions
                canvas.width = videoFeed.naturalWidth || 640;
                canvas.height = videoFeed.naturalHeight || 480;
                
                // Create a video stream from canvas
                const stream = canvas.captureStream(30); // 30 FPS
                
                // Capture frames from video feed to canvas
                const captureFrame = () => {
                    if (isRecording) {
                        ctx.drawImage(videoFeed, 0, 0, canvas.width, canvas.height);
                        requestAnimationFrame(captureFrame);
                    }
                };
                
                // Start recording
                mediaRecorder = new MediaRecorder(stream, {
                    mimeType: 'video/webm;codecs=vp9',
                    videoBitsPerSecond: 2500000
                });
                
                recordedChunks = [];
                
                mediaRecorder.ondataavailable = (event) => {
                    if (event.data.size > 0) {
                        recordedChunks.push(event.data);
                    }
                };
                
                mediaRecorder.onstop = () => {
                    const blob = new Blob(recordedChunks, { type: 'video/webm' });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'sign_recording_' + new Date().getTime() + '.webm';
                    a.click();
                    URL.revokeObjectURL(url);
                    
                    // Show success message
                    alert('✅ Video recording saved successfully!');
                };
                
                mediaRecorder.start(100); // Collect data every 100ms
                isRecording = true;
                
                // Start capturing frames
                captureFrame();
                
                // Update UI
                document.getElementById('recordBtn').innerHTML = '<span>⏹️ Stop Recording</span>';
                document.getElementById('recordBtn').classList.add('recording');
                document.getElementById('recordingStatus').style.display = 'block';
                
                // Start timer
                recordingStartTime = Date.now();
                updateRecordingTimer();
                recordingTimer = setInterval(updateRecordingTimer, 1000);
                
            } catch (error) {
                console.error('Error starting recording:', error);
                alert('❌ Failed to start recording. Please make sure the camera is running.');
            }
        }
        
        function stopRecording() {
            if (mediaRecorder && isRecording) {
                isRecording = false;
                mediaRecorder.stop();
                
                // Update UI
                document.getElementById('recordBtn').innerHTML = '<span>⏺️ Start Recording</span>';
                document.getElementById('recordBtn').classList.remove('recording');
                document.getElementById('recordingStatus').style.display = 'none';
                
                // Stop timer
                if (recordingTimer) {
                    clearInterval(recordingTimer);
                    recordingTimer = null;
                }
            }
        }
        
        function updateRecordingTimer() {
            if (recordingStartTime) {
                const elapsed = Math.floor((Date.now() - recordingStartTime) / 1000);
                const minutes = Math.floor(elapsed / 60).toString().padStart(2, '0');
                const seconds = (elapsed % 60).toString().padStart(2, '0');
                document.getElementById('recordingTime').textContent = minutes + ':' + seconds;
            }
        }
        
        // Stop recording when camera is stopped
        const originalStopCamera = stopCamera;
        stopCamera = function() {
            if (isRecording) {
                stopRecording();
            }
            originalStopCamera();
        };
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/start_camera', methods=['POST'])
def start_camera():
    global is_running
    is_running = True
    return jsonify({'status': 'started'})

@app.route('/stop_camera', methods=['POST'])
def stop_camera():
    global is_running, camera
    is_running = False
    if camera:
        camera.release()
    return jsonify({'status': 'stopped'})

@app.route('/get_detection')
def get_detection():
    global current_sign, confidence_level
    sign_info = SIGN_PATTERNS.get(current_sign, {'emoji': '👋', 'description': 'Unknown'})
    return jsonify({
        'sign': current_sign,
        'confidence': confidence_level,
        'sign_info': sign_info
    })

def open_browser():
    time.sleep(2)
    webbrowser.open('http://localhost:7600')

if __name__ == '__main__':
    # Set UTF-8 encoding for Windows console
    import sys
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except:
            pass
    
    print("\n" + "="*70)
    try:
        print("🤟 SIGNCONVERTER - SIGN TO TEXT DETECTION SYSTEM")
    except:
        print("SIGNCONVERTER - SIGN TO TEXT DETECTION SYSTEM")
    print("="*70)
    try:
        print("🎨 Beautiful Modern Design with Real-time Detection")
        print("🌐 Access at: http://localhost:7600")
    except:
        print("Beautiful Modern Design with Real-time Detection")
        print("Access at: http://localhost:7600")
    print("="*70 + "\n")
    
    # Start browser
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run server
    try:
        try:
            print("🚀 Starting server...")
            print("✅ Server is running. Press Ctrl+C to stop.\n")
        except:
            print("Starting server...")
            print("Server is running. Press Ctrl+C to stop.\n")
        app.run(debug=False, host='0.0.0.0', port=7600, threaded=True)
    except KeyboardInterrupt:
        try:
            print("\n\n👋 Server stopped")
        except:
            print("\n\nServer stopped")
        is_running = False
        if camera:
            camera.release()

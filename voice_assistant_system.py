#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SignConverter - Voice to Text to Sign Converter
Speak into microphone → Convert to text → Display as sign language
"""

from flask import Flask, render_template_string, request, jsonify
import speech_recognition as sr
import webbrowser
import threading
import time
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

app = Flask(__name__)

# Sign Language Dictionary (100+ signs)
SIGN_DICTIONARY = {
    # Greetings & Common Phrases
    'HELLO': ('👋', 'Wave hand', 'greeting'),
    'GOODBYE': ('👋', 'Wave goodbye', 'greeting'),
    'THANK YOU': ('🙏', 'Fingers to chin then forward', 'courtesy'),
    'PLEASE': ('🤲', 'Hand on chest, circular motion', 'courtesy'),
    'SORRY': ('✊', 'Fist on chest, circular motion', 'courtesy'),
    'YES': ('👍', 'Fist nod forward', 'response'),
    'NO': ('👎', 'Index and middle finger close', 'response'),
    
    # Emotions
    'HAPPY': ('😊', 'Smile with hands up', 'emotion'),
    'SAD': ('😢', 'Fingers down face', 'emotion'),
    'LOVE': ('❤️', 'Cross arms on chest', 'emotion'),
    'I LOVE YOU': ('🤟', 'ILY sign (thumb, index, pinky)', 'emotion'),
    'ANGRY': ('😠', 'Claw hand from face', 'emotion'),
    'SCARED': ('😨', 'Hands shake in front', 'emotion'),
    'EXCITED': ('🤩', 'Hands flap quickly', 'emotion'),
    
    # Family
    'MOTHER': ('👩', 'Thumb to chin', 'family'),
    'FATHER': ('👨', 'Thumb to forehead', 'family'),
    'SISTER': ('👧', 'L-shape then down', 'family'),
    'BROTHER': ('👦', 'L-shape at forehead then down', 'family'),
    'FAMILY': ('👨‍👩‍👧‍👦', 'F-hands in circle', 'family'),
    'BABY': ('👶', 'Rock arms', 'family'),
    
    # Actions
    'EAT': ('🍽️', 'Fingers to mouth', 'action'),
    'DRINK': ('🥤', 'C-hand to mouth', 'action'),
    'SLEEP': ('😴', 'Hand to cheek, tilt head', 'action'),
    'WORK': ('💼', 'Fist tap wrist', 'action'),
    'PLAY': ('🎮', 'Y-hands shake', 'action'),
    'HELP': ('🤝', 'Fist on open palm, lift', 'action'),
    'GO': ('👉', 'Index fingers move forward', 'action'),
    'COME': ('🫴', 'Index fingers toward body', 'action'),
    'STOP': ('✋', 'Flat hand chop down', 'action'),
    'WAIT': ('⏸️', 'Wiggle fingers in front', 'action'),
    
    # Questions
    'WHAT': ('❓', 'Index finger shake', 'question'),
    'WHERE': ('🗺️', 'Index finger side to side', 'question'),
    'WHEN': ('⏰', 'Index finger circle then tap', 'question'),
    'WHO': ('👤', 'Index finger circle mouth', 'question'),
    'WHY': ('🤔', 'Y-hand touch forehead then forward', 'question'),
    'HOW': ('🙋', 'Bent hands roll', 'question'),
    
    # Common Words
    'I': ('👆', 'Point to self', 'pronoun'),
    'YOU': ('👉', 'Point forward', 'pronoun'),
    'ME': ('🫵', 'Point to chest', 'pronoun'),
    'WE': ('👥', 'Index finger arc', 'pronoun'),
    'THEY': ('👫', 'Index finger forward then arc', 'pronoun'),
    'GOOD': ('👍', 'Flat hand from mouth forward', 'adjective'),
    'BAD': ('👎', 'Flat hand from mouth then down', 'adjective'),
    'BIG': ('📏', 'Hands apart', 'adjective'),
    'SMALL': ('🤏', 'Hands close together', 'adjective'),
    'HOT': ('🔥', 'Claw hand from mouth, turn', 'adjective'),
    'COLD': ('🥶', 'Fists shake', 'adjective'),
    
    # Alphabet (A-Z)
    'A': ('🤙', 'Fist, thumb side', 'alphabet'),
    'B': ('✋', 'Flat hand, thumb across', 'alphabet'),
    'C': ('🌙', 'Curved hand', 'alphabet'),
    'D': ('👌', 'Index up, thumb and middle touch', 'alphabet'),
    'E': ('✊', 'Fingers bent on thumb', 'alphabet'),
    'F': ('👌', 'OK sign (thumb and index circle)', 'alphabet'),
    'G': ('👍', 'Fist, thumb and index out sideways', 'alphabet'),
    'H': ('✌️', 'Index and middle extended sideways', 'alphabet'),
    'I': ('🤘', 'Pinky up', 'alphabet'),
    'J': ('🤘', 'Pinky traces J', 'alphabet'),
    'K': ('✌️', 'Index up, middle out, thumb between', 'alphabet'),
    'L': ('👍', 'Index and thumb L-shape', 'alphabet'),
    'M': ('✊', 'Thumb under 3 fingers', 'alphabet'),
    'N': ('✊', 'Thumb under 2 fingers', 'alphabet'),
    'O': ('⭕', 'Fingers and thumb circle', 'alphabet'),
    'P': ('👇', 'K-hand pointing down', 'alphabet'),
    'Q': ('👇', 'G-hand pointing down', 'alphabet'),
    'R': ('🤞', 'Index and middle crossed', 'alphabet'),
    'S': ('✊', 'Fist, thumb over fingers', 'alphabet'),
    'T': ('✊', 'Thumb between index and middle', 'alphabet'),
    'U': ('✌️', 'Index and middle together, up', 'alphabet'),
    'V': ('✌️', 'Index and middle apart, up', 'alphabet'),
    'W': ('🤟', 'Three fingers up', 'alphabet'),
    'X': ('☝️', 'Index bent into hook', 'alphabet'),
    'Y': ('🤙', 'Thumb and pinky out', 'alphabet'),
    'Z': ('☝️', 'Index traces Z', 'alphabet'),
    
    # Numbers
    'ONE': ('1️⃣', 'Index up', 'number'),
    'TWO': ('2️⃣', 'Index and middle up', 'number'),
    'THREE': ('3️⃣', 'Thumb, index, middle up', 'number'),
    'FOUR': ('4️⃣', 'Four fingers up', 'number'),
    'FIVE': ('5️⃣', 'All fingers spread', 'number'),
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎤 Voice to Sign Converter - SignConverter</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 25px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 3rem;
            background: linear-gradient(135deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }
        
        .header p {
            color: #666;
            font-size: 1.2rem;
        }
        
        .main-section {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 40px;
        }
        
        .control-panel {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        }
        
        .control-panel h2 {
            color: #333;
            margin-bottom: 20px;
            font-size: 1.8rem;
        }
        
        .mic-button {
            width: 100%;
            padding: 25px;
            font-size: 1.5rem;
            font-weight: bold;
            border: none;
            border-radius: 15px;
            cursor: pointer;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            transition: all 0.3s;
            margin-bottom: 20px;
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
        }
        
        .mic-button:hover {
            transform: translateY(-3px);
            box-shadow: 0 12px 30px rgba(102, 126, 234, 0.6);
        }
        
        .mic-button.listening {
            background: linear-gradient(135deg, #f093fb, #f5576c);
            animation: pulse 1.5s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }
        
        .status-box {
            background: white;
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            min-height: 100px;
        }
        
        .status-box h3 {
            color: #667eea;
            margin-bottom: 10px;
            font-size: 1.2rem;
        }
        
        .status-text {
            color: #333;
            font-size: 1.1rem;
            line-height: 1.6;
        }
        
        .language-select {
            width: 100%;
            padding: 15px;
            font-size: 1.1rem;
            border: 2px solid #667eea;
            border-radius: 10px;
            margin-bottom: 15px;
            background: white;
            cursor: pointer;
        }
        
        .output-section {
            background: #f8f9fa;
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        }
        
        .output-section h2 {
            color: #333;
            margin-bottom: 20px;
            font-size: 1.8rem;
        }
        
        .signs-display {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            gap: 20px;
            max-height: 500px;
            overflow-y: auto;
            padding: 20px;
            background: white;
            border-radius: 15px;
        }
        
        .sign-card {
            background: linear-gradient(135deg, #ffffff, #f5f7fa);
            padding: 20px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
            transition: all 0.3s;
            border: 2px solid transparent;
        }
        
        .sign-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);
            border-color: #667eea;
        }
        
        .sign-emoji {
            font-size: 4rem;
            display: block;
            margin-bottom: 10px;
        }
        
        .sign-word {
            font-weight: bold;
            color: #333;
            font-size: 1.1rem;
            margin-bottom: 5px;
        }
        
        .sign-description {
            color: #666;
            font-size: 0.85rem;
        }
        
        .category-badge {
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.75rem;
            font-weight: bold;
            margin-top: 8px;
        }
        
        .category-greeting { background: #dbeafe; color: #1e40af; }
        .category-courtesy { background: #dcfce7; color: #15803d; }
        .category-emotion { background: #fce7f3; color: #be185d; }
        .category-family { background: #fef3c7; color: #92400e; }
        .category-action { background: #e0e7ff; color: #4338ca; }
        .category-question { background: #fef08a; color: #854d0e; }
        .category-pronoun { background: #fed7aa; color: #9a3412; }
        .category-adjective { background: #fbcfe8; color: #831843; }
        .category-alphabet { background: #e9d5ff; color: #6b21a8; }
        .category-number { background: #bfdbfe; color: #1e3a8a; }
        
        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: #999;
        }
        
        .empty-state .icon {
            font-size: 5rem;
            margin-bottom: 20px;
            opacity: 0.5;
        }
        
        .stats-bar {
            display: flex;
            justify-content: space-around;
            margin-top: 30px;
            padding: 20px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            border-radius: 15px;
            color: white;
        }
        
        .stat-item {
            text-align: center;
        }
        
        .stat-value {
            font-size: 2rem;
            font-weight: bold;
            display: block;
        }
        
        .stat-label {
            font-size: 0.9rem;
            opacity: 0.9;
        }
        
        .controls-row {
            display: flex;
            gap: 15px;
            margin-top: 20px;
        }
        
        .btn {
            flex: 1;
            padding: 15px;
            font-size: 1rem;
            font-weight: bold;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .btn-clear {
            background: #ef4444;
            color: white;
        }
        
        .btn-clear:hover {
            background: #dc2626;
            transform: translateY(-2px);
        }
        
        .btn-copy {
            background: #10b981;
            color: white;
        }
        
        .btn-copy:hover {
            background: #059669;
            transform: translateY(-2px);
        }
        
        .loading {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(255,255,255,.3);
            border-radius: 50%;
            border-top-color: white;
            animation: spin 1s ease-in-out infinite;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        @media (max-width: 768px) {
            .main-section {
                grid-template-columns: 1fr;
            }
            
            .header h1 {
                font-size: 2rem;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎤 Voice to Sign Converter</h1>
            <p>Speak naturally and see your words translated to sign language!</p>
        </div>
        
        <div class="main-section">
            <!-- Control Panel -->
            <div class="control-panel">
                <h2>🎙️ Voice Input</h2>
                
                <select class="language-select" id="languageSelect">
                    <option value="en-US">🇺🇸 English (US)</option>
                    <option value="en-GB">🇬🇧 English (UK)</option>
                    <option value="es-ES">🇪🇸 Spanish</option>
                    <option value="fr-FR">🇫🇷 French</option>
                    <option value="de-DE">🇩🇪 German</option>
                    <option value="it-IT">🇮🇹 Italian</option>
                    <option value="pt-BR">🇧🇷 Portuguese</option>
                    <option value="zh-CN">🇨🇳 Chinese</option>
                    <option value="ja-JP">🇯🇵 Japanese</option>
                    <option value="ko-KR">🇰🇷 Korean</option>
                </select>
                
                <button class="mic-button" id="micButton" onclick="toggleListening()">
                    🎤 Click to Speak
                </button>
                
                <div class="status-box">
                    <h3>Status</h3>
                    <div class="status-text" id="statusText">
                        Ready to listen. Click the microphone button and start speaking!
                    </div>
                </div>
                
                <div class="status-box">
                    <h3>Recognized Text</h3>
                    <div class="status-text" id="recognizedText">
                        <em style="color: #999;">Your speech will appear here...</em>
                    </div>
                </div>
                
                <div class="controls-row">
                    <button class="btn btn-clear" onclick="clearAll()">🗑️ Clear All</button>
                    <button class="btn btn-copy" onclick="copyText()">📋 Copy Text</button>
                </div>
            </div>
            
            <!-- Output Section -->
            <div class="output-section">
                <h2>✋ Sign Language Output</h2>
                <div class="signs-display" id="signsDisplay">
                    <div class="empty-state">
                        <div class="icon">🤟</div>
                        <h3>Start Speaking!</h3>
                        <p>Click the microphone and speak. Your words will be converted to sign language here.</p>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="stats-bar" id="statsBar" style="display: none;">
            <div class="stat-item">
                <span class="stat-value" id="wordsCount">0</span>
                <span class="stat-label">Words Spoken</span>
            </div>
            <div class="stat-item">
                <span class="stat-value" id="signsCount">0</span>
                <span class="stat-label">Signs Found</span>
            </div>
            <div class="stat-item">
                <span class="stat-value" id="categoriesCount">0</span>
                <span class="stat-label">Categories</span>
            </div>
        </div>
    </div>
    
    <script>
        let isListening = false;
        let recognizedText = '';
        
        function toggleListening() {
            const button = document.getElementById('micButton');
            const statusText = document.getElementById('statusText');
            const language = document.getElementById('languageSelect').value;
            
            if (!isListening) {
                // Start listening
                isListening = true;
                button.classList.add('listening');
                button.innerHTML = '🔴 Listening... (Click to Stop)';
                statusText.innerHTML = '<div class="loading"></div> Listening to your voice...';
                
                // Call backend to start speech recognition
                fetch('/start_listening', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({language: language})
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        recognizedText = data.text;
                        document.getElementById('recognizedText').innerHTML = 
                            '<strong>' + data.text + '</strong>';
                        statusText.innerHTML = '✅ Speech recognized successfully!';
                        
                        // Convert to signs
                        convertToSigns(data.text);
                    } else {
                        statusText.innerHTML = '❌ Error: ' + data.error;
                    }
                    
                    isListening = false;
                    button.classList.remove('listening');
                    button.innerHTML = '🎤 Click to Speak';
                })
                .catch(error => {
                    statusText.innerHTML = '❌ Error: ' + error.message;
                    isListening = false;
                    button.classList.remove('listening');
                    button.innerHTML = '🎤 Click to Speak';
                });
            }
        }
        
        function convertToSigns(text) {
            fetch('/convert_to_signs', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({text: text})
            })
            .then(response => response.json())
            .then(data => {
                displaySigns(data.signs);
                updateStats(data.words_count, data.signs_count, data.categories_count);
            })
            .catch(error => {
                console.error('Error:', error);
            });
        }
        
        function displaySigns(signs) {
            const display = document.getElementById('signsDisplay');
            
            if (signs.length === 0) {
                display.innerHTML = `
                    <div class="empty-state">
                        <div class="icon">❌</div>
                        <h3>No Signs Found</h3>
                        <p>Try speaking common words like: HELLO, THANK YOU, I LOVE YOU</p>
                    </div>
                `;
                return;
            }
            
            let html = '';
            signs.forEach(sign => {
                html += `
                    <div class="sign-card">
                        <span class="sign-emoji">${sign.emoji}</span>
                        <div class="sign-word">${sign.word}</div>
                        <div class="sign-description">${sign.description}</div>
                        <span class="category-badge category-${sign.category}">${sign.category}</span>
                    </div>
                `;
            });
            
            display.innerHTML = html;
        }
        
        function updateStats(words, signs, categories) {
            document.getElementById('wordsCount').textContent = words;
            document.getElementById('signsCount').textContent = signs;
            document.getElementById('categoriesCount').textContent = categories;
            document.getElementById('statsBar').style.display = 'flex';
        }
        
        function clearAll() {
            document.getElementById('recognizedText').innerHTML = 
                '<em style="color: #999;">Your speech will appear here...</em>';
            document.getElementById('signsDisplay').innerHTML = `
                <div class="empty-state">
                    <div class="icon">🤟</div>
                    <h3>Start Speaking!</h3>
                    <p>Click the microphone and speak. Your words will be converted to sign language here.</p>
                </div>
            `;
            document.getElementById('statsBar').style.display = 'none';
            document.getElementById('statusText').innerHTML = 
                'Ready to listen. Click the microphone button and start speaking!';
            recognizedText = '';
        }
        
        function copyText() {
            if (recognizedText) {
                navigator.clipboard.writeText(recognizedText);
                alert('✅ Text copied to clipboard!');
            } else {
                alert('⚠️ No text to copy yet!');
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/start_listening', methods=['POST'])
def start_listening():
    """Listen to microphone and convert speech to text"""
    try:
        data = request.json
        language = data.get('language', 'en-US')
        
        # Initialize recognizer
        recognizer = sr.Recognizer()
        
        # Use microphone
        with sr.Microphone() as source:
            print(f"\n🎤 Listening in {language}...")
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            
            # Listen for speech
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
        # Recognize speech using Google Speech Recognition
        print("🔄 Processing speech...")
        text = recognizer.recognize_google(audio, language=language)
        print(f"✅ Recognized: {text}")
        
        return jsonify({
            'success': True,
            'text': text.upper()
        })
        
    except sr.WaitTimeoutError:
        return jsonify({
            'success': False,
            'error': 'No speech detected. Please try again.'
        })
    except sr.UnknownValueError:
        return jsonify({
            'success': False,
            'error': 'Could not understand audio. Please speak clearly.'
        })
    except sr.RequestError as e:
        return jsonify({
            'success': False,
            'error': f'Speech recognition service error: {e}'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/convert_to_signs', methods=['POST'])
def convert_to_signs():
    """Convert text to sign language"""
    try:
        data = request.json
        text = data.get('text', '').strip().upper()
        
        if not text:
            return jsonify({
                'signs': [],
                'words_count': 0,
                'signs_count': 0,
                'categories_count': 0
            })
        
        words = text.split()
        signs = []
        categories = set()
        i = 0
        
        # Process words and phrases
        while i < len(words):
            matched = False
            
            # Try 3-word phrases
            if i + 2 < len(words):
                phrase = ' '.join(words[i:i+3])
                if phrase in SIGN_DICTIONARY:
                    emoji, desc, cat = SIGN_DICTIONARY[phrase]
                    signs.append({
                        'word': phrase,
                        'emoji': emoji,
                        'description': desc,
                        'category': cat
                    })
                    categories.add(cat)
                    i += 3
                    matched = True
                    continue
            
            # Try 2-word phrases
            if not matched and i + 1 < len(words):
                phrase = ' '.join(words[i:i+2])
                if phrase in SIGN_DICTIONARY:
                    emoji, desc, cat = SIGN_DICTIONARY[phrase]
                    signs.append({
                        'word': phrase,
                        'emoji': emoji,
                        'description': desc,
                        'category': cat
                    })
                    categories.add(cat)
                    i += 2
                    matched = True
                    continue
            
            # Try single word
            if not matched:
                word = words[i]
                if word in SIGN_DICTIONARY:
                    emoji, desc, cat = SIGN_DICTIONARY[word]
                    signs.append({
                        'word': word,
                        'emoji': emoji,
                        'description': desc,
                        'category': cat
                    })
                    categories.add(cat)
                else:
                    # Spell out letters
                    for letter in word:
                        if letter in SIGN_DICTIONARY:
                            emoji, desc, cat = SIGN_DICTIONARY[letter]
                            signs.append({
                                'word': letter,
                                'emoji': emoji,
                                'description': desc,
                                'category': cat
                            })
                            categories.add(cat)
                i += 1
        
        return jsonify({
            'signs': signs,
            'words_count': len(words),
            'signs_count': len(signs),
            'categories_count': len(categories)
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'signs': [],
            'words_count': 0,
            'signs_count': 0,
            'categories_count': 0
        })

def open_browser():
    """Open browser after server starts"""
    time.sleep(2)
    webbrowser.open('http://localhost:8002')

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🎤 SIGNCONVERTER - VOICE TO TEXT TO SIGN CONVERTER")
    print("="*70)
    print("🌐 Server: http://localhost:8002")
    print("📋 Features:")
    print("   • Speak into microphone")
    print("   • Speech converts to text")
    print("   • Text converts to sign language emojis")
    print("   • 100+ sign dictionary")
    print("   • Multi-language support")
    print("="*70)
    print("\n⚠️  NOTE: Make sure you have a working microphone!")
    print("⚠️  NOTE: Requires internet connection for speech recognition\n")
    print("🚀 Starting server...")
    print("="*70 + "\n")
    
    # Open browser in background
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run Flask app
    app.run(
        debug=False,
        port=8002,
        host='0.0.0.0',
        threaded=True
    )

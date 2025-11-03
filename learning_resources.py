#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SignConverter - Learning Resources & Tutorials
Complete guide to learn sign language with videos and practice
"""

from flask import Flask, render_template_string
import webbrowser
import threading
import time
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>📚 Learning Resources - SignConverter</title>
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
            max-width: 1600px;
            margin: 0 auto;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 3.5rem;
            margin-bottom: 15px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header p {
            font-size: 1.3rem;
            opacity: 0.95;
        }
        
        .tabs {
            display: flex;
            gap: 15px;
            margin-bottom: 30px;
            flex-wrap: wrap;
            justify-content: center;
        }
        
        .tab-btn {
            padding: 15px 30px;
            font-size: 1.1rem;
            font-weight: bold;
            border: none;
            border-radius: 12px;
            cursor: pointer;
            background: rgba(255, 255, 255, 0.2);
            color: white;
            transition: all 0.3s;
            backdrop-filter: blur(10px);
        }
        
        .tab-btn:hover {
            background: rgba(255, 255, 255, 0.3);
            transform: translateY(-2px);
        }
        
        .tab-btn.active {
            background: white;
            color: #667eea;
        }
        
        .tab-content {
            display: none;
        }
        
        .tab-content.active {
            display: block;
        }
        
        .content-section {
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        }
        
        .section-title {
            font-size: 2rem;
            color: #333;
            margin-bottom: 25px;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .video-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 25px;
            margin-bottom: 40px;
        }
        
        .video-card {
            background: linear-gradient(135deg, #f5f7fa, #c3cfe2);
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
            transition: all 0.3s;
            cursor: pointer;
        }
        
        .video-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
        }
        
        .video-thumbnail {
            width: 100%;
            height: 200px;
            object-fit: cover;
            background: #667eea;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 3rem;
        }
        
        .video-info {
            padding: 20px;
        }
        
        .video-title {
            font-size: 1.2rem;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }
        
        .video-description {
            color: #666;
            font-size: 0.95rem;
            margin-bottom: 15px;
            line-height: 1.5;
        }
        
        .video-meta {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.85rem;
            color: #999;
        }
        
        .watch-btn {
            padding: 10px 20px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s;
        }
        
        .watch-btn:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        .channel-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 25px;
        }
        
        .channel-card {
            background: white;
            border: 3px solid #e0e7ff;
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            transition: all 0.3s;
            cursor: pointer;
        }
        
        .channel-card:hover {
            border-color: #667eea;
            transform: translateY(-5px);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.2);
        }
        
        .channel-icon {
            font-size: 4rem;
            margin-bottom: 15px;
        }
        
        .channel-name {
            font-size: 1.3rem;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }
        
        .channel-description {
            color: #666;
            font-size: 0.9rem;
            margin-bottom: 15px;
            line-height: 1.5;
        }
        
        .subscriber-count {
            display: inline-block;
            padding: 5px 15px;
            background: #fef3c7;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: bold;
            color: #92400e;
            margin-bottom: 15px;
        }
        
        .practice-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 20px;
        }
        
        .practice-card {
            background: linear-gradient(135deg, #fef3c7, #fde68a);
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            transition: all 0.3s;
            cursor: pointer;
        }
        
        .practice-card:hover {
            transform: scale(1.05);
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
        }
        
        .practice-icon {
            font-size: 3.5rem;
            margin-bottom: 15px;
        }
        
        .practice-title {
            font-size: 1.2rem;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }
        
        .practice-description {
            color: #666;
            font-size: 0.9rem;
        }
        
        .dictionary-section {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            gap: 15px;
        }
        
        .sign-item {
            background: white;
            border: 2px solid #e0e7ff;
            border-radius: 12px;
            padding: 20px;
            text-align: center;
            transition: all 0.3s;
            cursor: pointer;
        }
        
        .sign-item:hover {
            border-color: #667eea;
            transform: scale(1.05);
        }
        
        .sign-emoji {
            font-size: 3rem;
            margin-bottom: 10px;
        }
        
        .sign-word {
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }
        
        .sign-category {
            font-size: 0.75rem;
            color: #999;
        }
        
        @media (max-width: 768px) {
            .header h1 {
                font-size: 2rem;
            }
            
            .video-grid, .channel-grid, .practice-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 SignConverter Learning Resources</h1>
            <p>Your complete guide to learning sign language with videos, tutorials, and practice</p>
        </div>
        
        <div class="tabs">
            <button class="tab-btn active" onclick="showTab('tutorials')">🎥 Video Tutorials</button>
            <button class="tab-btn" onclick="showTab('channels')">📺 YouTube Channels</button>
            <button class="tab-btn" onclick="showTab('practice')">✍️ Practice</button>
            <button class="tab-btn" onclick="showTab('dictionary')">📖 Dictionary</button>
        </div>
        
        <!-- Video Tutorials Tab -->
        <div id="tutorials" class="tab-content active">
            <div class="content-section">
                <h2 class="section-title">🎥 Beginner Video Tutorials</h2>
                <div class="video-grid">
                    <div class="video-card" onclick="openVideo('https://www.youtube.com/watch?v=v1desDduz5M')">
                        <div class="video-thumbnail">🤟</div>
                        <div class="video-info">
                            <div class="video-title">Sign Language Alphabet A-Z</div>
                            <div class="video-description">Learn the complete ASL alphabet with clear demonstrations and practice tips.</div>
                            <div class="video-meta">
                                <span>⏱️ 15 min</span>
                                <button class="watch-btn">Watch Now</button>
                            </div>
                        </div>
                    </div>
                    
                    <div class="video-card" onclick="openVideo('https://www.youtube.com/watch?v=IZaSfWG0O8Y')">
                        <div class="video-thumbnail">👋</div>
                        <div class="video-info">
                            <div class="video-title">Basic Greetings in Sign Language</div>
                            <div class="video-description">Master common greetings like Hello, Goodbye, Nice to meet you, and more.</div>
                            <div class="video-meta">
                                <span>⏱️ 10 min</span>
                                <button class="watch-btn">Watch Now</button>
                            </div>
                        </div>
                    </div>
                    
                    <div class="video-card" onclick="openVideo('https://www.youtube.com/watch?v=Jl4a7dPJTyA')">
                        <div class="video-thumbnail">🙏</div>
                        <div class="video-info">
                            <div class="video-title">Everyday Phrases & Conversations</div>
                            <div class="video-description">Learn practical phrases for daily conversations and interactions.</div>
                            <div class="video-meta">
                                <span>⏱️ 20 min</span>
                                <button class="watch-btn">Watch Now</button>
                            </div>
                        </div>
                    </div>
                    
                    <div class="video-card" onclick="openVideo('https://www.youtube.com/watch?v=hXLJ_eSS0cE')">
                        <div class="video-thumbnail">🔢</div>
                        <div class="video-info">
                            <div class="video-title">Numbers 1-100 in Sign Language</div>
                            <div class="video-description">Complete guide to signing numbers with practice exercises.</div>
                            <div class="video-meta">
                                <span>⏱️ 12 min</span>
                                <button class="watch-btn">Watch Now</button>
                            </div>
                        </div>
                    </div>
                    
                    <div class="video-card" onclick="openVideo('https://www.youtube.com/watch?v=LSiKp9Pi0RA')">
                        <div class="video-thumbnail">❤️</div>
                        <div class="video-info">
                            <div class="video-title">Family Signs & Relationships</div>
                            <div class="video-description">Learn signs for family members, friends, and relationships.</div>
                            <div class="video-meta">
                                <span>⏱️ 14 min</span>
                                <button class="watch-btn">Watch Now</button>
                            </div>
                        </div>
                    </div>
                    
                    <div class="video-card" onclick="openVideo('https://www.youtube.com/watch?v=Ck27yV2Hhgg')">
                        <div class="video-thumbnail">❓</div>
                        <div class="video-info">
                            <div class="video-title">Question Words (What, Where, When)</div>
                            <div class="video-description">Master the 5 W's and How to ask questions in sign language.</div>
                            <div class="video-meta">
                                <span>⏱️ 8 min</span>
                                <button class="watch-btn">Watch Now</button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- YouTube Channels Tab -->
        <div id="channels" class="tab-content">
            <div class="content-section">
                <h2 class="section-title">📺 Top YouTube Channels for Learning Sign Language</h2>
                <div class="channel-grid">
                    <div class="channel-card" onclick="openChannel('https://www.youtube.com/@ASLThat')">
                        <div class="channel-icon">🤟</div>
                        <div class="channel-name">ASL That</div>
                        <div class="subscriber-count">📊 500K+ Subscribers</div>
                        <div class="channel-description">
                            Complete ASL courses, tutorials, and daily sign lessons. Perfect for beginners and advanced learners.
                        </div>
                        <button class="watch-btn">Visit Channel</button>
                    </div>
                    
                    <div class="channel-card" onclick="openChannel('https://www.youtube.com/@SignLanguage101')">
                        <div class="channel-icon">✋</div>
                        <div class="channel-name">Sign Language 101</div>
                        <div class="subscriber-count">📊 300K+ Subscribers</div>
                        <div class="channel-description">
                            Step-by-step lessons, conversational practice, and cultural insights into Deaf community.
                        </div>
                        <button class="watch-btn">Visit Channel</button>
                    </div>
                    
                    <div class="channel-card" onclick="openChannel('https://www.youtube.com/@BillVicars')">
                        <div class="channel-icon">👨‍🏫</div>
                        <div class="channel-name">Bill Vicars - ASL University</div>
                        <div class="subscriber-count">📊 400K+ Subscribers</div>
                        <div class="channel-description">
                            Professional ASL instructor with structured lessons, vocabulary, and grammar explanations.
                        </div>
                        <button class="watch-btn">Visit Channel</button>
                    </div>
                    
                    <div class="channel-card" onclick="openChannel('https://www.youtube.com/@SignDuo')">
                        <div class="channel-icon">👫</div>
                        <div class="channel-name">Sign Duo</div>
                        <div class="subscriber-count">📊 250K+ Subscribers</div>
                        <div class="channel-description">
                            Deaf and hearing couple sharing real-life conversations and practical signing tips.
                        </div>
                        <button class="watch-btn">Visit Channel</button>
                    </div>
                    
                    <div class="channel-card" onclick="openChannel('https://www.youtube.com/@RikkiPoynter')">
                        <div class="channel-icon">🎬</div>
                        <div class="channel-name">Rikki Poynter</div>
                        <div class="subscriber-count">📊 180K+ Subscribers</div>
                        <div class="channel-description">
                            Deaf YouTuber sharing vlogs, sign language tips, and accessibility advocacy.
                        </div>
                        <button class="watch-btn">Visit Channel</button>
                    </div>
                    
                    <div class="channel-card" onclick="openChannel('https://www.youtube.com/@LearnHowToSign')">
                        <div class="channel-icon">📖</div>
                        <div class="channel-name">Learn How to Sign</div>
                        <div class="subscriber-count">📊 350K+ Subscribers</div>
                        <div class="channel-description">
                            Quick, easy-to-follow tutorials on everyday words and phrases in ASL.
                        </div>
                        <button class="watch-btn">Visit Channel</button>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Practice Tab -->
        <div id="practice" class="tab-content">
            <div class="content-section">
                <h2 class="section-title">✍️ Practice Exercises</h2>
                <div class="practice-grid">
                    <div class="practice-card" onclick="openPractice('alphabet')">
                        <div class="practice-icon">🔤</div>
                        <div class="practice-title">Alphabet Practice</div>
                        <div class="practice-description">Practice fingerspelling and recognition</div>
                    </div>
                    
                    <div class="practice-card" onclick="openPractice('numbers')">
                        <div class="practice-icon">🔢</div>
                        <div class="practice-title">Numbers Quiz</div>
                        <div class="practice-description">Test your number signing skills</div>
                    </div>
                    
                    <div class="practice-card" onclick="openPractice('greetings')">
                        <div class="practice-icon">👋</div>
                        <div class="practice-title">Greetings Practice</div>
                        <div class="practice-description">Master common greetings</div>
                    </div>
                    
                    <div class="practice-card" onclick="openPractice('emotions')">
                        <div class="practice-icon">😊</div>
                        <div class="practice-title">Emotions & Feelings</div>
                        <div class="practice-description">Express emotions in sign</div>
                    </div>
                    
                    <div class="practice-card" onclick="openPractice('conversation')">
                        <div class="practice-icon">💬</div>
                        <div class="practice-title">Conversation Practice</div>
                        <div class="practice-description">Real-world dialogue scenarios</div>
                    </div>
                    
                    <div class="practice-card" onclick="openPractice('speed')">
                        <div class="practice-icon">⚡</div>
                        <div class="practice-title">Speed Challenge</div>
                        <div class="practice-description">Improve your signing speed</div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Dictionary Tab -->
        <div id="dictionary" class="tab-content">
            <div class="content-section">
                <h2 class="section-title">📖 Quick Reference Dictionary</h2>
                <div class="dictionary-section">
                    <div class="sign-item">
                        <div class="sign-emoji">👋</div>
                        <div class="sign-word">HELLO</div>
                        <div class="sign-category">Greeting</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">🙏</div>
                        <div class="sign-word">THANK YOU</div>
                        <div class="sign-category">Courtesy</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">❤️</div>
                        <div class="sign-word">LOVE</div>
                        <div class="sign-category">Emotion</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">👍</div>
                        <div class="sign-word">YES</div>
                        <div class="sign-category">Response</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">👎</div>
                        <div class="sign-word">NO</div>
                        <div class="sign-category">Response</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">🤗</div>
                        <div class="sign-word">HELP</div>
                        <div class="sign-category">Action</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">😊</div>
                        <div class="sign-word">HAPPY</div>
                        <div class="sign-category">Emotion</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">😢</div>
                        <div class="sign-word">SAD</div>
                        <div class="sign-category">Emotion</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">🍽️</div>
                        <div class="sign-word">EAT</div>
                        <div class="sign-category">Action</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">🥤</div>
                        <div class="sign-word">DRINK</div>
                        <div class="sign-category">Action</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">👨‍👩‍👧‍👦</div>
                        <div class="sign-word">FAMILY</div>
                        <div class="sign-category">Relationship</div>
                    </div>
                    <div class="sign-item">
                        <div class="sign-emoji">💼</div>
                        <div class="sign-word">WORK</div>
                        <div class="sign-category">Action</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        function showTab(tabName) {
            // Hide all tabs
            document.querySelectorAll('.tab-content').forEach(tab => {
                tab.classList.remove('active');
            });
            
            // Remove active from all buttons
            document.querySelectorAll('.tab-btn').forEach(btn => {
                btn.classList.remove('active');
            });
            
            // Show selected tab
            document.getElementById(tabName).classList.add('active');
            
            // Add active to clicked button
            event.target.classList.add('active');
        }
        
        function openVideo(url) {
            window.open(url, '_blank');
        }
        
        function openChannel(url) {
            window.open(url, '_blank');
        }
        
        function openPractice(type) {
            alert('Practice module "' + type + '" coming soon! For now, check out the video tutorials and YouTube channels.');
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

def open_browser():
    time.sleep(2)
    webbrowser.open('http://localhost:8003')

if __name__ == '__main__':
    print("\n" + "="*70)
    print("📚 SIGNCONVERTER - LEARNING RESOURCES")
    print("="*70)
    print("🌐 Server: http://localhost:8003")
    print("📋 Features:")
    print("   • Video Tutorials")
    print("   • YouTube Channels")
    print("   • Practice Exercises")
    print("   • Sign Language Dictionary")
    print("="*70)
    print("\n🚀 Starting server...")
    print("="*70 + "\n")
    
    threading.Thread(target=open_browser, daemon=True).start()
    
    app.run(
        debug=False,
        port=8003,
        host='0.0.0.0',
        threaded=True
    )

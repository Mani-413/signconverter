#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SignConverter - Text to Sign Language Converter"""

from flask import Flask, render_template_string, request, jsonify
import webbrowser, threading, time, sys, io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

app = Flask(__name__)

SIGNS = {
    # Multi-word phrases
    'THANK YOU': ('🙏', 'Fingers to chin, move away', 'courtesy'),
    'I LOVE YOU': ('🤟', 'ILY hand sign', 'emotion'),
    'GOOD MORNING': ('🌅', 'Sign GOOD then MORNING', 'greeting'),
    'GOOD NIGHT': ('🌙', 'Sign GOOD then NIGHT', 'greeting'),
    'HOW ARE YOU': ('❓', 'Question expression', 'question'),
    
    # Greetings
    'HELLO': ('👋', 'Wave hand', 'greeting'),
    'HI': ('👋', 'Quick wave', 'greeting'),
    'BYE': ('👋', 'Wave goodbye', 'greeting'),
    'GOODBYE': ('👋', 'Wave goodbye', 'greeting'),
    
    # Courtesy words
    'PLEASE': ('🙏', 'Flat hand on chest, circle', 'courtesy'),
    'SORRY': ('😔', 'Fist on chest, circle', 'courtesy'),
    'EXCUSE': ('🙏', 'Hand brushes chest', 'courtesy'),
    'WELCOME': ('🤗', 'Open arms', 'courtesy'),
    
    # Responses
    'YES': ('👍', 'Fist nods up and down', 'response'),
    'NO': ('👎', 'Fingers tap thumb twice', 'response'),
    'MAYBE': ('🤷', 'Hands alternate up/down', 'response'),
    'OK': ('👌', 'OK hand sign', 'response'),
    
    # Emotions
    'HAPPY': ('😊', 'Hands brush up chest twice', 'emotion'),
    'SAD': ('😢', 'Hands trace tears down face', 'emotion'),
    'LOVE': ('❤️', 'Arms cross on chest', 'emotion'),
    'LIKE': ('👍', 'Thumb and middle finger touch, pull away', 'emotion'),
    'ANGRY': ('😠', 'Claw hand at face', 'emotion'),
    'EXCITED': ('🎉', 'Alternating circles forward', 'emotion'),
    
    # Actions
    'EAT': ('🍽️', 'Fingers to mouth', 'action'),
    'DRINK': ('🥤', 'C-hand to mouth', 'action'),
    'SLEEP': ('😴', 'Hand on cheek, tilt head', 'action'),
    'WORK': ('💼', 'Fist taps wrist twice', 'action'),
    'HELP': ('🆘', 'Closed hand on flat palm, lift up', 'action'),
    'STOP': ('✋', 'Flat hand chops down on palm', 'action'),
    'GO': ('🚶', 'Index fingers point and move', 'action'),
    'COME': ('👈', 'Index fingers beckon', 'action'),
    
    # Pronouns
    'I': ('👤', 'Point to self', 'pronoun'),
    'YOU': ('👉', 'Point forward', 'pronoun'),
    'WE': ('👥', 'Point self then arc around', 'pronoun'),
    'THEY': ('👥', 'Point to side, arc', 'pronoun'),
    
    # Question words
    'WHAT': ('❓', 'Shake index finger', 'question'),
    'WHERE': ('📍', 'Point and shake', 'question'),
    'WHO': ('👤', 'Circle mouth with index', 'question'),
    'WHEN': ('⏰', 'Circle then point', 'question'),
    'WHY': ('🤔', 'Touch forehead, move forward', 'question'),
    'HOW': ('🤲', 'Curved hands rotate', 'question'),
    
    # Family
    'MOTHER': ('👩', 'Thumb to chin', 'family'),
    'FATHER': ('👨', 'Thumb to forehead', 'family'),
    'FAMILY': ('👨‍👩‍👧‍👦', 'F-hands circle', 'family'),
    
    # Alphabet
    'A': ('🅰️', 'Fist, thumb to side', 'alphabet'),
    'B': ('🅱️', 'Flat hand, thumb across', 'alphabet'),
    'C': ('©️', 'C shape', 'alphabet'),
    'D': ('🇩', 'Index up, thumb touches fingers', 'alphabet'),
    'E': ('📧', 'Fingers bend down', 'alphabet'),
    'F': ('🎏', 'OK sign sideways', 'alphabet'),
    'G': ('🇬', 'Point sideways', 'alphabet'),
    'H': ('🏨', 'Two fingers sideways', 'alphabet'),
    'I': ('ℹ️', 'Pinky up', 'alphabet'),
    'J': ('🇯', 'Draw J with pinky', 'alphabet'),
    'K': ('🇰', 'Index, middle up, thumb between', 'alphabet'),
    'L': ('👢', 'L shape with thumb and index', 'alphabet'),
    'M': ('Ⓜ️', 'Three fingers over thumb', 'alphabet'),
    'N': ('🎵', 'Two fingers over thumb', 'alphabet'),
    'O': ('⭕', 'O shape with fingers', 'alphabet'),
    'P': ('🅿️', 'K hand pointing down', 'alphabet'),
    'Q': ('🇶', 'Point down', 'alphabet'),
    'R': ('®️', 'Cross index over middle', 'alphabet'),
    'S': ('💲', 'Fist, thumb over fingers', 'alphabet'),
    'T': ('🍵', 'Thumb between index and middle', 'alphabet'),
    'U': ('🇺', 'Two fingers together up', 'alphabet'),
    'V': ('✌️', 'Peace sign', 'alphabet'),
    'W': ('🇼', 'Three fingers up', 'alphabet'),
    'X': ('❌', 'Hook index finger', 'alphabet'),
    'Y': ('🇾', 'Pinky and thumb out', 'alphabet'),
    'Z': ('💤', 'Draw Z with index', 'alphabet'),
    
    # Numbers
    '0': ('0️⃣', 'O shape', 'number'),
    '1': ('1️⃣', 'Index up', 'number'),
    '2': ('2️⃣', 'Index and middle up', 'number'),
    '3': ('3️⃣', 'Thumb, index, middle up', 'number'),
    '4': ('4️⃣', 'Four fingers up', 'number'),
    '5': ('5️⃣', 'Five fingers spread', 'number'),
    '6': ('6️⃣', 'Three down, thumb touches pinky', 'number'),
    '7': ('7️⃣', 'Ring finger down', 'number'),
    '8': ('8️⃣', 'Middle finger down', 'number'),
    '9': ('9️⃣', 'Index touches thumb, pulse', 'number'),
    '10': ('🔟', 'Thumb up, shake', 'number'),
}

HTML = """<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>🤟 SignConverter - Text to Sign Language</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box;}
body{font-family:'Poppins',sans-serif;background:linear-gradient(135deg,#667eea 0%,#764ba2 50%,#f093fb 100%);min-height:100vh;padding:20px;overflow-x:hidden;}
.particles{position:fixed;top:0;left:0;width:100%;height:100%;z-index:1;pointer-events:none;}
.container{max-width:1400px;margin:0 auto;position:relative;z-index:2;}
.header{background:rgba(255,255,255,0.98);backdrop-filter:blur(10px);border-radius:25px;padding:50px 40px;margin-bottom:30px;box-shadow:0 25px 70px rgba(0,0,0,0.2);text-align:center;border:1px solid rgba(255,255,255,0.3);}
.logo{font-size:5rem;margin-bottom:15px;animation:float 3s ease-in-out infinite;}
@keyframes float{0%,100%{transform:translateY(0px);}50%{transform:translateY(-20px);}}
h1{color:#764ba2;font-size:3.5rem;font-weight:700;margin-bottom:10px;background:linear-gradient(135deg,#667eea,#764ba2,#f093fb);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;}
.subtitle{color:#667eea;font-size:1.3rem;font-weight:400;margin-bottom:15px;}
.stats-bar{display:flex;justify-content:center;gap:30px;margin-top:25px;flex-wrap:wrap;}
.stat-item{background:linear-gradient(135deg,#667eea,#764ba2);padding:15px 30px;border-radius:15px;color:white;font-weight:600;}
.main-content{background:rgba(255,255,255,0.98);backdrop-filter:blur(10px);border-radius:25px;padding:40px;box-shadow:0 25px 70px rgba(0,0,0,0.2);border:1px solid rgba(255,255,255,0.3);}
.input-section{margin-bottom:30px;}
.file-upload{margin-bottom:20px;padding:25px;background:linear-gradient(135deg,#f5f7fa,#c3cfe2);border-radius:15px;border:3px dashed #667eea;text-align:center;transition:all 0.3s;}
.file-upload:hover{transform:translateY(-5px);box-shadow:0 10px 30px rgba(102,126,234,0.3);}
.file-upload input{display:none;}
.file-label{display:inline-block;padding:15px 40px;background:linear-gradient(135deg,#667eea,#764ba2);color:#fff;border-radius:12px;cursor:pointer;font-weight:600;font-size:1.1rem;transition:all 0.3s;box-shadow:0 8px 20px rgba(102,126,234,0.4);}
.file-label:hover{transform:translateY(-3px);box-shadow:0 12px 30px rgba(118,75,162,0.5);}
.file-info{margin-top:12px;color:#555;font-size:1rem;font-weight:500;}
textarea{width:100%;min-height:180px;padding:25px;font-size:1.2rem;border:3px solid #667eea;border-radius:15px;resize:vertical;font-family:'Poppins',sans-serif;transition:all 0.3s;background:rgba(255,255,255,0.9);}
textarea:focus{outline:none;border-color:#764ba2;box-shadow:0 0 0 5px rgba(118,75,162,0.1),0 10px 30px rgba(102,126,234,0.2);transform:translateY(-2px);}
.button-group{display:flex;gap:15px;flex-wrap:wrap;justify-content:center;margin-top:25px;}
.btn{padding:18px 45px;font-size:1.2rem;font-weight:700;border:none;border-radius:15px;cursor:pointer;transition:all 0.3s;box-shadow:0 8px 25px rgba(0,0,0,0.15);font-family:'Poppins',sans-serif;position:relative;overflow:hidden;}
.btn:before{content:'';position:absolute;top:50%;left:50%;width:0;height:0;border-radius:50%;background:rgba(255,255,255,0.3);transform:translate(-50%,-50%);transition:width 0.6s,height 0.6s;}
.btn:hover:before{width:300px;height:300px;}
.btn:hover{transform:translateY(-5px);box-shadow:0 15px 40px rgba(0,0,0,0.25);}
.btn-primary{background:linear-gradient(135deg,#667eea,#764ba2);color:#fff;}
.btn-secondary{background:linear-gradient(135deg,#f093fb,#f5576c);color:#fff;}
.btn-success{background:linear-gradient(135deg,#4facfe,#00f2fe);color:#fff;}
.output-section{margin-top:40px;padding:35px;background:linear-gradient(135deg,#f5f7fa 0%,#c3cfe2 100%);border-radius:20px;min-height:350px;box-shadow:inset 0 5px 20px rgba(0,0,0,0.05);}
.output-title{text-align:center;color:#764ba2;font-size:2.2rem;font-weight:700;margin-bottom:30px;text-shadow:2px 2px 4px rgba(0,0,0,0.1);}
.emoji-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:25px;margin-top:25px;}
.emoji-card{background:linear-gradient(135deg,#ffffff,#f8f9fa);padding:30px;border-radius:20px;text-align:center;box-shadow:0 10px 30px rgba(0,0,0,0.1);transition:all 0.4s;border-left:5px solid #667eea;position:relative;overflow:hidden;}
.emoji-card:before{content:'';position:absolute;top:-50%;left:-50%;width:200%;height:200%;background:linear-gradient(45deg,transparent,rgba(255,255,255,0.3),transparent);transform:rotate(45deg);transition:all 0.6s;}
.emoji-card:hover:before{left:100%;}
.emoji-card:hover{transform:translateY(-10px) scale(1.05);box-shadow:0 20px 50px rgba(118,75,162,0.3);}
.emoji-card.greeting{border-left-color:#3498db;}
.emoji-card.courtesy{border-left-color:#9b59b6;}
.emoji-card.response{border-left-color:#2ecc71;}
.emoji-card.emotion{border-left-color:#f39c12;}
.emoji-card.action{border-left-color:#e74c3c;}
.emoji-card.alphabet{border-left-color:#16a085;}
.emoji-card.number{border-left-color:#e67e22;}
.emoji-icon{font-size:5.5rem;margin-bottom:20px;display:block;animation:bounceIn 0.6s;text-shadow:3px 3px 6px rgba(0,0,0,0.1);}
@keyframes bounceIn{0%{opacity:0;transform:scale(0.3);}50%{opacity:1;transform:scale(1.1);}100%{transform:scale(1);}}
.emoji-word{font-size:1.4rem;font-weight:700;color:#2c3e50;margin-bottom:10px;text-transform:uppercase;letter-spacing:1px;}
.emoji-desc{font-size:1rem;color:#7f8c8d;font-style:italic;line-height:1.6;}
.stats-display{text-align:center;margin-top:35px;padding:25px;background:linear-gradient(135deg,#ffffff,#f8f9fa);border-radius:15px;font-size:1.2rem;color:#2c3e50;box-shadow:0 8px 25px rgba(0,0,0,0.1);font-weight:600;}
.empty-state{text-align:center;padding:100px 20px;color:#95a5a6;font-size:1.5rem;}
.empty-icon{font-size:6rem;margin-bottom:25px;animation:pulse 2s infinite;}
@keyframes pulse{0%,100%{transform:scale(1);}50%{transform:scale(1.1);}}
.loading{text-align:center;padding:80px;color:#764ba2;font-size:1.6rem;}
.spinner{border:6px solid #f3f3f3;border-top:6px solid #764ba2;border-radius:50%;width:80px;height:80px;animation:spin 1s linear infinite;margin:30px auto;}
@keyframes spin{0%{transform:rotate(0deg);}100%{transform:rotate(360deg);}}
@media(max-width:768px){.container{padding:10px;}.header{padding:30px 20px;}.logo{font-size:3rem;}h1{font-size:2rem;}.emoji-grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:15px;}.btn{padding:15px 30px;font-size:1rem;}}

</style></head><body>
<div class="particles" id="particles"></div>
<div class="container">
<div class="header">
<div class="logo">🤟</div>
<h1>SignConverter</h1>
<div class="subtitle">Transform Text into Beautiful Sign Language Emojis</div>
<div class="stats-bar">
<div class="stat-item">📚 100+ Signs</div>
<div class="stat-item">🔤 Full Alphabet</div>
<div class="stat-item">🔢 Numbers 0-10</div>
<div class="stat-item">⚡ Instant Convert</div>
</div>
</div>

<div class="main-content">
<div class="input-section">
<div class="file-upload">
<label class="file-label" for="fileInput">📁 Upload Text File (.txt)</label>
<input type="file" id="fileInput" accept=".txt" onchange="loadFile(event)">
<div class="file-info" id="fileInfo">✨ No file selected - or type below</div>
</div>

<textarea id="textInput" placeholder="Type your message here... Try: HELLO THANK YOU I LOVE YOU 🎉"></textarea>

<div class="button-group">
<button class="btn btn-primary" onclick="convert()">🔄 Convert to Signs</button>
<button class="btn btn-secondary" onclick="downloadResult()">💾 Download Result</button>
<button class="btn btn-success" onclick="clearAll()">🗑️ Clear All</button>
</div>
</div>

<div class="output-section" id="output">
<div class="empty-state">
<div class="empty-icon">✨</div>
<p>Enter text above and click "Convert to Signs"</p>
<p style="font-size:1rem;margin-top:15px;color:#bbb;">Try: HELLO, THANK YOU, I LOVE YOU</p>
</div>
</div>
</div>
</div>

<script>
let lastResult = null;

// Animated particles background
function createParticles(){
const particles = document.getElementById('particles');
for(let i=0;i<30;i++){
const particle = document.createElement('div');
particle.style.cssText = `position:absolute;width:${Math.random()*6+2}px;height:${Math.random()*6+2}px;background:rgba(255,255,255,${Math.random()*0.5+0.2});border-radius:50%;top:${Math.random()*100}%;left:${Math.random()*100}%;animation:float ${Math.random()*10+10}s infinite ease-in-out;`;
particles.appendChild(particle);
}
}
createParticles();

function loadFile(event){
const file = event.target.files[0];
if(!file){return;}
const reader = new FileReader();
reader.onload = function(e){
document.getElementById('textInput').value = e.target.result;
document.getElementById('fileInfo').innerHTML = '✅ Loaded: <strong>' + file.name + '</strong> (' + file.size + ' bytes)';
};
reader.readAsText(file);
}

function convert(){
const text=document.getElementById('textInput').value.trim();
if(!text){alert('⚠️ Please enter some text first!');return;}
document.getElementById('output').innerHTML='<div class="loading"><div class="spinner"></div><p>Converting your text to signs...</p></div>';
fetch('/convert',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:text})})
.then(r=>r.json())
.then(data=>{
lastResult = data;
if(!data.signs || data.signs.length === 0){
document.getElementById('output').innerHTML='<div class="empty-state"><div class="empty-icon">❌</div><p>No signs found</p><p style="font-size:1rem;margin-top:15px;">Try: HELLO, THANK YOU, I LOVE YOU</p></div>';
return;
}
let html='<h2 class="output-title">📝 Your Converted Signs</h2><div class="emoji-grid">';
data.signs.forEach(s=>{
html+=`<div class="emoji-card ${s.category}">
<span class="emoji-icon">${s.emoji}</span>
<div class="emoji-word">${s.word}</div>
<div class="emoji-desc">${s.description}</div>
</div>`;
});
html+='</div>';
html+=`<div class="stats-display">
📊 <strong>Statistics:</strong> Total Words: ${data.total} | ✅ Found Signs: ${data.found} | 🔤 Fingerspelled: ${data.spelled}
</div>`;
document.getElementById('output').innerHTML=html;
}).catch(e=>{
document.getElementById('output').innerHTML='<div class="empty-state"><div class="empty-icon">❌</div><h3 style="color:#e74c3c;">Error</h3><p>'+e.message+'</p></div>';
});
}

function downloadResult(){
if(!lastResult){alert('⚠️ Please convert some text first!');return;}
let content = '═══════════════════════════════════════════════\\n';
content += '       SignConverter Conversion Result\\n';
content += '═══════════════════════════════════════════════\\n\\n';
lastResult.signs.forEach(s=>{
content += `${s.word.padEnd(20)} : ${s.emoji}  (${s.description})\\n`;
});
content += '\\n═══════════════════════════════════════════════\\n';
content += `📊 Total Words: ${lastResult.total}\\n`;
content += `✅ Found Signs: ${lastResult.found}\\n`;
content += `🔤 Fingerspelled: ${lastResult.spelled}\\n`;
content += '═══════════════════════════════════════════════\\n';
const blob = new Blob([content], {type: 'text/plain;charset=utf-8'});
const url = URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'signconverter_result_'+new Date().getTime()+'.txt';
a.click();
URL.revokeObjectURL(url);
alert('✅ Result downloaded successfully!');
}

function clearAll(){
document.getElementById('textInput').value='';
document.getElementById('fileInput').value='';
document.getElementById('fileInfo').innerHTML='✨ No file selected - or type below';
document.getElementById('output').innerHTML='<div class="empty-state"><div class="empty-icon">✨</div><p>Enter text above and click "Convert to Signs"</p><p style="font-size:1rem;margin-top:15px;color:#bbb;">Try: HELLO, THANK YOU, I LOVE YOU</p></div>';
lastResult = null;
}

document.getElementById('textInput').addEventListener('keydown', function(e){
if(e.ctrlKey && e.key === 'Enter'){convert();}
});
</script></body></html>"""

@app.route('/')
def index():
    try:
        return render_template_string(HTML)
    except Exception as e:
        return f"<h1>Error loading page</h1><p>{e}</p>", 500

@app.route('/favicon.ico')
def favicon():
    return '', 204

@app.route('/health')
def health():
    return jsonify({'status': 'running', 'signs_loaded': len(SIGNS)})

@app.route('/convert', methods=['POST'])
def convert():
    try:
        text = request.json.get('text', '').strip().upper()
        print(f"\n[CONVERT] Input: {text}")
        
        words = text.split()
        signs = []
        found = 0
        spelled = 0
        i = 0
        
        while i < len(words):
            matched = False
            
            # Try 3-word phrase
            if i + 2 < len(words):
                phrase = ' '.join(words[i:i+3])
                if phrase in SIGNS:
                    emoji, desc, cat = SIGNS[phrase]
                    signs.append({'word': phrase, 'emoji': emoji, 'description': desc, 'category': cat})
                    found += 1
                    i += 3
                    matched = True
                    continue
            
            # Try 2-word phrase
            if not matched and i + 1 < len(words):
                phrase = ' '.join(words[i:i+2])
                if phrase in SIGNS:
                    emoji, desc, cat = SIGNS[phrase]
                    signs.append({'word': phrase, 'emoji': emoji, 'description': desc, 'category': cat})
                    found += 1
                    i += 2
                    matched = True
                    continue
            
            # Try single word
            if not matched:
                word = words[i]
                if word in SIGNS:
                    emoji, desc, cat = SIGNS[word]
                    signs.append({'word': word, 'emoji': emoji, 'description': desc, 'category': cat})
                    found += 1
                else:
                    # Fingerspell
                    for letter in word:
                        if letter in SIGNS:
                            emoji, desc, cat = SIGNS[letter]
                            signs.append({'word': letter, 'emoji': emoji, 'description': desc, 'category': cat})
                        elif letter.isalpha():
                            signs.append({
                                'word': letter,
                                'emoji': '🔤',
                                'description': 'Letter ' + letter,
                                'category': 'alphabet'
                            })
                    spelled += 1
                i += 1
        
        result = {
            'signs': signs,
            'total': len(words),
            'found': found,
            'spelled': spelled
        }
        
        print(f"[CONVERT] Output: {len(signs)} signs | Found: {found} | Spelled: {spelled}")
        return jsonify(result)
        
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        return jsonify({'error': str(e)}), 500

def open_browser():
    try:
        time.sleep(2)
        webbrowser.open('http://localhost:5500')
    except Exception as e:
        print(f"Could not open browser: {e}")
        print("Please manually open: http://localhost:5500")

if __name__ == '__main__':
    try:
        print("\n"+"="*60)
        print("SIGNCONVERTER TEXT TO SIGN CONVERTER")
        print("="*60)
        print("Server: http://localhost:5500")
        print("Network: http://0.0.0.0:5500")
        print("\nServer is starting...")
        print("Press Ctrl+C to stop")
        print("="*60+"\n")
        
        threading.Thread(target=open_browser, daemon=True).start()
        app.run(debug=False, port=5500, host='0.0.0.0', threaded=True)
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
    except Exception as e:
        print(f"\n\nERROR: {e}")
        print("Server failed to start!")
        input("Press Enter to exit...")

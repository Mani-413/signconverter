#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SignConverter - Login Dashboard System
Simple launcher for Text-to-Sign and Sign-to-Text Applications
"""

from flask import Flask, render_template_string, request, session, redirect, url_for, jsonify
import webbrowser
import threading
import time
import sys
import io
from datetime import timedelta
from functools import wraps, lru_cache
import secrets
import subprocess
import os
import socket
import concurrent.futures

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # Secure secret key
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)

# Performance optimizations
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 31536000  # Cache static files for 1 year
app.config['TEMPLATES_AUTO_RELOAD'] = False  # Disable template auto-reload for speed
app.config['JSON_SORT_KEYS'] = False  # Don't sort JSON keys (faster)

# Server management - track running servers
running_servers = {}

# PERFORMANCE MODE: Enable instant file opening
PERFORMANCE_MODE = True  # Set to True for maximum speed

# Application server configurations
APP_SERVERS = {
    'text_to_sign': {
        'port': 5500,
        'file': 'TEXT_TO_SIGN_WEB.py',
        'name': 'Text to Sign Web',
        'url': 'http://localhost:5500',
        'auto_start': True,  # Auto-start this server
        'startup_time': 1.2  # Seconds to wait for startup
    },
    'sign_to_text': {
        'port': 7600,
        'file': 'SIGN_TO_TEXT_NEW.py',
        'name': 'Sign to Text Enhanced',
        'url': 'http://localhost:7600',
        'auto_start': True,  # Start on-demand only (MediaPipe heavy)
        'startup_time': 6.0,  # MediaPipe + Camera initialization
        'lazy_start': True  # May take longer to initialize camera/MediaPipe
    },
    'voice_assistant': {
        'port': 8002,
        'file': 'voice_assistant_system.py',
        'name': 'Voice Assistant',
        'url': 'http://localhost:8002',
        'auto_start': True,  # Auto-start this server
        'startup_time': 1.5  # Seconds to wait for startup
    },
    'learning_resources': {
        'port': 8003,
        'file': 'learning_resources.py',
        'name': 'Learning Resources',
        'url': 'http://localhost:8003',
        'auto_start': True,  # Auto-start this server
        'startup_time': 1.2  # Seconds to wait for startup
    }
}

# Cache for port checking to improve speed
@lru_cache(maxsize=128)
def is_port_in_use_cached(port, timestamp):
    """Cached version of port checking (timestamp ensures cache refresh)"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)  # Fast timeout for speed
        return s.connect_ex(('localhost', port)) == 0

def is_port_in_use(port):
    """Check if a port is already in use (with caching)"""
    # Use current second for cache refresh every second
    timestamp = int(time.time())
    return is_port_in_use_cached(port, timestamp)

def start_server(app_key):
    """Start a server for the specified application with enhanced reliability"""
    try:
        app_config = APP_SERVERS[app_key]
        
        # Check if server is already running
        if is_port_in_use(app_config['port']):
            print(f"✅ {app_config['name']} is already running on port {app_config['port']}")
            return True
        
        # Get the script directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        script_path = os.path.join(script_dir, app_config['file'])
        
        # Check if file exists
        if not os.path.exists(script_path):
            print(f"❌ File not found: {script_path}")
            return False
        
        # Start the server as a subprocess
        print(f"🚀 Starting {app_config['name']} on port {app_config['port']}...")
        
        if sys.platform == 'win32':
            # Windows: start COMPLETELY HIDDEN in background with HIGH PRIORITY
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            
            # For Sign to Text, capture errors temporarily for debugging
            if app_key == 'sign_to_text':
                error_log = open(f'{app_key}_error.log', 'w')
                process = subprocess.Popen(
                    [sys.executable, '-u', script_path],
                    cwd=script_dir,
                    startupinfo=startupinfo,
                    stdout=error_log,
                    stderr=error_log,
                    stdin=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW | subprocess.HIGH_PRIORITY_CLASS
                )
            else:
                process = subprocess.Popen(
                    [sys.executable, '-u', script_path],  # Use sys.executable for correct Python, -u for unbuffered
                    cwd=script_dir,
                    startupinfo=startupinfo,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW | subprocess.HIGH_PRIORITY_CLASS
                )
        else:
            # Linux/Mac: start in background
            process = subprocess.Popen(
                [sys.executable, '-u', script_path],
                cwd=script_dir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
        
        # Store process reference
        running_servers[app_key] = {
            'process': process,
            'port': app_config['port'],
            'name': app_config['name']
        }
        
        # Wait for server startup with custom time (some apps need longer)
        startup_wait = app_config.get('startup_time', 1.2)
        time.sleep(startup_wait)
        
        # Check if this is a lazy start app (starts but may need more time)
        is_lazy = app_config.get('lazy_start', False)
        
        # Aggressive port verification (up to 12 attempts = 3.6 seconds max)
        max_attempts = 12 if not is_lazy else 3  # Fewer attempts for lazy start
        for attempt in range(max_attempts):
            if is_port_in_use(app_config['port']):
                print(f"✅ {app_config['name']} started successfully on port {app_config['port']}!")
                return True
            time.sleep(0.3)
        
        # For lazy start apps, if process is alive, consider it success
        if is_lazy and process.poll() is None:
            print(f"⏳ {app_config['name']} is initializing (may take up to 15 seconds)...")
            return True
        
        # Final check: if process is still alive, it's probably starting
        if process.poll() is None:
            print(f"⚠️  {app_config['name']} is starting (process alive, port {app_config['port']})...")
            return True
        else:
            print(f"❌ {app_config['name']} process exited unexpectedly!")
            return False
            
    except Exception as e:
        print(f"❌ Error starting {app_config['name']}: {e}")
        import traceback
        traceback.print_exc()
        return False

def performance_mode_check():
    """
    PERFORMANCE MODE: Verify all files exist and are ready for instant opening
    This ensures that when user clicks, files open immediately
    """
    print("\n🚀 PERFORMANCE MODE: Checking all application files...")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    all_ready = True
    for app_key, app_config in APP_SERVERS.items():
        file_path = os.path.join(script_dir, app_config['file'])
        
        if os.path.exists(file_path):
            print(f"  ✅ {app_config['name']}: File ready at {app_config['file']}")
        else:
            print(f"  ❌ {app_config['name']}: File NOT FOUND - {app_config['file']}")
            all_ready = False
    
    if all_ready:
        print("🎉 All application files are ready for instant opening!\n")
    else:
        print("⚠️  Some files are missing. Please check file paths.\n")
    
    return all_ready

def performance_mode_prestart():
    """
    PERFORMANCE MODE: Pre-start all servers for instant access
    Starts all servers in background so they're ready when user clicks
    """
    if not PERFORMANCE_MODE:
        return
    
    print("🔥 PERFORMANCE MODE ACTIVE: Pre-starting all servers...")
    
    for app_key, app_config in APP_SERVERS.items():
        if app_config.get('auto_start', False):
            # Check if already running
            if not is_port_in_use(app_config['port']):
                print(f"  🚀 Pre-starting {app_config['name']}...")
                # Start in background thread for non-blocking
                thread = threading.Thread(
                    target=start_server,
                    args=(app_key,),
                    daemon=True
                )
                thread.start()
            else:
                print(f"  ✅ {app_config['name']} already running on port {app_config['port']}")
    
    print("⚡ PERFORMANCE MODE: All servers starting in background!\n")

def health_check_servers():
    """
    Continuous health monitoring: Check all servers and auto-restart if down
    Runs in background to ensure servers are always available
    """
    while True:
        try:
            time.sleep(30)  # Check every 30 seconds
            
            for app_key, app_config in APP_SERVERS.items():
                if app_config.get('auto_start', False):
                    # Check if server should be running but isn't
                    if not is_port_in_use(app_config['port']):
                        print(f"⚠️  Health Check: {app_config['name']} is down! Auto-restarting...")
                        # Restart in separate thread
                        thread = threading.Thread(
                            target=start_server,
                            args=(app_key,),
                            daemon=True
                        )
                        thread.start()
        except Exception as e:
            print(f"⚠️  Health check error: {e}")
            time.sleep(5)  # Brief pause on error

# Demo users database (in production, use proper database)
USERS = {
    'admin': 'admin123',
    'demo': 'demo123',
    'user': 'user123',
    'mn': 'mn12'
}

# Language translations
TRANSLATIONS = {
    'en': {
        'title': 'Sign Language',
        'subtitle': 'Communication Platform for Everyone',
        'choose_language': 'Choose Language',
        'username': 'Username',
        'password': 'Password',
        'login': 'Login',
        'demo_creds': 'Demo Credentials',
        'error_invalid': 'Invalid username or password!',
        'welcome': 'Welcome',
        'logout': 'Logout',
        'dashboard_title': 'Dashboard - Applications',
        'app_text_to_sign': 'Text to Sign Web',
        'app_text_to_sign_desc': 'Convert text messages into sign language emojis and animations.',
        'app_sign_to_text': 'Sign to Text Enhanced',
        'app_sign_to_text_desc': 'Real-time camera-based sign language detection and translation.',
        'app_voice_assistant': 'Voice Assistant',
        'app_voice_assistant_desc': 'Convert speech to text and then to sign language symbols.',
        'app_learning': 'Learning Resources',
        'app_learning_desc': 'Complete guide to learn sign language with video tutorials.',
        'port': 'Port',
        'launch': 'Launch',
        'settings': 'Settings',
        'schedule': 'Day Scheduler',
        'files': 'File Manager',
        'schedule_title': 'Schedule Your Day',
        'add_task': 'Add Task',
        'task_placeholder': 'Enter task description...',
        'time_placeholder': 'Time',
        'save_task': 'Save',
        'files_title': 'Upload & Manage Files',
        'upload_video': 'Upload Video',
        'upload_text': 'Upload Text',
        'my_files': 'My Files'
    },
    'es': {
        'title': 'Lenguaje de Señas',
        'subtitle': 'Plataforma de Comunicación para Todos',
        'choose_language': 'Elegir Idioma',
        'username': 'Usuario',
        'password': 'Contraseña',
        'login': 'Iniciar Sesión',
        'demo_creds': 'Credenciales de Demostración',
        'error_invalid': '¡Usuario o contraseña inválidos!',
        'welcome': 'Bienvenido',
        'logout': 'Cerrar Sesión',
        'dashboard_title': 'Panel - Aplicaciones',
        'app_text_to_sign': 'Texto a Señas Web',
        'app_text_to_sign_desc': 'Convierta mensajes de texto en emojis y animaciones de lenguaje de señas.',
        'app_sign_to_text': 'Señas a Texto Mejorado',
        'app_sign_to_text_desc': 'Detección y traducción de lenguaje de señas en tiempo real con cámara.',
        'app_voice_assistant': 'Asistente de Voz',
        'app_voice_assistant_desc': 'Convierte el habla en texto y luego en símbolos de lenguaje de señas.',
        'app_learning': 'Recursos de Aprendizaje',
        'app_learning_desc': 'Guía completa para aprender lenguaje de señas con tutoriales en video.',
        'port': 'Puerto',
        'launch': 'Iniciar',
        'settings': 'Configuración',
        'schedule': 'Programador de Día',
        'files': 'Administrador de Archivos',
        'schedule_title': 'Programa tu Día',
        'add_task': 'Agregar Tarea',
        'task_placeholder': 'Ingrese descripción de tarea...',
        'time_placeholder': 'Hora',
        'save_task': 'Guardar',
        'files_title': 'Subir y Gestionar Archivos',
        'upload_video': 'Subir Video',
        'upload_text': 'Subir Texto',
        'my_files': 'Mis Archivos'
    },
    'fr': {
        'title': 'Langue des Signes',
        'subtitle': 'Plateforme de Communication pour Tous',
        'choose_language': 'Choisir la Langue',
        'username': 'Nom d\'utilisateur',
        'password': 'Mot de passe',
        'login': 'Se Connecter',
        'demo_creds': 'Identifiants de Démonstration',
        'error_invalid': 'Nom d\'utilisateur ou mot de passe invalide!',
        'welcome': 'Bienvenue',
        'logout': 'Déconnexion',
        'dashboard_title': 'Tableau de Bord - Applications'
    },
    'hi': {
        'title': 'सांकेतिक भाषा',
        'subtitle': 'सभी के लिए संचार मंच',
        'choose_language': 'भाषा चुनें',
        'username': 'उपयोगकर्ता नाम',
        'password': 'पासवर्ड',
        'login': 'लॉगिन करें',
        'demo_creds': 'डेमो क्रेडेंशियल्स',
        'error_invalid': 'अमान्य उपयोगकर्ता नाम या पासवर्ड!',
        'welcome': 'स्वागत है',
        'logout': 'लॉगआउट',
        'dashboard_title': 'डैशबोर्ड - अनुप्रयोग'
    },
    'ta': {
        'title': 'சைகை மொழி',
        'subtitle': 'அனைவருக்குமான தொடர்பு தளம்',
        'choose_language': 'மொழியைத் தேர்ந்தெடுக்கவும்',
        'username': 'பயனர் பெயர்',
        'password': 'கடவுச்சொல்',
        'login': 'உள்நுழைய',
        'demo_creds': 'டெமோ சான்றுகள்',
        'error_invalid': 'தவறான பயனர் பெயர் அல்லது கடவுச்சொல்!',
        'welcome': 'வரவேற்பு',
        'logout': 'வெளியேறு',
        'dashboard_title': 'டாஷ்போர்டு - பயன்பாடுகள்',
        'app_text_to_sign': 'உரையிலிருந்து சைகைக்கு வலை',
        'app_text_to_sign_desc': 'உரை செய்திகளை சைகை மொழி குறியீடுகளாக மாற்றவும்.',
        'app_sign_to_text': 'சைகையிலிருந்து உரைக்கு மேம்படுத்தப்பட்டது',
        'app_sign_to_text_desc': 'உண்மையான நேர கேமரா அடிப்படையிலான சைகை மொழி கண்டறிதல்.',
        'app_voice_assistant': 'குரல் உதவியாளர்',
        'app_voice_assistant_desc': 'பேச்சை உரையாகவும் பின்னர் சைகை குறியீடுகளாகவும் மாற்றவும்.',
        'app_learning': 'கற்றல் வளங்கள்',
        'app_learning_desc': 'வீடியோ பயிற்சிகளுடன் சைகை மொழியைக் கற்க முழுமையான வழிகாட்டி.',
        'port': 'போர்ட்',
        'launch': 'தொடங்கு'
    },
    'de': {
        'title': 'Gebärdensprache',
        'subtitle': 'Kommunikationsplattform für Alle',
        'choose_language': 'Sprache Wählen',
        'username': 'Benutzername',
        'password': 'Passwort',
        'login': 'Anmelden',
        'demo_creds': 'Demo-Anmeldedaten',
        'error_invalid': 'Ungültiger Benutzername oder Passwort!',
        'welcome': 'Willkommen',
        'logout': 'Abmelden',
        'dashboard_title': 'Dashboard - Anwendungen'
    },
    'zh': {
        'title': '手语',
        'subtitle': '人人可用的交流平台',
        'choose_language': '选择语言',
        'username': '用户名',
        'password': '密码',
        'login': '登录',
        'demo_creds': '演示凭据',
        'error_invalid': '用户名或密码无效！',
        'welcome': '欢迎',
        'logout': '登出',
        'dashboard_title': '仪表板 - 应用程序'
    },
    'ja': {
        'title': '手話',
        'subtitle': '皆のためのコミュニケーションプラットフォーム',
        'choose_language': '言語を選択',
        'username': 'ユーザー名',
        'password': 'パスワード',
        'login': 'ログイン',
        'demo_creds': 'デモ資格情報',
        'error_invalid': '無効なユーザー名またはパスワード！',
        'welcome': 'ようこそ',
        'logout': 'ログアウト',
        'dashboard_title': 'ダッシュボード - アプリケーション'
    },
    'ar': {
        'title': 'لغة الإشارة',
        'subtitle': 'منصة التواصل للجميع',
        'choose_language': 'اختر اللغة',
        'username': 'اسم المستخدم',
        'password': 'كلمة المرور',
        'login': 'تسجيل الدخول',
        'demo_creds': 'بيانات اعتماد تجريبية',
        'error_invalid': 'اسم مستخدم أو كلمة مرور غير صالحة!',
        'welcome': 'مرحبا',
        'logout': 'تسجيل الخروج',
        'dashboard_title': 'لوحة القيادة - التطبيقات'
    }
}

# Default to English for other languages
for lang in ['it', 'pt', 'ko', 'ru']:
    TRANSLATIONS[lang] = TRANSLATIONS['en']

def get_translation(lang_code, key):
    """Get translation for a specific language and key"""
    return TRANSLATIONS.get(lang_code, TRANSLATIONS['en']).get(key, TRANSLATIONS['en'][key])

# Login decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# HTML Templates
LOGIN_PAGE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SignConverter - Create Account</title>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Poppins', sans-serif;
            background: #F5B3B3;
            min-height: 100vh;
            display: flex;
            overflow: hidden;
        }
        
        /* Left Panel - Login Form */
        .left-panel {
            width: 40%;
            background: rgba(245, 179, 179, 0.9);
            padding: 60px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            position: relative;
            z-index: 2;
        }
        
        /* Brand Header */
        .brand {
            position: absolute;
            top: 40px;
            left: 60px;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .brand-icon {
            font-size: 2rem;
        }
        
        .brand-name {
            font-size: 1.5rem;
            font-weight: 600;
            color: white;
        }
        
        /* Contact Button */
        .contact-btn {
            position: absolute;
            top: 40px;
            right: 60px;
            background: white;
            color: #F5B3B3;
            border: none;
            padding: 12px 30px;
            border-radius: 25px;
            font-size: 0.95rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.3s;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        }
        
        .contact-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
        }
        
        /* Login Container */
        .login-container {
            max-width: 400px;
            animation: slideInLeft 0.6s ease-out;
        }
        
        @keyframes slideInLeft {
            from {
                opacity: 0;
                transform: translateX(-50px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }
        
        .login-header {
            margin-bottom: 40px;
        }
        
        .login-header h1 {
            font-size: 2.5rem;
            color: white;
            font-weight: 600;
            margin-bottom: 10px;
        }
        
        .login-header p {
            color: rgba(255, 255, 255, 0.9);
            font-size: 1.1rem;
            font-weight: 300;
        }
        
        /* Form Styles */
        .form-group {
            margin-bottom: 25px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: rgba(255, 255, 255, 0.9);
            font-size: 0.85rem;
            font-weight: 400;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .form-group input,
        .form-group select {
            width: 100%;
            padding: 16px 20px;
            background: rgba(255, 255, 255, 0.9);
            border: none;
            border-radius: 12px;
            font-size: 1rem;
            font-family: 'Poppins', sans-serif;
            color: #333;
            transition: all 0.3s;
        }
        
        .form-group input::placeholder {
            color: #999;
        }
        
        .form-group input:focus,
        .form-group select:focus {
            outline: none;
            background: white;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
            transform: translateY(-2px);
        }
        
        /* Password Input with Eye Icon */
        .password-wrapper {
            position: relative;
        }
        
        .password-wrapper input {
            padding-right: 50px;
        }
        
        .password-toggle {
            position: absolute;
            right: 15px;
            top: 50%;
            transform: translateY(-50%);
            background: none;
            border: none;
            cursor: pointer;
            font-size: 1.2rem;
            color: #999;
            transition: color 0.3s;
        }
        
        .password-toggle:hover {
            color: #666;
        }
        
        /* Buttons */
        .btn-signup {
            width: 100%;
            padding: 16px;
            background: rgba(255, 255, 255, 0.3);
            color: white;
            border: none;
            border-radius: 12px;
            font-size: 1rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.3s;
            margin-bottom: 15px;
        }
        
        .btn-signup:hover {
            background: rgba(255, 255, 255, 0.4);
            transform: translateY(-2px);
        }
        
        .btn-email {
            width: 100%;
            padding: 16px;
            background: white;
            color: #F5B3B3;
            border: none;
            border-radius: 12px;
            font-size: 1rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.3s;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        }
        
        .btn-email:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
        }
        
        .login-link {
            text-align: center;
            margin-top: 25px;
            color: rgba(255, 255, 255, 0.9);
            font-size: 0.9rem;
        }
        
        .login-link a {
            color: white;
            font-weight: 600;
            text-decoration: none;
            border-bottom: 2px solid white;
            padding-bottom: 2px;
        }
        
        /* Right Panel - Illustration */
        .right-panel {
            flex: 1;
            background: #F5B3B3;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
            overflow: hidden;
        }
        
        .illustration {
            position: relative;
            animation: float 3s ease-in-out infinite;
        }
        
        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-20px); }
        }
        
        /* 3D Character */
        .character {
            font-size: 20rem;
            filter: drop-shadow(0 20px 40px rgba(0, 0, 0, 0.2));
        }
        
        /* Chat Bubbles */
        .chat-bubble {
            position: absolute;
            animation: bubbleFloat 4s ease-in-out infinite;
        }
        
        .chat-bubble-1 {
            top: 15%;
            left: 20%;
            font-size: 4rem;
            animation-delay: 0s;
        }
        
        .chat-bubble-2 {
            top: 25%;
            right: 25%;
            font-size: 3rem;
            animation-delay: 1s;
        }
        
        @keyframes bubbleFloat {
            0%, 100% { transform: translateY(0px) scale(1); }
            50% { transform: translateY(-15px) scale(1.05); }
        }
        
        /* Decorative Elements */
        .plant {
            position: absolute;
            bottom: 10%;
            right: 15%;
            font-size: 4rem;
            animation: sway 4s ease-in-out infinite;
        }
        
        @keyframes sway {
            0%, 100% { transform: rotate(-5deg); }
            50% { transform: rotate(5deg); }
        }
        
        .coffee {
            position: absolute;
            bottom: 30%;
            left: 20%;
            font-size: 3rem;
            animation: steam 2s ease-in-out infinite;
        }
        
        @keyframes steam {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-5px); }
        }
        
        /* Alert Styles */
        .alert {
            padding: 15px 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            font-size: 0.9rem;
            animation: slideDown 0.3s ease-out;
        }
        
        @keyframes slideDown {
            from {
                opacity: 0;
                transform: translateY(-10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .alert-error {
            background: rgba(255, 255, 255, 0.95);
            color: #dc3545;
            border-left: 4px solid #dc3545;
        }
        
        .alert-success {
            background: rgba(255, 255, 255, 0.95);
            color: #28a745;
            border-left: 4px solid #28a745;
        }
        
        /* Responsive */
        @media (max-width: 1024px) {
            .left-panel {
                width: 50%;
            }
            .character {
                font-size: 15rem;
            }
        }
        
        @media (max-width: 768px) {
            body {
                flex-direction: column;
            }
            .left-panel {
                width: 100%;
                padding: 40px 30px;
            }
            .right-panel {
                display: none;
            }
            .brand {
                left: 30px;
                top: 30px;
            }
            .contact-btn {
                right: 30px;
                top: 30px;
            }
        }
    </style>
</head>
<body>
    <!-- Left Panel - Login Form -->
    <div class="left-panel">
        <!-- Brand -->
        <div class="brand">
            <span class="brand-icon">🤟</span>
            <span class="brand-name">SignConverter</span>
        </div>
        
        <!-- Contact Button -->
        <button class="contact-btn" onclick="alert('Contact: support@signconverter.com')">Contact Us</button>
        
        <!-- Login Container -->
        <div class="login-container">
            <div class="login-header">
                <h1>Create an account</h1>
                <p>Let's get started!</p>
            </div>
            
            {% if error %}
            <div class="alert alert-error">
                ❌ {{ error }}
            </div>
            {% endif %}
            
            {% if success %}
            <div class="alert alert-success">
                ✅ {{ success }}
            </div>
            {% endif %}
            
            <form method="POST" action="/login">
                <!-- Language Selection -->
                <div class="form-group">
                    <label for="language">Language</label>
                    <select id="language" name="language" onchange="changeLanguage()">
                        <option value="en" {{ 'selected' if selected_lang == 'en' else '' }}>🇺🇸 English</option>
                        <option value="es" {{ 'selected' if selected_lang == 'es' else '' }}>🇪🇸 Español</option>
                        <option value="fr" {{ 'selected' if selected_lang == 'fr' else '' }}>🇫🇷 Français</option>
                        <option value="de" {{ 'selected' if selected_lang == 'de' else '' }}>🇩🇪 Deutsch</option>
                        <option value="hi" {{ 'selected' if selected_lang == 'hi' else '' }}>🇮� हिंदी</option>
                        <option value="ta" {{ 'selected' if selected_lang == 'ta' else '' }}>�� தமிழ்</option>
                        <option value="zh" {{ 'selected' if selected_lang == 'zh' else '' }}>�🇳 中文</option>
                        <option value="ja" {{ 'selected' if selected_lang == 'ja' else '' }}>�� 日本語</option>
                    </select>
                </div>
                
                <!-- Username -->
                <div class="form-group">
                    <label for="username">Name</label>
                    <input type="text" id="username" name="username" placeholder="Enter your name" required autofocus>
                </div>
                
                <!-- Email (acts as username in demo) -->
                <div class="form-group">
                    <label for="email">Email</label>
                    <input type="text" id="email" placeholder="Hello@reallygreasite.com" readonly style="opacity: 0.6;">
                </div>
                
                <!-- Password -->
                <div class="form-group">
                    <label for="password">Password</label>
                    <div class="password-wrapper">
                        <input type="password" id="password" name="password" placeholder="••••••••••" required>
                        <button type="button" class="password-toggle" onclick="togglePassword()">👁️</button>
                    </div>
                </div>
                
                <!-- Sign Up Button -->
                <button type="submit" class="btn-signup">
                    Sign up
                </button>
                
                <!-- Continue with Email -->
                <button type="button" class="btn-email" onclick="document.getElementById('username').focus()">
                    Continue with email
                </button>
                
                <!-- Login Link -->
                <div class="login-link">
                    Already have an account? <a href="#" onclick="showCredentials(); return false;">Log in</a>
                </div>
            </form>
        </div>
    </div>
    
    <!-- Right Panel - Illustration -->
    <div class="right-panel">
        <div class="illustration">
            <div class="character">🧘‍♀️</div>
        </div>
        
        <!-- Chat Bubbles -->
        <div class="chat-bubble chat-bubble-1">💬</div>
        <div class="chat-bubble chat-bubble-2">💭</div>
        
        <!-- Decorative Elements -->
        <div class="plant">🪴</div>
        <div class="coffee">☕</div>
    </div>
    
    <script>
        function changeLanguage() {
            const lang = document.getElementById('language').value;
            window.location.href = '/login?lang=' + lang;
        }
        
        function togglePassword() {
            const passwordInput = document.getElementById('password');
            const toggle = document.querySelector('.password-toggle');
            
            if (passwordInput.type === 'password') {
                passwordInput.type = 'text';
                toggle.textContent = '👁️‍🗨️';
            } else {
                passwordInput.type = 'password';
                toggle.textContent = '👁️';
            }
        }
        
        function showCredentials() {
            alert('Demo Login Credentials:\\n\\n' +
                  'Username: admin | Password: admin123\\n' +
                  'Username: demo | Password: demo123\\n' +
                  'Username: user | Password: user123\\n' +
                  'Username: mn | Password: m12');
        }
    </script>
</body>
</html>
'''

DASHBOARD_PAGE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    
    <!-- Performance optimizations -->
    <meta name="renderer" content="webkit">
    <meta http-equiv="Cache-Control" content="max-age=31536000">
    <link rel="dns-prefetch" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.googleapis.com" crossorigin>
    
    <title>SignConverter - Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        /* CSS Performance: Use will-change for animated elements */
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Poppins', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
            min-height: 100vh;
            padding: 20px;
            /* Enable GPU acceleration */
            transform: translateZ(0);
            -webkit-font-smoothing: antialiased;
        }
        
        .header {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 20px 30px;
            margin-bottom: 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        }
        
        .header h1 {
            font-size: 2rem;
            background: linear-gradient(135deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .user-info {
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .user-info span {
            color: #333;
            font-weight: 600;
        }
        
        .btn-logout {
            padding: 10px 25px;
            background: linear-gradient(135deg, #ef4444, #dc2626);
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s;
        }
        
        .btn-logout:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(239, 68, 68, 0.4);
        }
        
        .dashboard-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 30px;
            max-width: 1600px;
            margin: 0 auto;
        }
        
        .module-card {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            transition: all 0.3s;
        }
        
        .module-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0, 0, 0, 0.3);
        }
        
        .module-header {
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #e0e0e0;
        }
        
        .module-header h2 {
            font-size: 1.5rem;
            color: #333;
        }
        
        .module-icon {
            font-size: 2.5rem;
        }
        
        /* Text to Sign Styles */
        .text-input {
            width: 100%;
            min-height: 120px;
            padding: 15px;
            border: 2px solid #e0e0e0;
            border-radius: 12px;
            font-size: 1rem;
            font-family: 'Poppins', sans-serif;
            resize: vertical;
            transition: all 0.3s;
        }
        
        .text-input:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        .btn-convert {
            padding: 12px 30px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: 600;
            font-size: 1rem;
            margin: 10px 5px;
            transition: all 0.3s;
        }
        
        .btn-convert:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        .btn-clear {
            padding: 12px 30px;
            background: #6c757d;
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: 600;
            font-size: 1rem;
            margin: 10px 5px;
            transition: all 0.3s;
        }
        
        .output-area {
            margin-top: 20px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 12px;
            min-height: 200px;
        }
        
        .emoji-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
            gap: 15px;
        }
        
        .emoji-card {
            background: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            transition: all 0.3s;
        }
        
        .emoji-card:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 20px rgba(0, 0, 0, 0.2);
        }
        
        .emoji-icon {
            font-size: 3rem;
            margin-bottom: 8px;
        }
        
        .emoji-word {
            font-weight: 600;
            color: #333;
            font-size: 0.9rem;
        }
        
        /* Camera Styles */
        .camera-container {
            position: relative;
            background: #000;
            border-radius: 12px;
            overflow: hidden;
            margin: 20px 0;
        }
        
        .camera-feed {
            width: 100%;
            height: auto;
            display: block;
        }
        
        .camera-placeholder {
            width: 100%;
            height: 400px;
            background: linear-gradient(135deg, #2c3e50, #34495e);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: white;
        }
        
        .camera-placeholder h3 {
            font-size: 1.5rem;
            margin-bottom: 10px;
        }
        
        .btn-camera {
            padding: 12px 30px;
            background: linear-gradient(135deg, #10b981, #059669);
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: 600;
            font-size: 1rem;
            margin: 10px 5px;
            transition: all 0.3s;
        }
        
        .btn-camera:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(16, 185, 129, 0.4);
        }
        
        .btn-camera:disabled {
            background: #6c757d;
            cursor: not-allowed;
            transform: none;
        }
        
        .detection-result {
            margin-top: 15px;
            padding: 15px;
            background: white;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }
        
        .detection-result h3 {
            color: #667eea;
            margin-bottom: 10px;
        }
        
        .detection-text {
            font-size: 2rem;
            font-weight: 700;
            color: #333;
        }
        
        @media (max-width: 768px) {
            .dashboard-container {
                grid-template-columns: 1fr;
            }
            
            .header {
                flex-direction: column;
                gap: 15px;
                text-align: center;
            }
        }
        .app-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 30px;
            max-width: 1200px;
            margin: 0 auto;
        }
        
        .app-card {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 25px;
            padding: 40px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
            transition: transform 0.3s, box-shadow 0.3s;
            text-align: center;
            cursor: pointer;
            /* GPU acceleration for smooth animations */
            will-change: transform;
            backface-visibility: hidden;
        }
        
        .app-card:hover {
            transform: translateY(-10px) translateZ(0);
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.3);
        }
        
        .app-icon {
            font-size: 5rem;
            margin-bottom: 20px;
            display: block;
        }
        
        .app-title {
            font-size: 1.8rem;
            font-weight: 700;
            color: #333;
            margin-bottom: 15px;
        }
        
        .app-description {
            color: #666;
            font-size: 1rem;
            margin-bottom: 20px;
            line-height: 1.6;
        }
        
        .app-port {
            display: inline-block;
            background: #e0e7ff;
            color: #667eea;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.9rem;
            font-weight: 600;
            margin-bottom: 25px;
        }
        
        .btn-launch {
            width: 100%;
            padding: 15px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 12px;
            font-size: 1.2rem;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.3s;
            position: relative;
            overflow: hidden;
        }
        
        .btn-launch:hover {
            transform: translateY(-2px) translateZ(0);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4);
        }
        
        .btn-launch:active {
            transform: scale(0.98);
        }
        
        /* Instant click feedback */
        .btn-launch::after {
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
        
        .btn-launch:active::after {
            width: 300px;
            height: 300px;
        }
        
        .btn-launch.green {
            background: linear-gradient(135deg, #10b981, #059669);
        }
        
        .btn-launch.orange {
            background: linear-gradient(135deg, #f59e0b, #d97706);
        }
        
        .btn-launch.purple {
            background: linear-gradient(135deg, #8b5cf6, #6d28d9);
        }
        
        .btn-launch.blue {
            background: linear-gradient(135deg, #3b82f6, #1d4ed8);
        }
        
        .features-list {
            text-align: left;
            margin: 20px 0;
            padding: 0;
            list-style: none;
        }
        
        .features-list li {
            padding: 8px 0;
            color: #555;
            font-size: 0.95rem;
        }
        
        .features-list li:before {
            content: "✓ ";
            color: #10b981;
            font-weight: bold;
            margin-right: 8px;
        }
        
        .info-box {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 25px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            border-left: 5px solid #667eea;
        }
        
        .info-box h3 {
            color: #667eea;
            margin-bottom: 10px;
            font-size: 1.2rem;
        }
        
        .info-box p {
            color: #666;
            font-size: 0.95rem;
            line-height: 1.6;
        }
        
        /* Settings Menu Styles */
        .settings-btn {
            position: relative;
            padding: 12px 25px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s;
            margin-right: 15px;
        }
        
        .settings-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        .settings-modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.7);
            z-index: 1000;
            animation: fadeIn 0.3s;
        }
        
        .settings-content {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: white;
            border-radius: 25px;
            padding: 40px;
            max-width: 700px;
            width: 90%;
            max-height: 80vh;
            overflow-y: auto;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4);
        }
        
        .settings-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 3px solid #667eea;
        }
        
        .settings-header h2 {
            font-size: 2rem;
            background: linear-gradient(135deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .close-btn {
            background: #ef4444;
            color: white;
            border: none;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            font-size: 1.5rem;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .close-btn:hover {
            background: #dc2626;
            transform: rotate(90deg);
        }
        
        .settings-section {
            margin-bottom: 30px;
            padding: 25px;
            background: #f8f9fa;
            border-radius: 15px;
        }
        
        .settings-section h3 {
            color: #333;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .settings-section h3 span {
            font-size: 1.5rem;
        }
        
        .schedule-form {
            display: flex;
            flex-direction: column;
            gap: 15px;
        }
        
        .schedule-input {
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 1rem;
            font-family: 'Poppins', sans-serif;
            transition: all 0.3s;
        }
        
        .schedule-input:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        .schedule-list {
            margin-top: 15px;
            list-style: none;
            padding: 0;
        }
        
        .schedule-item {
            background: white;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        }
        
        .schedule-item-time {
            font-weight: 600;
            color: #667eea;
            margin-right: 15px;
        }
        
        .schedule-item-task {
            flex-grow: 1;
            color: #333;
        }
        
        .delete-btn {
            background: #ef4444;
            color: white;
            border: none;
            padding: 8px 15px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.9rem;
            transition: all 0.3s;
        }
        
        .delete-btn:hover {
            background: #dc2626;
            transform: scale(1.05);
        }
        
        .file-upload-area {
            display: flex;
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .upload-btn {
            flex: 1;
            padding: 15px;
            background: linear-gradient(135deg, #10b981, #059669);
            color: white;
            border: none;
            border-radius: 12px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }
        
        .upload-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(16, 185, 129, 0.4);
        }
        
        .file-list {
            list-style: none;
            padding: 0;
        }
        
        .file-item {
            background: white;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        }
        
        .file-info {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .file-icon {
            font-size: 1.5rem;
        }
        
        .file-name {
            font-weight: 500;
            color: #333;
        }
        
        .file-actions {
            display: flex;
            gap: 10px;
        }
        
        .download-btn {
            background: #3b82f6;
            color: white;
            border: none;
            padding: 8px 15px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.9rem;
            transition: all 0.3s;
        }
        
        .download-btn:hover {
            background: #2563eb;
            transform: scale(1.05);
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        @keyframes rainbow {
            0% { filter: hue-rotate(0deg); }
            100% { filter: hue-rotate(360deg); }
        }
        
        /* AI Chat Modal Styles */
        .ai-chat-modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.7);
            z-index: 10000;
            animation: fadeIn 0.3s ease;
        }
        
        .ai-chat-container {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            width: 90%;
            max-width: 800px;
            height: 80vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        .ai-chat-header {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }
        
        .ai-chat-header h2 {
            margin: 0;
            color: white;
            font-size: 24px;
        }
        
        .close-btn {
            background: rgba(255,255,255,0.2);
            border: none;
            color: white;
            font-size: 30px;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .close-btn:hover {
            background: rgba(255,255,255,0.3);
            transform: rotate(90deg);
        }
        
        .ai-chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: rgba(255,255,255,0.05);
        }
        
        .ai-message, .user-message {
            margin-bottom: 20px;
            display: flex;
            gap: 15px;
            animation: slideUp 0.3s ease;
        }
        
        .user-message {
            flex-direction: row-reverse;
        }
        
        .ai-avatar, .user-avatar {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: rgba(255,255,255,0.2);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            flex-shrink: 0;
        }
        
        .ai-message-content, .user-message-content {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 15px;
            border-radius: 15px;
            color: white;
            max-width: 70%;
        }
        
        .user-message-content {
            background: rgba(255,255,255,0.2);
        }
        
        .ai-message-content strong, .user-message-content strong {
            display: block;
            margin-bottom: 5px;
            color: #ffd700;
        }
        
        .ai-message-content ul {
            margin: 10px 0;
            padding-left: 20px;
        }
        
        .ai-message-content li {
            margin: 5px 0;
        }
        
        .ai-chat-input-area {
            padding: 20px;
            background: rgba(0,0,0,0.2);
            display: flex;
            gap: 10px;
        }
        
        .ai-chat-input {
            flex: 1;
            padding: 15px;
            border: none;
            border-radius: 25px;
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            color: white;
            font-size: 16px;
            outline: none;
        }
        
        .ai-chat-input::placeholder {
            color: rgba(255,255,255,0.5);
        }
        
        .ai-send-btn {
            padding: 15px 30px;
            border: none;
            border-radius: 25px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            font-size: 16px;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .ai-send-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        }
        
        @keyframes slideUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🤟 SignConverter Dashboard</h1>
        <div class="user-info">
            <button class="settings-btn" onclick="openSettings()">⚙️ {{ settings }}</button>
            <span>👤 Welcome, <strong>{{ username }}</strong>!</span>
            <button class="btn-logout" onclick="logout()">🚪 Logout</button>
        </div>
    </div>
    
    <!-- Settings Modal -->
    <div id="settingsModal" class="settings-modal">
        <div class="settings-content">
            <div class="settings-header">
                <h2>⚙️ {{ settings }}</h2>
                <button class="close-btn" onclick="closeSettings()">×</button>
            </div>
            
            <!-- Logout Section -->
            <div class="settings-section">
                <h3><span>🚪</span> {{ logout }}</h3>
                <p style="color: #666; margin-bottom: 15px;">End your current session securely</p>
                <button class="btn-logout" onclick="logout()" style="width: 100%;">
                    {{ logout }}
                </button>
            </div>
            
            <!-- Day Scheduler Section -->
            <div class="settings-section">
                <h3><span>📅</span> {{ schedule_title }}</h3>
                <div class="schedule-form">
                    <input type="time" id="taskTime" class="schedule-input" placeholder="{{ time_placeholder }}">
                    <input type="text" id="taskDescription" class="schedule-input" placeholder="{{ task_placeholder }}">
                    <button class="btn-convert" onclick="addTask()">➕ {{ add_task }}</button>
                </div>
                <ul id="scheduleList" class="schedule-list"></ul>
            </div>
            
            <!-- File Manager Section -->
            <div class="settings-section">
                <h3><span>📁</span> {{ files_title }}</h3>
                <div class="file-upload-area">
                    <label class="upload-btn">
                        <input type="file" id="videoUpload" accept="video/*" style="display: none;" onchange="handleVideoUpload(this)">
                        🎥 {{ upload_video }}
                    </label>
                    <label class="upload-btn">
                        <input type="file" id="textUpload" accept=".txt,.pdf,.doc,.docx" style="display: none;" onchange="handleTextUpload(this)">
                        📄 {{ upload_text }}
                    </label>
                </div>
                <h4 style="margin-top: 20px; color: #333;">{{ my_files }}</h4>
                <ul id="fileList" class="file-list"></ul>
            </div>
        </div>
    </div>
    
    <div class="info-box">
        <h3>📋 Instructions</h3>
        <p>
            <strong>Welcome to SignConverter!</strong> Choose an application below to get started. 
            Click the "🚀 Launch" button on any card to open the application.
        </p>
    </div>
    
    <div class="app-grid">
        <!-- Text to Sign Web Application -->
        <div class="app-card">
            <span class="app-icon">✍️</span>
            <h2 class="app-title">{{ app_text_to_sign }}</h2>
            <p class="app-description">
                {{ app_text_to_sign_desc }}
            </p>
            <span class="app-port">🌐 {{ port }} 5500</span>
            
            <button class="btn-launch green" onclick="openTextToSignWeb()">
                🚀 {{ launch }}
            </button>
        </div>
        
        <!-- Sign to Text Enhanced Application -->
        <div class="app-card">
            <span class="app-icon">📹</span>
            <h2 class="app-title">{{ app_sign_to_text }}</h2>
            <p class="app-description">
                {{ app_sign_to_text_desc }}
            </p>
            <span class="app-port">🌐 {{ port }} 7600</span>
            
            <button class="btn-launch orange" onclick="openSignToTextEnhanced()">
                🚀 {{ launch }}
            </button>
        </div>
        
        <!-- Voice Assistant Application -->
        <div class="app-card">
            <span class="app-icon">🎤</span>
            <h2 class="app-title">{{ app_voice_assistant }}</h2>
            <p class="app-description">
                {{ app_voice_assistant_desc }}
            </p>
            <span class="app-port">🌐 {{ port }} 8002</span>
            
            <button class="btn-launch purple" onclick="openVoiceAssistant()">
                🚀 {{ launch }}
            </button>
        </div>
        
        <!-- Learning Resources Application -->
        <div class="app-card">
            <span class="app-icon">📚</span>
            <h2 class="app-title">{{ app_learning }}</h2>
            <p class="app-description">
                {{ app_learning_desc }}
            </p>
            <span class="app-port">🌐 {{ port }} 8003</span>
            
            <button class="btn-launch blue" onclick="openLearningResources()">
                🚀 {{ launch }}
            </button>
        </div>
        
        <!-- AI Mode - Gemini Chat Application -->
        <div class="app-card">
            <span class="app-icon">🤖</span>
            <h2 class="app-title">AI Mode - Gemini Chat</h2>
            <p class="app-description">
                Chat with AI assistant powered by Google Gemini for sign language help, translations, and learning support.
            </p>
            <span class="app-port">🌐 AI Powered</span>
            
            <button class="btn-launch" style="background: linear-gradient(135deg, #ea4335, #4285f4, #34a853, #fbbc05); animation: rainbow 3s ease infinite;" onclick="openAIModeChat()">
                🤖 Launch AI Chat
            </button>
        </div>
    </div>
    
    <!-- AI Chat Modal -->
    <div id="aiChatModal" class="ai-chat-modal">
        <div class="ai-chat-container">
            <div class="ai-chat-header">
                <h2>🤖 AI Mode - Gemini Assistant</h2>
                <button class="close-btn" onclick="closeAIChat()">×</button>
            </div>
            <div class="ai-chat-messages" id="aiChatMessages">
                <div class="ai-message">
                    <div class="ai-avatar">🤖</div>
                    <div class="ai-message-content">
                        <strong>Gemini AI</strong>
                        <p>Hello! I'm your AI assistant. I can help you with:</p>
                        <ul>
                            <li>Sign language translations</li>
                            <li>Learning sign language</li>
                            <li>Understanding sign language gestures</li>
                            <li>General questions about sign language</li>
                        </ul>
                        <p>How can I assist you today?</p>
                    </div>
                </div>
            </div>
            <div class="ai-chat-input-area">
                <input type="text" id="aiChatInput" class="ai-chat-input" placeholder="Type your message..." onkeypress="if(event.key==='Enter') sendAIMessage()">
                <button class="ai-send-btn" onclick="sendAIMessage()">
                    <span>📤 Send</span>
                </button>
            </div>
        </div>
    </div>
    
    <script>
        // Settings Modal Functions
        function openSettings() {
            document.getElementById('settingsModal').style.display = 'block';
            loadSchedule();
            loadFiles();
        }
        
        function closeSettings() {
            document.getElementById('settingsModal').style.display = 'none';
        }
        
        // Close modal when clicking outside
        window.onclick = function(event) {
            const modal = document.getElementById('settingsModal');
            if (event.target === modal) {
                closeSettings();
            }
        }
        
        // Day Scheduler Functions
        let schedule = JSON.parse(localStorage.getItem('schedule') || '[]');
        
        function loadSchedule() {
            const scheduleList = document.getElementById('scheduleList');
            scheduleList.innerHTML = '';
            
            schedule.sort((a, b) => a.time.localeCompare(b.time));
            
            schedule.forEach((task, index) => {
                const li = document.createElement('li');
                li.className = 'schedule-item';
                li.innerHTML = `
                    <span class="schedule-item-time">${task.time}</span>
                    <span class="schedule-item-task">${task.description}</span>
                    <button class="delete-btn" onclick="deleteTask(${index})">🗑️</button>
                `;
                scheduleList.appendChild(li);
            });
        }
        
        function addTask() {
            const time = document.getElementById('taskTime').value;
            const description = document.getElementById('taskDescription').value;
            
            if (!time || !description) {
                alert('Please fill in both time and task description!');
                return;
            }
            
            schedule.push({ time, description });
            localStorage.setItem('schedule', JSON.stringify(schedule));
            
            document.getElementById('taskTime').value = '';
            document.getElementById('taskDescription').value = '';
            
            loadSchedule();
        }
        
        function deleteTask(index) {
            if (confirm('Delete this task?')) {
                schedule.splice(index, 1);
                localStorage.setItem('schedule', JSON.stringify(schedule));
                loadSchedule();
            }
        }
        
        // File Manager Functions
        let userFiles = JSON.parse(localStorage.getItem('userFiles') || '[]');
        
        function loadFiles() {
            const fileList = document.getElementById('fileList');
            fileList.innerHTML = '';
            
            if (userFiles.length === 0) {
                fileList.innerHTML = '<p style="text-align: center; color: #999; padding: 20px;">No files uploaded yet</p>';
                return;
            }
            
            userFiles.forEach((file, index) => {
                const li = document.createElement('li');
                li.className = 'file-item';
                const icon = file.type.includes('video') ? '🎥' : '📄';
                li.innerHTML = `
                    <div class="file-info">
                        <span class="file-icon">${icon}</span>
                        <span class="file-name">${file.name}</span>
                    </div>
                    <div class="file-actions">
                        <button class="download-btn" onclick="downloadFile(${index})">⬇️ Download</button>
                        <button class="delete-btn" onclick="deleteFile(${index})">🗑️ Delete</button>
                    </div>
                `;
                fileList.appendChild(li);
            });
        }
        
        function handleVideoUpload(input) {
            handleFileUpload(input, 'video');
        }
        
        function handleTextUpload(input) {
            handleFileUpload(input, 'text');
        }
        
        function handleFileUpload(input, type) {
            const file = input.files[0];
            if (!file) return;
            
            // Check file size (max 50MB)
            if (file.size > 50 * 1024 * 1024) {
                alert('File is too large! Maximum size is 50MB.');
                return;
            }
            
            const reader = new FileReader();
            reader.onload = function(e) {
                userFiles.push({
                    name: file.name,
                    type: file.type,
                    size: file.size,
                    data: e.target.result,
                    uploadDate: new Date().toISOString()
                });
                localStorage.setItem('userFiles', JSON.stringify(userFiles));
                loadFiles();
                alert(`${file.name} uploaded successfully!`);
            };
            reader.readAsDataURL(file);
            input.value = ''; // Clear input
        }
        
        function downloadFile(index) {
            const file = userFiles[index];
            const link = document.createElement('a');
            link.href = file.data;
            link.download = file.name;
            link.click();
        }
        
        function deleteFile(index) {
            if (confirm(`Delete ${userFiles[index].name}?`)) {
                userFiles.splice(index, 1);
                localStorage.setItem('userFiles', JSON.stringify(userFiles));
                loadFiles();
            }
        }
        
        // INSTANT app opening - ultra-fast with invisible background processes
        async function openApp(appKey, url) {
            // IMMEDIATE navigation - no delays for instant user experience
            window.location.href = url;
            
            // Start server in background (invisible, non-blocking)
            // Uses sendBeacon for guaranteed execution even after page navigation
            try {
                // Beacon API - fastest, guaranteed delivery
                const data = JSON.stringify({ appKey: appKey });
                navigator.sendBeacon(`/api/open_app/${appKey}`, data);
            } catch (error) {
                // Fallback to fetch with keepalive
                fetch(`/api/open_app/${appKey}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    keepalive: true
                }).catch(() => console.log('Background server starting...'));
            }
        }
        
        function openTextToSignWeb() {
            openApp('text_to_sign', 'http://localhost:5500');
        }
        
        function openSignToTextEnhanced() {
            openApp('sign_to_text', 'http://localhost:7600');
        }
        
        function openVoiceAssistant() {
            openApp('voice_assistant', 'http://localhost:8002');
        }
        
        function openLearningResources() {
            openApp('learning_resources', 'http://localhost:8003');
        }
        
        // AI Chat Functions
        function openAIModeChat() {
            document.getElementById('aiChatModal').style.display = 'block';
        }
        
        function closeAIChat() {
            document.getElementById('aiChatModal').style.display = 'none';
        }
        
        function sendAIMessage() {
            const input = document.getElementById('aiChatInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Add user message
            const messagesContainer = document.getElementById('aiChatMessages');
            const userMsg = document.createElement('div');
            userMsg.className = 'user-message';
            userMsg.innerHTML = `
                <div class="user-avatar">👤</div>
                <div class="user-message-content">
                    <strong>You</strong>
                    <p>${message}</p>
                </div>
            `;
            messagesContainer.appendChild(userMsg);
            
            // Clear input
            input.value = '';
            
            // Scroll to bottom
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
            
            // Simulate AI response (in production, this would call Google Gemini API)
            setTimeout(() => {
                const aiMsg = document.createElement('div');
                aiMsg.className = 'ai-message';
                
                // Generate context-aware response
                let aiResponse = generateAIResponse(message);
                
                aiMsg.innerHTML = `
                    <div class="ai-avatar">🤖</div>
                    <div class="ai-message-content">
                        <strong>Gemini AI</strong>
                        <p>${aiResponse}</p>
                    </div>
                `;
                messagesContainer.appendChild(aiMsg);
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
            }, 1000);
        }
        
        function generateAIResponse(userMessage) {
            const msg = userMessage.toLowerCase();
            
            // Sign language related responses
            if (msg.includes('hello') || msg.includes('hi')) {
                return "Hello! 👋 I'm here to help with sign language. Would you like to learn a new sign, translate text to sign language, or practice recognition?";
            }
            else if (msg.includes('learn') || msg.includes('teach')) {
                return "Great! I can help you learn sign language. 📚 You can:<br>• Use 'Text to Sign' to see how words are signed<br>• Use 'Sign to Text' to practice recognition<br>• Check 'Learning Resources' for structured lessons<br>What would you like to start with?";
            }
            else if (msg.includes('translate')) {
                return "I can help translate text to sign language! 🔤➡️🤟<br>Click on 'Text to Sign Web' application to convert any text into sign language animations. Which word or phrase would you like to translate?";
            }
            else if (msg.includes('practice') || msg.includes('test')) {
                return "Practice makes perfect! 💪<br>Use the 'Sign to Text Enhanced' application to practice your signs with the camera. The system will recognize your gestures in real-time. Ready to try?";
            }
            else if (msg.includes('voice') || msg.includes('speak')) {
                return "You can use voice commands! 🎤<br>The 'Voice Assistant' application converts your speech to sign language. Just speak naturally and see the signs appear. Want to try it?";
            }
            else if (msg.includes('help') || msg.includes('how')) {
                return "I'm here to help! Here are the main features:<br>📝 Text to Sign - Convert text to signs<br>📹 Sign to Text - Recognize signs via camera<br>🎤 Voice Assistant - Speech to sign conversion<br>📚 Learning Resources - Structured lessons<br>What specific help do you need?";
            }
            else if (msg.includes('thank')) {
                return "You're welcome! 😊 Feel free to ask if you need anything else about sign language.";
            }
            else {
                return "I understand you're asking about: <strong>" + userMessage + "</strong><br><br>As an AI assistant for SignConverter, I can help with:<br>• Learning sign language<br>• Translating text to signs<br>• Practicing sign recognition<br>• Understanding sign language gestures<br>• General sign language questions<br><br>How can I assist you specifically?";
            }
        }
        
        // Close modal when clicking outside
        window.onclick = function(event) {
            const modal = document.getElementById('aiChatModal');
            if (event.target === modal) {
                closeAIChat();
            }
        }
        
        function openAIMode() {
            // Open Google Gemini AI in a new embedded chat
            const aiWindow = window.open('https://gemini.google.com/', '_blank', 'width=1200,height=800');
            if (!aiWindow) {
                // If popup blocked, redirect in same tab
                window.location.href = 'https://gemini.google.com/';
            }
        }
        
        // Add CSS animations
        const style = document.createElement('style');
        style.textContent = `
            @keyframes fadeIn {
                from { opacity: 0; }
                to { opacity: 1; }
            }
        `;
        document.head.appendChild(style);
        
        function logout() {
            if (confirm('Are you sure you want to logout?')) {
                window.location.href = '/logout';
            }
        }
    </script>
</body>
</html>
'''

# Routes
@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    # Get selected language from query parameter or default to English
    selected_lang = request.args.get('lang', request.form.get('language', 'en'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        language = request.form.get('language', 'en')
        
        if username in USERS and USERS[username] == password:
            session['username'] = username
            session['language'] = language
            session.permanent = True
            return redirect(url_for('dashboard'))
        else:
            error_msg = get_translation(language, 'error_invalid')
            return render_template_string(LOGIN_PAGE, 
                error=error_msg,
                selected_lang=language,
                title=get_translation(language, 'title'),
                subtitle=get_translation(language, 'subtitle'),
                choose_language=get_translation(language, 'choose_language'),
                username_label=get_translation(language, 'username'),
                password_label=get_translation(language, 'password'),
                login_button=get_translation(language, 'login')
            )
    
    # GET request - show login form with selected language
    return render_template_string(LOGIN_PAGE,
        selected_lang=selected_lang,
        title=get_translation(selected_lang, 'title'),
        subtitle=get_translation(selected_lang, 'subtitle'),
        choose_language=get_translation(selected_lang, 'choose_language'),
        username_label=get_translation(selected_lang, 'username'),
        password_label=get_translation(selected_lang, 'password'),
        login_button=get_translation(selected_lang, 'login')
    )

@app.route('/dashboard')
@login_required
def dashboard():
    # Get user's selected language from session, default to English
    user_lang = session.get('language', 'en')
    
    # PERFORMANCE MODE: Check if servers need to be started
    # Only start if PERFORMANCE_MODE is disabled (if enabled, they're already running)
    if not PERFORMANCE_MODE:
        def prestart_all_servers():
            """Start all servers in background when dashboard loads"""
            for app_key in APP_SERVERS.keys():
                if not is_port_in_use(APP_SERVERS[app_key]['port']):
                    print(f"🔄 Pre-starting {APP_SERVERS[app_key]['name']} in background...")
                    start_server(app_key)
        
        # Start servers in separate thread - non-blocking
        prestart_thread = threading.Thread(target=prestart_all_servers, daemon=True)
        prestart_thread.start()
    
    return render_template_string(DASHBOARD_PAGE, 
        username=session['username'],
        dashboard_title=get_translation(user_lang, 'dashboard_title'),
        welcome=get_translation(user_lang, 'welcome'),
        logout_text=get_translation(user_lang, 'logout'),
        logout=get_translation(user_lang, 'logout'),
        settings=get_translation(user_lang, 'settings'),
        schedule=get_translation(user_lang, 'schedule'),
        files=get_translation(user_lang, 'files'),
        schedule_title=get_translation(user_lang, 'schedule_title'),
        add_task=get_translation(user_lang, 'add_task'),
        task_placeholder=get_translation(user_lang, 'task_placeholder'),
        time_placeholder=get_translation(user_lang, 'time_placeholder'),
        save_task=get_translation(user_lang, 'save_task'),
        files_title=get_translation(user_lang, 'files_title'),
        upload_video=get_translation(user_lang, 'upload_video'),
        upload_text=get_translation(user_lang, 'upload_text'),
        my_files=get_translation(user_lang, 'my_files'),
        app_text_to_sign=get_translation(user_lang, 'app_text_to_sign'),
        app_text_to_sign_desc=get_translation(user_lang, 'app_text_to_sign_desc'),
        app_sign_to_text=get_translation(user_lang, 'app_sign_to_text'),
        app_sign_to_text_desc=get_translation(user_lang, 'app_sign_to_text_desc'),
        app_voice_assistant=get_translation(user_lang, 'app_voice_assistant'),
        app_voice_assistant_desc=get_translation(user_lang, 'app_voice_assistant_desc'),
        app_learning=get_translation(user_lang, 'app_learning'),
        app_learning_desc=get_translation(user_lang, 'app_learning_desc'),
        port=get_translation(user_lang, 'port'),
        launch=get_translation(user_lang, 'launch')
    )

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/check_server/<app_key>')
@login_required
def check_server(app_key):
    """Check if a server is running"""
    if app_key not in APP_SERVERS:
        return jsonify({'error': 'Invalid app key'}), 400
    
    app_config = APP_SERVERS[app_key]
    is_running = is_port_in_use(app_config['port'])
    
    return jsonify({
        'running': is_running,
        'port': app_config['port'],
        'name': app_config['name']
    })

@app.route('/api/start_server/<app_key>', methods=['POST'])
@login_required
def start_server_api(app_key):
    """Start a server for the specified application"""
    if app_key not in APP_SERVERS:
        return jsonify({'error': 'Invalid app key'}), 400
    
    success = start_server(app_key)
    app_config = APP_SERVERS[app_key]
    
    return jsonify({
        'success': success,
        'port': app_config['port'],
        'name': app_config['name'],
        'url': f'http://localhost:{app_config["port"]}'
    })

@app.route('/api/open_app/<app_key>', methods=['POST'])
@login_required
def open_app(app_key):
    """Instant opening with invisible background server start"""
    if app_key not in APP_SERVERS:
        return jsonify({'error': 'Invalid app key'}), 400
    
    app_config = APP_SERVERS[app_key]
    
    # Ultra-fast check if server is running
    if not is_port_in_use(app_config['port']):
        print(f"📱 Server not running. Starting {app_config['name']} in background...")
        
        # Start server in background thread - INSTANT, non-blocking
        def start_async():
            start_server(app_key)
        
        thread = threading.Thread(target=start_async, daemon=True)
        thread.start()
        
        # Minimal verification - just 2 quick checks for instant response
        for i in range(2):
            time.sleep(0.3)  # Super fast - only 0.3 seconds
            if is_port_in_use(app_config['port']):
                break
    
    # Return immediately for instant user experience
    url = f'http://localhost:{app_config["port"]}'
    return jsonify({
        'success': True,
        'url': url,
        'name': app_config['name'],
        'instant': True
    })

@app.route('/test')
def test():
    # Test route without authentication - returns simple dashboard HTML
    return render_template_string(DASHBOARD_PAGE,
        username='TestUser',
        dashboard_title='Dashboard - Applications',
        welcome='Welcome',
        logout='Logout',
        settings='Settings',
        schedule='Day Scheduler',
        files='File Manager',
        schedule_title='Schedule Your Day',
        add_task='Add Task',
        task_placeholder='Enter task...',
        time_placeholder='Time',
        save_task='Save',
        files_title='Upload & Manage Files',
        upload_video='Upload Video',
        upload_text='Upload Text',
        my_files='My Files',
        app_text_to_sign='Text to Sign Web',
        app_text_to_sign_desc='Convert text to sign language',
        app_sign_to_text='Sign to Text Enhanced',
        app_sign_to_text_desc='Camera-based sign detection',
        app_voice_assistant='Voice Assistant',
        app_voice_assistant_desc='Speech to sign language',
        app_learning='Learning Resources',
        app_learning_desc='Learn sign language',
        port='Port',
        launch='Launch'
    )

# No API routes needed - dashboard only launches external apps

def open_browser():
    time.sleep(2)
    webbrowser.open('http://localhost:8000')

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🤟 SIGNCONVERTER - LOGIN DASHBOARD SYSTEM")
    print("="*70)
    
    # PERFORMANCE MODE: Check all files before starting
    if PERFORMANCE_MODE:
        performance_mode_check()
    
    print("🌐 Access at: http://localhost:8000")
    print("="*70)
    print("\n📋 Demo Login Credentials:")
    print("   Username: admin / Password: admin123")
    print("   Username: demo  / Password: demo123")
    print("   Username: user  / Password: user123")
    print("   Username: mn    / Password: m12")
    print("="*70 + "\n")
    
    sys.stdout.flush()
    
    # PERFORMANCE MODE: Pre-start all servers for instant access
    if PERFORMANCE_MODE:
        performance_mode_prestart()
        
        # Start health monitoring in background
        print("💚 Starting server health monitoring system...")
        health_thread = threading.Thread(target=health_check_servers, daemon=True)
        health_thread.start()
    
    # Start browser
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run server
    try:
        print("🚀 Starting Flask server...")
        print("✅ Server is running. Press Ctrl+C to stop.\n")
        sys.stdout.flush()
        app.run(debug=False, host='0.0.0.0', port=8000, threaded=True, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Server error: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")
    finally:
        print("\n✅ Cleanup complete")


# SignGemma - Quick Start Guide

## 🚀 How to Run SignGemma

### Option 1: Double-Click Method (Easiest)
1. Navigate to: `C:\Users\dhara\OneDrive\Documents\SignGemma\`
2. Double-click `START_SIGNGEMMA.bat`
3. Wait for the server to start (you'll see initialization messages)
4. Open your web browser and go to: http://localhost:8000

### Option 2: Command Line Method
1. Open PowerShell or Command Prompt
2. Run these commands:
```batch
cd C:\Users\dhara\OneDrive\Documents\SignGemma
START_SIGNGEMMA.bat
```

### Option 3: Manual Method
1. Open PowerShell as Administrator
2. Run these commands:
```powershell
cd C:\Users\dhara\OneDrive\Documents\SignGemma\backend
$env:PYTHONPATH="C:\Users\dhara\OneDrive\Documents\SignGemma"
C:\Users\dhara\AppData\Local\Programs\Python\Python312\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## 🌐 Access URLs
Once the server is running:
- **Main Application**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

## ✅ Success Indicators
You'll know the server is running when you see:
```
INFO: Uvicorn running on http://0.0.0.0:8000
🚀 Starting SignGemma Backend...
✅ All services initialized successfully!
```

## 🔧 Troubleshooting

### Problem: "Cannot open" or "Cannot run"
**Solution 1**: Make sure you're in the right directory
```bash
cd C:\Users\dhara\OneDrive\Documents\SignGemma
```

**Solution 2**: Check if Python is installed correctly
```bash
C:\Users\dhara\AppData\Local\Programs\Python\Python312\python.exe --version
```

**Solution 3**: Check if port 8000 is available
```bash
netstat -an | findstr :8000
```
If port is busy, either stop the existing process or use a different port.

### Problem: Server starts but browser shows error
**Solution**: Wait for full initialization (30-60 seconds) and refresh the browser.

### Problem: "Module not found" errors
**Solution**: Make sure PYTHONPATH is set correctly:
```bash
set PYTHONPATH=C:\Users\dhara\OneDrive\Documents\SignGemma
```

## 🛑 How to Stop the Server
- In the terminal where server is running: Press `Ctrl+C`
- Or close the command prompt window

## 📱 Features Available
1. **Sign-to-Text**: Real-time sign language recognition
2. **Text-to-Sign**: Convert text to sign language animation
3. **Voice Assistant**: Multi-language speech processing
4. **API Documentation**: Complete REST API at /docs

## 🆘 Still Having Issues?
1. Make sure all files are in the correct location
2. Check that Python 3.12 is installed
3. Verify all dependencies are installed
4. Try running as Administrator
5. Check firewall/antivirus settings

---
*SignGemma AI Sign Language Communication System v1.0*
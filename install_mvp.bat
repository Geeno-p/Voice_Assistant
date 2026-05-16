@echo off
REM Quick MVP Installation Script for Windows

echo 🚀 Installing Voice AI Assistant MVP...
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.8+
    exit /b 1
)

echo ✅ Python found
python --version
echo.

REM Install dependencies
echo 📦 Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ Installation failed
    exit /b 1
)

echo ✅ Dependencies installed
echo.

REM Setup .env
echo 🔑 Setting up API key...
if not exist .env (
    copy .env.template .env
    echo 📝 Created .env file from template
    echo ⚠️  Please edit .env and add your GEMINI_API_KEY
) else (
    echo ✅ .env file already exists
)

echo.
echo 🧪 Testing components...
python test_mvp.py

echo.
echo ==================================================
echo 🎉 Installation complete!
echo ==================================================
echo.
echo Next steps:
echo 1. Edit .env and add your GEMINI_API_KEY
echo 2. Run: python run_mvp.py
echo 3. Open: http://localhost:8501
echo.
echo ✨ Ready to demo!
pause

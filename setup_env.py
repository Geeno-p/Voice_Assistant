#!/usr/bin/env python3
"""
Virtual Environment Setup Script for Voice Assistant

This script creates a virtual environment and installs all required dependencies.
It also sets up the basic project structure and configuration files.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def run_command(command, description=""):
    """Run a shell command and handle errors."""
    print(f"Running: {description or command}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        if e.stderr:
            print(f"Error output: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is 3.8 or higher."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"Error: Python 3.8+ required, found {version.major}.{version.minor}")
        return False
    print(f"Python version: {version.major}.{version.minor}.{version.micro} ✓")
    return True


def create_virtual_environment():
    """Create a virtual environment."""
    venv_path = Path("venv")
    
    if venv_path.exists():
        print("Virtual environment already exists")
        return True
    
    print("Creating virtual environment...")
    return run_command(f"{sys.executable} -m venv venv", "Creating virtual environment")


def get_activation_command():
    """Get the appropriate activation command for the platform."""
    if platform.system() == "Windows":
        return "venv\\Scripts\\activate"
    else:
        return "source venv/bin/activate"


def get_pip_command():
    """Get the appropriate pip command for the platform."""
    if platform.system() == "Windows":
        return "venv\\Scripts\\pip"
    else:
        return "venv/bin/pip"


def install_dependencies():
    """Install required dependencies."""
    pip_cmd = get_pip_command()
    
    # Upgrade pip first
    if not run_command(f"{pip_cmd} install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install requirements
    if not run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies"):
        return False
    
    return True


def create_config_files():
    """Create configuration files."""
    
    # Create .env template
    env_template = """# Voice Assistant Configuration
# Copy this file to .env and fill in your API keys

# Required: Google Gemini AI API Key
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: Speech Recognition Settings
RECOGNITION_LANGUAGE=en-US
CONFIDENCE_THRESHOLD=0.7

# Optional: Voice Settings
VOICE_SPEED=150
VOICE_PITCH=0
VOICE_ID=default

# Optional: Performance Settings
MAX_CONCURRENT_USERS=5
MAX_MEMORY_MB=500

# Optional: Logging
LOG_LEVEL=INFO
DEBUG_MODE=false
"""
    
    with open(".env.template", "w") as f:
        f.write(env_template)
    
    print("Created .env.template file")
    
    # Create config.json template
    config_template = {
        "gemini_api_key": "",
        "recognition_language": "en-US",
        "confidence_threshold": 0.7,
        "voice_settings": {
            "speed": 150.0,
            "pitch": 0.0,
            "voice_id": "default",
            "volume": 0.9
        },
        "performance": {
            "max_concurrent_users": 5,
            "max_conversation_history": 100,
            "max_memory_usage_mb": 500,
            "speech_recognition_timeout": 5,
            "ai_response_timeout": 10,
            "voice_synthesis_timeout": 3
        },
        "log_level": "INFO",
        "debug_mode": False
    }
    
    import json
    with open("config.json.template", "w") as f:
        json.dump(config_template, f, indent=2)
    
    print("Created config.json.template file")


def create_data_directory():
    """Create data directory structure."""
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    # Create subdirectories
    (data_dir / "conversations").mkdir(exist_ok=True)
    (data_dir / "audio").mkdir(exist_ok=True)
    (data_dir / "logs").mkdir(exist_ok=True)
    
    print("Created data directory structure")


def create_gitignore():
    """Create .gitignore file."""
    gitignore_content = """# Virtual Environment
venv/
env/
.venv/

# Environment Variables
.env

# API Keys and Secrets
config.json
*.key
*.pem

# Data Files
data/conversations/
data/audio/
data/logs/
*.csv
*.xlsx

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Testing
.pytest_cache/
.coverage
htmlcov/
.tox/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Audio Files (temporary)
*.wav
*.mp3
*.flac
temp_audio/
"""
    
    with open(".gitignore", "w") as f:
        f.write(gitignore_content)
    
    print("Created .gitignore file")


def main():
    """Main setup function."""
    print("Voice Assistant Project Setup")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create virtual environment
    if not create_virtual_environment():
        print("Failed to create virtual environment")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("Failed to install dependencies")
        sys.exit(1)
    
    # Create configuration files
    create_config_files()
    
    # Create data directory
    create_data_directory()
    
    # Create .gitignore
    create_gitignore()
    
    print("\n" + "=" * 40)
    print("Setup completed successfully!")
    print("\nNext steps:")
    print(f"1. Activate virtual environment: {get_activation_command()}")
    print("2. Copy .env.template to .env and add your Gemini API key")
    print("3. Run the application: python -m streamlit run app.py")
    print("\nFor development:")
    print("- Run tests: pytest")
    print("- Format code: black voice_assistant/")
    print("- Type checking: mypy voice_assistant/")


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Development utility script for Voice Assistant.

Provides quick commands for common development tasks.
"""

import sys
import subprocess
from pathlib import Path


def run_command(command, description=""):
    """Run a shell command and handle errors."""
    print(f"Running: {description or command}")
    try:
        result = subprocess.run(command, shell=True, check=True)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        return False


def activate_venv():
    """Get the virtual environment activation command."""
    if sys.platform == "win32":
        return "venv\\Scripts\\activate"
    else:
        return "source venv/bin/activate"


def get_python():
    """Get the Python executable path."""
    if sys.platform == "win32":
        return "venv\\Scripts\\python.exe"
    else:
        return "venv/bin/python"


def main():
    """Main development utility."""
    if len(sys.argv) < 2:
        print("Voice Assistant Development Utility")
        print("Usage: python dev.py <command>")
        print("\nAvailable commands:")
        print("  setup     - Run initial setup")
        print("  test      - Run setup verification tests")
        print("  cli       - Run CLI interface")
        print("  web       - Run web interface")
        print("  install   - Install/update dependencies")
        print("  clean     - Clean temporary files")
        print("  help      - Show this help")
        return
    
    command = sys.argv[1].lower()
    python_exe = get_python()
    
    if command == "setup":
        print("Running initial setup...")
        run_command("python setup_env.py", "Initial project setup")
    
    elif command == "test":
        print("Running setup verification...")
        run_command(f"{python_exe} test_setup.py", "Setup verification tests")
    
    elif command == "cli":
        print("Starting CLI interface...")
        print(f"Activate virtual environment: {activate_venv()}")
        run_command(f"{python_exe} main.py", "CLI interface")
    
    elif command == "web":
        print("Starting web interface...")
        print(f"Activate virtual environment: {activate_venv()}")
        run_command(f"{python_exe} -m streamlit run web_app.py", "Web interface")
    
    elif command == "install":
        print("Installing/updating dependencies...")
        run_command(f"{python_exe} -m pip install --upgrade pip", "Upgrading pip")
        run_command(f"{python_exe} -m pip install -r requirements.txt", "Installing dependencies")
    
    elif command == "clean":
        print("Cleaning temporary files...")
        # Clean Python cache
        import shutil
        for cache_dir in Path(".").rglob("__pycache__"):
            shutil.rmtree(cache_dir, ignore_errors=True)
            print(f"Removed: {cache_dir}")
        
        # Clean temporary audio files
        temp_audio = Path("temp_audio")
        if temp_audio.exists():
            shutil.rmtree(temp_audio, ignore_errors=True)
            print(f"Removed: {temp_audio}")
        
        print("Cleanup completed")
    
    elif command == "help":
        main()  # Show help
    
    else:
        print(f"Unknown command: {command}")
        print("Run 'python dev.py help' for available commands")


if __name__ == "__main__":
    main()
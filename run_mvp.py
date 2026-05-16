#!/usr/bin/env python3
"""Quick MVP Launcher"""
import os
import sys
from pathlib import Path

# Check API key
if not os.getenv("GEMINI_API_KEY"):
    print("⚠️  GEMINI_API_KEY not set!")
    print("Set it: export GEMINI_API_KEY='your-key-here'")
    print("Or create .env file with: GEMINI_API_KEY=your-key-here")
    sys.exit(1)

print("🚀 Starting Voice AI Assistant MVP...")
print("📍 Open browser at: http://localhost:8501")
print("⏹️  Press Ctrl+C to stop")

os.system("streamlit run web_app.py")

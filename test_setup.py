#!/usr/bin/env python3
"""
Test script to verify the Voice Assistant setup is working correctly.
"""

import sys
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all core modules can be imported."""
    print("Testing imports...")
    
    try:
        from voice_assistant.config import Config, get_config
        print("✓ Configuration module imported successfully")
        
        from voice_assistant.utils.logger import get_logger, setup_logging
        print("✓ Logging module imported successfully")
        
        import pandas as pd
        print(f"✓ Pandas imported successfully (version: {pd.__version__})")
        
        import streamlit as st
        print(f"✓ Streamlit imported successfully (version: {st.__version__})")
        
        import speech_recognition as sr
        print(f"✓ SpeechRecognition imported successfully (version: {sr.__version__})")
        
        import google.generativeai as genai
        print("✓ Google Generative AI imported successfully")
        
        import pyttsx3
        print("✓ pyttsx3 imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False


def test_configuration():
    """Test configuration system."""
    print("\nTesting configuration...")
    
    try:
        from voice_assistant.config import get_config
        
        config = get_config()
        print(f"✓ Configuration loaded: language={config.recognition_language}")
        print(f"✓ Voice settings: speed={config.voice_settings.speed} WPM")
        print(f"✓ Performance: max_users={config.performance.max_concurrent_users}")
        
        # Test validation
        config.validate()
        print("✓ Configuration validation passed")
        
        return True
        
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        return False


def test_logging():
    """Test logging system."""
    print("\nTesting logging...")
    
    try:
        from voice_assistant.utils.logger import setup_logging, get_logger
        
        # Setup logging
        setup_logging(log_level="INFO", enable_console=True)
        
        # Create logger
        logger = get_logger("test_setup")
        
        # Test different log levels
        logger.info("Info message test")
        logger.warning("Warning message test")
        
        # Test context logging
        logger.set_context(component="test", user_id="test_user")
        logger.info("Context message test")
        
        # Test performance logging
        logger.log_performance("test_operation", 0.123)
        
        print("✓ Logging system working correctly")
        return True
        
    except Exception as e:
        print(f"✗ Logging error: {e}")
        return False


def test_data_directory():
    """Test data directory structure."""
    print("\nTesting data directory...")
    
    try:
        from voice_assistant.config import get_config
        
        config = get_config()
        config.ensure_data_directory()
        
        data_dir = Path(config.data_directory)
        if data_dir.exists():
            print(f"✓ Data directory exists: {data_dir}")
            
            subdirs = ["conversations", "audio", "logs"]
            for subdir in subdirs:
                subdir_path = data_dir / subdir
                if subdir_path.exists():
                    print(f"✓ Subdirectory exists: {subdir}")
                else:
                    print(f"✗ Subdirectory missing: {subdir}")
                    return False
            
            return True
        else:
            print(f"✗ Data directory missing: {data_dir}")
            return False
            
    except Exception as e:
        print(f"✗ Data directory error: {e}")
        return False


def test_main_application():
    """Test main application initialization."""
    print("\nTesting main application...")
    
    try:
        from main import VoiceAssistantApp
        
        # Initialize app
        app = VoiceAssistantApp()
        print("✓ Main application initialized successfully")
        
        # Test configuration access
        print(f"✓ App config: {app.config.recognition_language}")
        
        return True
        
    except Exception as e:
        print(f"✗ Main application error: {e}")
        return False


def main():
    """Run all tests."""
    print("Voice Assistant Setup Verification")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_configuration,
        test_logging,
        test_data_directory,
        test_main_application,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()  # Add spacing between tests
    
    print("=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Setup is complete and working correctly.")
        print("\nNext steps:")
        print("1. Copy .env.template to .env and add your Gemini API key")
        print("2. Run the CLI: python main.py")
        print("3. Run the web interface: streamlit run web_app.py")
        print("4. Proceed to task 2: Implement core data models")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
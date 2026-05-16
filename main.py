#!/usr/bin/env python3
"""
Main Entry Point for Voice Agentic AI Assistant

This module provides the main application orchestrator that coordinates
all components of the voice assistant pipeline.
"""

import sys
import asyncio
from pathlib import Path
from typing import Optional

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

from voice_assistant.config import get_config, load_config_from_file
from voice_assistant.utils.logger import setup_logging, get_logger


class VoiceAssistantApp:
    """Main application orchestrator for the Voice Assistant."""
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize the voice assistant application."""
        # Load configuration
        if config_file:
            self.config = load_config_from_file(config_file)
        else:
            self.config = get_config()
        
        # Setup logging
        setup_logging(
            log_level=self.config.log_level,
            log_file=self.config.log_file,
            log_format=self.config.log_format
        )
        
        self.logger = get_logger("voice_assistant.main")
        self.logger.info("Voice Assistant application initializing...")
        
        # Ensure data directory exists
        self.config.ensure_data_directory()
        
        # Initialize components (will be implemented in subsequent tasks)
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize all voice assistant components."""
        self.logger.info("Initializing voice assistant components...")
        
        # Components will be initialized here as they are implemented
        # self.voice_input = VoiceInputModule(self.config)
        # self.speech_recognizer = SpeechRecognizer(self.config)
        # self.pattern_extractor = PatternExtractor(self.config)
        # self.intent_classifier = IntentClassifier(self.config)
        # self.agentic_controller = AgenticController(self.config)
        # self.ai_engine = AIEngine(self.config)
        # self.voice_synthesizer = VoiceSynthesizer(self.config)
        # self.data_manager = DataManager(self.config)
        
        self.logger.info("Component initialization completed")
    
    async def process_voice_input(self, audio_source: str) -> str:
        """
        Process voice input through the complete pipeline.
        
        Args:
            audio_source: Path to audio file or 'microphone' for live input
        
        Returns:
            Generated response text
        """
        self.logger.info(f"Processing voice input from: {audio_source}")
        
        try:
            # This will be implemented as components are added
            # 1. Capture audio
            # 2. Convert speech to text
            # 3. Extract patterns
            # 4. Classify intent
            # 5. Route through agentic controller
            # 6. Generate AI response
            # 7. Synthesize speech
            # 8. Store conversation data
            
            # Placeholder response
            response = "Voice processing pipeline not yet implemented. Components will be added in subsequent tasks."
            
            self.logger.info("Voice processing completed successfully")
            return response
            
        except Exception as e:
            self.logger.log_error_with_context(e, "voice_processing")
            raise
    
    def run_cli(self):
        """Run the command-line interface."""
        self.logger.info("Starting CLI interface...")
        
        print("Voice Agentic AI Assistant")
        print("=" * 40)
        print("Configuration loaded successfully")
        print(f"Data directory: {self.config.data_directory}")
        print(f"Log level: {self.config.log_level}")
        print("=" * 40)
        
        while True:
            try:
                print("\nOptions:")
                print("1. Process audio file")
                print("2. Record from microphone (not yet implemented)")
                print("3. View configuration")
                print("4. Exit")
                
                choice = input("\nSelect option (1-4): ").strip()
                
                if choice == "1":
                    file_path = input("Enter audio file path: ").strip()
                    if Path(file_path).exists():
                        response = asyncio.run(self.process_voice_input(file_path))
                        print(f"\nResponse: {response}")
                    else:
                        print("File not found!")
                
                elif choice == "2":
                    print("Microphone recording not yet implemented")
                
                elif choice == "3":
                    self._show_configuration()
                
                elif choice == "4":
                    print("Goodbye!")
                    break
                
                else:
                    print("Invalid option!")
                    
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                self.logger.error(f"CLI error: {e}")
                print(f"Error: {e}")
    
    def _show_configuration(self):
        """Display current configuration."""
        print("\nCurrent Configuration:")
        print("-" * 30)
        print(f"Recognition Language: {self.config.recognition_language}")
        print(f"Confidence Threshold: {self.config.confidence_threshold}")
        print(f"Voice Speed: {self.config.voice_settings.speed} WPM")
        print(f"Max Concurrent Users: {self.config.performance.max_concurrent_users}")
        print(f"Debug Mode: {self.config.debug_mode}")
        print(f"API Key Configured: {'Yes' if self.config.gemini_api_key else 'No'}")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Voice Agentic AI Assistant")
    parser.add_argument(
        "--config",
        type=str,
        help="Path to configuration file (JSON format)"
    )
    parser.add_argument(
        "--interface",
        choices=["cli", "web"],
        default="cli",
        help="Interface type (default: cli)"
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize application
        app = VoiceAssistantApp(config_file=args.config)
        
        if args.interface == "cli":
            app.run_cli()
        elif args.interface == "web":
            print("Web interface will be implemented in task 13")
            print("For now, use: streamlit run web_app.py")
        
    except Exception as e:
        print(f"Failed to start application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
"""AI Engine - Gemini Integration (MVP)"""
import logging
import os
import google.generativeai as genai
from voice_assistant.core.exceptions import AIEngineError

logger = logging.getLogger(__name__)

class AIEngine:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise AIEngineError("GEMINI_API_KEY not set")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        self.conversation_history = []
        logger.info("AI Engine initialized")
    
    def generate_response(self, user_input: str) -> str:
        try:
            # Add to history
            self.conversation_history.append({"role": "user", "content": user_input})
            
            # Generate response
            response = self.model.generate_content(user_input)
            response_text = response.text
            
            # Add to history
            self.conversation_history.append({"role": "assistant", "content": response_text})
            
            logger.info(f"Generated response for: {user_input[:50]}...")
            return response_text
        except Exception as e:
            logger.error(f"AI generation failed: {e}")
            return f"I'm having trouble processing that. Error: {str(e)}"
    
    def clear_history(self):
        self.conversation_history = []

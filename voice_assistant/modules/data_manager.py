"""Data Manager - Simple CSV Storage (MVP)"""
import logging
import pandas as pd
from pathlib import Path
from datetime import datetime
from voice_assistant.core.models import ConversationRecord

logger = logging.getLogger(__name__)

class DataManager:
    def __init__(self, data_dir: str = "data/conversations"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.csv_file = self.data_dir / "conversations.csv"
        logger.info(f"DataManager initialized: {self.csv_file}")
    
    def save_conversation(self, record: ConversationRecord):
        try:
            df = pd.DataFrame([{
                'timestamp': record.timestamp,
                'user_input': record.user_input,
                'ai_response': record.ai_response,
                'intent': record.intent.intent_type if record.intent else 'unknown',
                'confidence': record.intent.confidence if record.intent else 0.0
            }])
            
            if self.csv_file.exists():
                df.to_csv(self.csv_file, mode='a', header=False, index=False)
            else:
                df.to_csv(self.csv_file, mode='w', header=True, index=False)
            
            logger.info("Conversation saved")
        except Exception as e:
            logger.error(f"Failed to save conversation: {e}")
    
    def get_recent_conversations(self, limit: int = 10):
        try:
            if not self.csv_file.exists():
                return []
            df = pd.read_csv(self.csv_file)
            return df.tail(limit).to_dict('records')
        except Exception as e:
            logger.error(f"Failed to load conversations: {e}")
            return []

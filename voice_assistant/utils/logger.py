"""
Structured Logging Infrastructure for Voice Assistant

Provides comprehensive logging with timestamp, context, and structured formatting.
Supports both file and console logging with configurable levels.
"""

import logging
import logging.handlers
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from contextlib import contextmanager


class StructuredFormatter(logging.Formatter):
    """Custom formatter that adds structured context to log messages."""
    
    def format(self, record: logging.LogRecord) -> str:
        # Create base log entry
        log_entry = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception information if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        # Add extra context if present
        if hasattr(record, 'context'):
            log_entry["context"] = record.context
        
        if hasattr(record, 'user_id'):
            log_entry["user_id"] = record.user_id
        
        if hasattr(record, 'conversation_id'):
            log_entry["conversation_id"] = record.conversation_id
        
        if hasattr(record, 'component'):
            log_entry["component"] = record.component
        
        if hasattr(record, 'processing_time'):
            log_entry["processing_time"] = record.processing_time
        
        # Return formatted JSON for structured logs, or standard format for console
        if getattr(record, 'structured', False):
            return json.dumps(log_entry, ensure_ascii=False)
        else:
            return super().format(record)


class VoiceAssistantLogger:
    """Enhanced logger with context management for voice assistant operations."""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self._context: Dict[str, Any] = {}
    
    def set_context(self, **kwargs) -> None:
        """Set persistent context for all log messages."""
        self._context.update(kwargs)
    
    def clear_context(self) -> None:
        """Clear all persistent context."""
        self._context.clear()
    
    @contextmanager
    def context(self, **kwargs):
        """Temporary context manager for log messages."""
        old_context = self._context.copy()
        self._context.update(kwargs)
        try:
            yield
        finally:
            self._context = old_context
    
    def _log_with_context(self, level: int, msg: str, *args, **kwargs) -> None:
        """Internal method to add context to log messages."""
        extra = kwargs.get('extra', {})
        extra.update(self._context)
        
        # Add structured flag for JSON formatting
        extra['structured'] = kwargs.pop('structured', False)
        
        kwargs['extra'] = extra
        self.logger.log(level, msg, *args, **kwargs)
    
    def debug(self, msg: str, *args, **kwargs) -> None:
        """Log debug message with context."""
        self._log_with_context(logging.DEBUG, msg, *args, **kwargs)
    
    def info(self, msg: str, *args, **kwargs) -> None:
        """Log info message with context."""
        self._log_with_context(logging.INFO, msg, *args, **kwargs)
    
    def warning(self, msg: str, *args, **kwargs) -> None:
        """Log warning message with context."""
        self._log_with_context(logging.WARNING, msg, *args, **kwargs)
    
    def error(self, msg: str, *args, **kwargs) -> None:
        """Log error message with context."""
        self._log_with_context(logging.ERROR, msg, *args, **kwargs)
    
    def critical(self, msg: str, *args, **kwargs) -> None:
        """Log critical message with context."""
        self._log_with_context(logging.CRITICAL, msg, *args, **kwargs)
    
    def log_performance(self, operation: str, duration: float, **context) -> None:
        """Log performance metrics with structured data."""
        self.info(
            f"Performance: {operation} completed in {duration:.3f}s",
            extra={
                "component": "performance",
                "operation": operation,
                "processing_time": duration,
                "structured": True,
                **context
            }
        )
    
    def log_error_with_context(self, error: Exception, operation: str, **context) -> None:
        """Log error with full context and exception details."""
        self.error(
            f"Error in {operation}: {str(error)}",
            exc_info=True,
            extra={
                "component": "error_handler",
                "operation": operation,
                "error_type": type(error).__name__,
                "structured": True,
                **context
            }
        )
    
    def log_user_interaction(self, user_id: str, action: str, **context) -> None:
        """Log user interaction events."""
        self.info(
            f"User interaction: {action}",
            extra={
                "component": "user_interaction",
                "user_id": user_id,
                "action": action,
                "structured": True,
                **context
            }
        )
    
    def log_ai_request(self, conversation_id: str, prompt_length: int, response_length: int, processing_time: float) -> None:
        """Log AI service requests with metrics."""
        self.info(
            f"AI request completed: prompt={prompt_length} chars, response={response_length} chars",
            extra={
                "component": "ai_engine",
                "conversation_id": conversation_id,
                "prompt_length": prompt_length,
                "response_length": response_length,
                "processing_time": processing_time,
                "structured": True,
            }
        )


def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    log_format: Optional[str] = None,
    enable_console: bool = True,
    enable_structured: bool = True
) -> None:
    """
    Set up comprehensive logging configuration.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (optional)
        log_format: Custom log format string (optional)
        enable_console: Enable console logging
        enable_structured: Enable structured JSON logging for file output
    """
    # Clear any existing handlers
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    
    # Set log level
    level = getattr(logging, log_level.upper(), logging.INFO)
    root_logger.setLevel(level)
    
    # Default format
    if log_format is None:
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Console handler
    if enable_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_formatter = logging.Formatter(log_format)
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
    
    # File handler with rotation
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Use rotating file handler to prevent large log files
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(level)
        
        if enable_structured:
            # Use structured formatter for file output
            file_formatter = StructuredFormatter()
        else:
            file_formatter = logging.Formatter(log_format)
        
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)
    
    # Log the setup completion
    logger = get_logger("voice_assistant.setup")
    logger.info(f"Logging initialized: level={log_level}, file={log_file}, structured={enable_structured}")


def get_logger(name: str) -> VoiceAssistantLogger:
    """
    Get a logger instance with voice assistant enhancements.
    
    Args:
        name: Logger name (typically module name)
    
    Returns:
        Enhanced logger instance with context management
    """
    return VoiceAssistantLogger(name)


# Convenience function for quick setup
def init_logging_from_config(config) -> None:
    """Initialize logging from configuration object."""
    setup_logging(
        log_level=config.log_level,
        log_file=config.log_file,
        log_format=config.log_format,
        enable_console=True,
        enable_structured=True
    )
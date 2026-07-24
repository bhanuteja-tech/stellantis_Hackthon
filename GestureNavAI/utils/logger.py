"""
Reusable Logger Module for GestureNav AI
Provides structured logging with automatic log directory creation
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from typing import Optional
from pathlib import Path

from utils.config import config


class GestureNavLogger:
    """Custom logger class for GestureNav AI application"""
    
    _loggers = {}
    
    @classmethod
    def get_logger(cls, name: str = __name__) -> logging.Logger:
        """
        Get or create a logger instance
        
        Args:
            name: Logger name (usually __name__ of the calling module)
            
        Returns:
            Configured logger instance
        """
        if name not in cls._loggers:
            cls._loggers[name] = cls._create_logger(name)
        return cls._loggers[name]
    
    @classmethod
    def _create_logger(cls, name: str) -> logging.Logger:
        """
        Create and configure a new logger instance
        
        Args:
            name: Logger name
            
        Returns:
            Configured logger instance
        """
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, config.logging.LOG_LEVEL))
        
        # Remove existing handlers to avoid duplicates
        logger.handlers.clear()
        
        # Create log directory if it doesn't exist
        log_dir = Path(config.logging.LOG_DIR)
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # File handler with rotation
        log_file = log_dir / config.logging.LOG_FILE
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=config.logging.MAX_BYTES,
            backupCount=config.logging.BACKUP_COUNT,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            config.logging.LOG_FORMAT,
            datefmt=config.logging.DATE_FORMAT
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    @classmethod
    def info(cls, message: str, name: str = __name__) -> None:
        """Log info message"""
        cls.get_logger(name).info(message)
    
    @classmethod
    def warning(cls, message: str, name: str = __name__) -> None:
        """Log warning message"""
        cls.get_logger(name).warning(message)
    
    @classmethod
    def error(cls, message: str, name: str = __name__, exc_info: bool = False) -> None:
        """Log error message"""
        cls.get_logger(name).error(message, exc_info=exc_info)
    
    @classmethod
    def debug(cls, message: str, name: str = __name__) -> None:
        """Log debug message"""
        cls.get_logger(name).debug(message)


# Convenience functions for direct usage
def get_logger(name: str = __name__) -> logging.Logger:
    """Get a logger instance"""
    return GestureNavLogger.get_logger(name)


def log_info(message: str, name: str = __name__) -> None:
    """Log an info message"""
    GestureNavLogger.info(message, name)


def log_warning(message: str, name: str = __name__) -> None:
    """Log a warning message"""
    GestureNavLogger.warning(message, name)


def log_error(message: str, name: str = __name__, exc_info: bool = False) -> None:
    """Log an error message"""
    GestureNavLogger.error(message, name, exc_info)


def log_debug(message: str, name: str = __name__) -> None:
    """Log a debug message"""
    GestureNavLogger.debug(message, name)

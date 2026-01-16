"""
Simple structured logging utility.
"""
import logging
import sys
from datetime import datetime
from typing import Optional


class StructuredLogger:
    """Simple structured logger for the application."""
    
    def __init__(self, name: str = "call_compliance_agent", level: int = logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # Avoid duplicate handlers
        if not self.logger.handlers:
            handler = logging.StreamHandler(sys.stdout)
            handler.setLevel(level)
            
            formatter = logging.Formatter(
                '%(asctime)s | %(levelname)-8s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def info(self, message: str, **kwargs):
        """Log info message with optional structured data."""
        if kwargs:
            extra_data = " | " + " | ".join([f"{k}={v}" for k, v in kwargs.items()])
            self.logger.info(f"{message}{extra_data}")
        else:
            self.logger.info(message)
    
    def error(self, message: str, error: Optional[Exception] = None, **kwargs):
        """Log error message with optional exception."""
        if error:
            error_msg = f"{message} | Error: {str(error)}"
        else:
            error_msg = message
        
        if kwargs:
            extra_data = " | " + " | ".join([f"{k}={v}" for k, v in kwargs.items()])
            error_msg += extra_data
        
        self.logger.error(error_msg)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        if kwargs:
            extra_data = " | " + " | ".join([f"{k}={v}" for k, v in kwargs.items()])
            self.logger.warning(f"{message}{extra_data}")
        else:
            self.logger.warning(message)
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        if kwargs:
            extra_data = " | " + " | ".join([f"{k}={v}" for k, v in kwargs.items()])
            self.logger.debug(f"{message}{extra_data}")
        else:
            self.logger.debug(message)


# Global logger instance
logger = StructuredLogger()


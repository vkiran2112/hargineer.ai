"""
Structured logging configuration for Hargineer.AI
Follows OpenTelemetry standards and agent-legible format
"""

import logging
import json
import sys
from datetime import datetime
from typing import Any, Dict
from app.core.config import get_settings


class StructuredFormatter(logging.Formatter):
    """Format logs as JSON for machine readability"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON"""
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "service": "backend",
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add trace context if available
        if hasattr(record, 'trace_id'):
            log_data['trace_id'] = record.trace_id
        if hasattr(record, 'span_id'):
            log_data['span_id'] = record.span_id
            
        # Add persona context if available
        if hasattr(record, 'persona'):
            log_data['persona'] = record.persona
        if hasattr(record, 'patient_id'):
            log_data['patient_id'] = record.patient_id
        if hasattr(record, 'document_id'):
            log_data['document_id'] = record.document_id
            
        # Add extra fields
        if hasattr(record, 'extra') and record.extra:
            log_data.update(record.extra)
            
        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
            
        return json.dumps(log_data)


class TextFormatter(logging.Formatter):
    """Format logs as readable text for development"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as text"""
        timestamp = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        level = record.levelname
        logger = record.name
        message = record.getMessage()
        
        base = f"{timestamp} [{level}] {logger}: {message}"
        
        # Add persona if available
        if hasattr(record, 'persona'):
            base += f" [persona={record.persona}]"
            
        # Add patient_id if available
        if hasattr(record, 'patient_id'):
            base += f" [patient={record.patient_id}]"
            
        # Add exception if present
        if record.exc_info:
            base += "\n" + self.formatException(record.exc_info)
            
        return base


def setup_logging():
    """Setup application logging configuration"""
    settings = get_settings()
    
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(settings.LOG_LEVEL)
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Choose formatter based on config
    if settings.LOG_FORMAT == "json":
        formatter = StructuredFormatter()
    else:
        formatter = TextFormatter()
    
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Reduce noise from third-party libraries
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("fastapi").setLevel(logging.WARNING)
    
    return root_logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance for a module"""
    return logging.getLogger(name)

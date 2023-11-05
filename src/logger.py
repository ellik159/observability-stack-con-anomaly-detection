import logging
import sys
from typing import Any, Dict
from pythonjsonlogger import json as jsonlogger
from opentelemetry import trace


class CorrelationIdFilter(logging.Filter):
    """Add trace/correlation IDs to log records"""
    
    def filter(self, record):
        # get current span context
        span = trace.get_current_span()
        ctx = span.get_span_context()
        
        if ctx and ctx.is_valid:
            record.trace_id = format(ctx.trace_id, '032x')
            record.span_id = format(ctx.span_id, '016x')
        else:
            record.trace_id = 'N/A'
            record.span_id = 'N/A'
        
        return True


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Setup structured JSON logger with trace correlation"""
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    
    # JSON formatter
    formatter = jsonlogger.JsonFormatter(
        '%(timestamp)s %(name)s %(levelname)s %(trace_id)s %(span_id)s %(message)s',
        rename_fields={
            'levelname': 'level',
            'name': 'logger',
            'timestamp': 'time'
        }
    )
    handler.setFormatter(formatter)
    
    # add correlation filter
    correlation_filter = CorrelationIdFilter()
    handler.addFilter(correlation_filter)
    
    logger.addHandler(handler)
    
    return logger


# default logger instance
logger = setup_logger('observability-app')

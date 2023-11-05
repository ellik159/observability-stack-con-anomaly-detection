from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from src.config import settings
from src.logger import logger


def setup_tracing(app=None):
    """Configure distributed tracing with Jaeger"""
    
    if not settings.ENABLE_TRACING:
        logger.info("Tracing disabled in config")
        return
    
    # create resource
    resource = Resource(attributes={
        SERVICE_NAME: settings.APP_NAME
    })
    
    # setup tracer provider
    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)
    
    # configure Jaeger exporter
    jaeger_exporter = JaegerExporter(
        agent_host_name=settings.JAEGER_AGENT_HOST,
        agent_port=settings.JAEGER_AGENT_PORT,
    )
    
    # add span processor
    span_processor = BatchSpanProcessor(jaeger_exporter)
    provider.add_span_processor(span_processor)
    
    logger.info(f"Tracing configured with Jaeger at {settings.JAEGER_AGENT_HOST}:{settings.JAEGER_AGENT_PORT}")
    
    # instrument FastAPI if app provided
    if app:
        FastAPIInstrumentor.instrument_app(app)
        logger.info("FastAPI instrumented for tracing")
    
    return trace.get_tracer(__name__)


def get_tracer():
    """Get current tracer instance"""
    return trace.get_tracer(__name__)

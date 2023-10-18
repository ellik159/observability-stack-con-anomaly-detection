from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response
from src.metrics_collector import collector


def metrics_endpoint():
    """Prometheus metrics endpoint handler"""
    # update system metrics before export
    collector.update_system_metrics()
    
    # generate prometheus format
    metrics = generate_latest()
    return Response(content=metrics, media_type=CONTENT_TYPE_LATEST)

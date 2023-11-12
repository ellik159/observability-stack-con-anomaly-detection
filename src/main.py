import asyncio
import random
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import uvicorn

# TODO: clean up imports, some might not be needed
from src.config import settings
from src.logger import logger
from src.tracer import setup_tracing, get_tracer
from src.metrics_collector import collector
from src.prometheus_exporter import metrics_endpoint
from src.anomaly_detector import detector
from src.utils import generate_random_latency, simulate_error
# import sys  # commented out, was for debugging


# Background task for anomaly detection
async def anomaly_detection_task():
    """Background task to check for anomalies periodically"""
    while True:
        try:
            await asyncio.sleep(settings.ANOMALY_CHECK_INTERVAL)
            
            # check if we need to retrain
            if detector.should_retrain():
                logger.info("Retraining anomaly detection model...")
                
                # fetch recent CPU usage data as example
                data = detector.fetch_prometheus_data('cpu_usage_percent', hours=settings.TRAINING_WINDOW_HOURS)
                
                if data and len(data) > 10:
                    success = detector.train_model(data)
                    if success:
                        detector.save_model()
                        logger.info("Model retrained successfully")
            
            # get current metrics and check for anomalies
            # in a real app, you'd fetch from prometheus
            # here we'll just simulate
            
        except Exception as e:
            logger.error(f"Error in anomaly detection task: {e}")


# App lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    
    # load existing model if available
    detector.load_model()
    
    # start anomaly detection task
    task = asyncio.create_task(anomaly_detection_task())
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    task.cancel()


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# Setup tracing
tracer = setup_tracing(app)


# Middleware to track request metrics
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Middleware to collect HTTP metrics"""
    start_time = time.time()
    
    # add some realistic latency
    await asyncio.sleep(generate_random_latency())
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    
    # record metrics
    collector.record_http_request(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code,
        duration=duration
    )
    
    return response


# Routes
@app.get("/")
async def root():
    """Root endpoint"""
    logger.info("Root endpoint accessed")
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "healthy"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "timestamp": time.time()}


@app.get("/api/users")
async def get_users():
    """Simulated users endpoint"""
    with tracer.start_as_current_span("fetch_users") as span:
        logger.info("Fetching users")
        
        # simulate some work
        await asyncio.sleep(random.uniform(0.01, 0.05))
        
        # occasionally fail
        if simulate_error():
            logger.error("Failed to fetch users")
            raise HTTPException(status_code=500, detail="Database error")
        
        users = [
            {"id": i, "name": f"User {i}", "active": random.choice([True, False])}
            for i in range(random.randint(5, 20))
        ]
        
        span.set_attribute("user_count", len(users))
        collector.set_active_users(len(users))
        
        return {"users": users, "count": len(users)}


@app.get("/api/orders")
async def get_orders():
    """Simulated orders endpoint"""
    with tracer.start_as_current_span("fetch_orders") as span:
        logger.info("Fetching orders")
        
        await asyncio.sleep(random.uniform(0.02, 0.1))
        
        order_count = random.randint(10, 50)
        orders = []
        
        for i in range(order_count):
            status = random.choice(['pending', 'completed', 'failed'])
            amount = random.uniform(10, 500)
            
            orders.append({
                "id": i,
                "status": status,
                "amount": amount,
                "currency": "USD"
            })
            
            # record metrics
            if status == 'completed':
                collector.increment_orders('success')
                collector.add_revenue(amount, 'USD')
            elif status == 'failed':
                collector.increment_orders('failed')
        
        span.set_attribute("order_count", order_count)
        
        return {"orders": orders, "count": order_count}


@app.post("/api/process")
async def process_data(data: dict):
    """Simulated data processing endpoint"""
    with tracer.start_as_current_span("process_data") as span:
        logger.info(f"Processing data: {data}")
        
        start = time.time()
        
        # simulate processing
        await asyncio.sleep(random.uniform(0.1, 0.5))
        
        duration = time.time() - start
        collector.record_processing_time('data_processing', duration)
        
        span.set_attribute("processing_time", duration)
        
        if simulate_error():
            logger.error("Processing failed")
            raise HTTPException(status_code=500, detail="Processing error")
        
        return {
            "status": "success",
            "processing_time": duration,
            "items_processed": random.randint(100, 1000)
        }


@app.get("/api/anomaly/check")
async def check_anomaly(value: float, metric_name: str = "test_metric"):
    """Check if a value is anomalous"""
    is_anomaly, score = detector.detect_anomaly(value, metric_name)
    
    return {
        "value": value,
        "metric_name": metric_name,
        "is_anomaly": is_anomaly,
        "anomaly_score": score,
        "threshold": settings.ANOMALY_THRESHOLD
    }


# Prometheus metrics endpoint
@app.get("/metrics")
async def get_metrics():
    """Expose Prometheus metrics"""
    return metrics_endpoint()


# run the app
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

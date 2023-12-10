#!/usr/bin/env python3
"""
Quick example script to demonstrate the observability stack
Run this to generate some traffic and see metrics/traces
"""

import requests
import time
import random


BASE_URL = "http://localhost:8000"


def generate_traffic():
    """Generate random API traffic"""
    
    endpoints = [
        "/",
        "/health",
        "/api/users",
        "/api/orders",
    ]
    
    print("Generating traffic to the application...")
    print("Check Prometheus at http://localhost:9090")
    print("Check Grafana at http://localhost:3000")
    print("Check Jaeger at http://localhost:16686")
    print("\nPress Ctrl+C to stop\n")
    
    request_count = 0
    
    try:
        while True:
            # random endpoint
            endpoint = random.choice(endpoints)
            
            try:
                response = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
                status = response.status_code
                print(f"[{request_count}] GET {endpoint} -> {status}")
            except Exception as e:
                print(f"[{request_count}] GET {endpoint} -> ERROR: {e}")
            
            # occasionally test anomaly detection
            if random.random() < 0.1:
                value = random.uniform(50, 200)
                try:
                    response = requests.get(
                        f"{BASE_URL}/api/anomaly/check",
                        params={"value": value, "metric_name": "test_metric"},
                        timeout=5
                    )
                    if response.status_code == 200:
                        data = response.json()
                        if data.get("is_anomaly"):
                            print(f"  🚨 ANOMALY detected! Score: {data['anomaly_score']:.3f}")
                except Exception as e:
                    pass
            
            request_count += 1
            
            # variable delay
            time.sleep(random.uniform(0.5, 2.0))
            
    except KeyboardInterrupt:
        print(f"\n\nGenerated {request_count} requests. Stopping.")


if __name__ == "__main__":
    print("Observability Stack Traffic Generator\n")
    
    # check if app is running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        print("✅ Application is running\n")
    except:
        print("❌ Application not running!")
        print("Start it with: python src/main.py")
        print("Or: uvicorn src.main:app --reload")
        exit(1)
    
    generate_traffic()

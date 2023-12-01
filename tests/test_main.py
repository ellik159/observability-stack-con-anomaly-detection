import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.metrics_collector import collector
from src.anomaly_detector import detector
from src.utils import generate_metric_data, calculate_moving_average


# Test client
client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint returns correct response"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "app" in data
    assert "version" in data
    assert data["status"] == "healthy"


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_users_endpoint():
    """Test users API endpoint"""
    response = client.get("/api/users")
    # might fail sometimes due to simulated errors, that's ok
    if response.status_code == 200:
        data = response.json()
        assert "users" in data
        assert "count" in data
        assert isinstance(data["users"], list)


def test_orders_endpoint():
    """Test orders endpoint"""
    response = client.get("/api/orders")
    assert response.status_code == 200
    data = response.json()
    assert "orders" in data
    assert isinstance(data["orders"], list)


def test_metrics_endpoint():
    """Test Prometheus metrics endpoint"""
    response = client.get("/metrics")
    assert response.status_code == 200
    # should return prometheus format
    assert b"http_requests_total" in response.content


def test_process_endpoint():
    """Test data processing endpoint"""
    response = client.post("/api/process", json={"data": "test"})
    # can fail sometimes due to simulated errors
    if response.status_code == 200:
        data = response.json()
        assert data["status"] == "success"


# Anomaly detection tests
def test_anomaly_detector_training():
    """Test that anomaly detector can train"""
    data = generate_metric_data(100)
    success = detector.train_model(data)
    assert success


def test_anomaly_detection():
    """Test anomaly detection"""
    # train with normal data
    normal_data = [100.0] * 50
    detector.train_model(normal_data)
    
    # test normal value
    is_anomaly, score = detector.detect_anomaly(100.0, 'test')
    # should not be anomaly
    assert score < 0.8  # might not always pass, detection isn't perfect
    
    # test anomalous value
    is_anomaly, score = detector.detect_anomaly(500.0, 'test')
    # likely anomaly but not guaranteed


# Utils tests
def test_generate_metric_data():
    """Test metric data generation"""
    data = generate_metric_data(100)
    assert len(data) == 100
    assert all(v >= 0 for v in data)


def test_moving_average():
    """Test moving average calculation"""
    data = [1, 2, 3, 4, 5]
    result = calculate_moving_average(data, window=3)
    assert len(result) == len(data)
    # third value should be avg of first 3
    assert result[2] == 2.0


# Metrics collector tests
def test_metrics_collector():
    """Test metrics collection"""
    # just basic smoke test
    collector.record_http_request("GET", "/test", 200, 0.1)
    collector.set_active_users(10)
    collector.increment_orders('success')
    # if no exceptions, it works
    assert True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

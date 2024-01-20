# Observability Stack with Anomaly Detection 🔍

A monitoring and observability platform that uses ML to detect anomalies in system metrics. Built with Prometheus, custom Python collectors, and distributed tracing.

## What it does

Collects custom metrics from your applications, stores them in Prometheus, and uses machine learning to detect unusual patterns. Includes distributed tracing with Jaeger and automatic log correlation for debugging.

## Quick Start ⚡

```bash
# setup venv
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# start the stack (needs Docker)
docker-compose up -d

# run the demo app
python src/main.py
# might need to install docker first
```

Then open:
- App: http://localhost:8000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)
- Jaeger: http://localhost:16686

## Features

- Custom Prometheus collector for application metrics 📊
- ML-based anomaly detection (Isolation Forest algorithm)
- Distributed tracing with OpenTelemetry + Jaeger
- Automatic log correlation with trace IDs
- Real-time alerting
- Grafana dashboards

## Architecture

```
Application
    ↓
Metrics Collector → Prometheus → Grafana
    ↓                              ↑
Anomaly Detector ──────────────────┘
    ↓
Tracer → Jaeger
    ↓
Structured Logger
```

The app exposes metrics on `/metrics`, the anomaly detector runs every 60s checking for outliers in the collected data. Traces are sent to Jaeger and logs include correlation IDs for easy debugging.

## Project Structure

```
src/
  ├── main.py              # FastAPI demo application
  ├── metrics_collector.py # Custom metric collection
  ├── prometheus_exporter.py # Prometheus endpoint
  ├── anomaly_detector.py  # ML anomaly detection
  ├── tracer.py           # Distributed tracing setup
  ├── logger.py           # Structured logging
  ├── config.py           # Configuration
  └── utils.py            # Helper functions
config/
  ├── prometheus.yml      # Prometheus config
  ├── grafana/            # Grafana dashboards
  └── alerts.yml          # Alert rules
tests/
  └── test_main.py        # Basic tests
```

## How Anomaly Detection Works

The system uses Isolation Forest, an unsupervised ML algorithm good for outlier detection. It trains on recent metric data and flags values that deviate significantly from normal patterns. Not perfect but works pretty well for most use cases.

Training happens automatically every hour using the last 24h of data. Detections are exposed as Prometheus metrics and can trigger alerts.

## TODO

- Add more sophisticated ML models (LSTM maybe?)
- Better handling of seasonal patterns
- Auto-tuning of detection thresholds
- Add more example dashboards
- Improve test coverage (currently ~50%)
- Documentation could be better

## Notes

This was harder than expected - getting the tracing context to propagate correctly took some time. The anomaly detection is pretty basic, just Isolation Forest with default params mostly. Could definitely be improved with proper feature engineering.

The log correlation works by injecting trace IDs into log records, then you can search Jaeger by trace ID from logs or vice versa. Config has a hardcoded prometheus URL that should probably be in settings.

## DevOps Setup

This project includes a complete CI/CD pipeline and Kubernetes deployment configuration:

### CI/CD Pipeline (GitHub Actions)
- **Multi-stage testing**: Python 3.9, 3.10, 3.11
- **Security scanning**: Bandit for code, Trivy for containers
- **Docker builds**: Multi-stage builds with caching
- **Preview deployments**: For pull requests
- **Notifications**: Slack integration

### Kubernetes Deployment
- **Deployment**: 3 replicas with rolling updates
- **Auto-scaling**: HPA based on CPU/Memory
- **Service**: ClusterIP with proper selectors
- **ConfigMaps**: Externalized configuration
- **Probes**: Liveness and readiness checks

### Docker
- **Multi-stage build**: Smaller final image
- **Non-root user**: Security best practices
- **Health checks**: Automatic container monitoring

To deploy to Kubernetes:
```bash
kubectl apply -f k8s/
```

## License

MIT

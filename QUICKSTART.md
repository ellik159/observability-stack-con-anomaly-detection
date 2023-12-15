# Quick Start Guide

## Prerequisites

- Python 3.12+
- Docker and Docker Compose
- Git

## Installation

1. Clone the repository:
```bash
git clone https://github.com/ellik159/-observability-stack-con-anomaly-detection.git
cd -observability-stack-con-anomaly-detection
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Stack

### Option 1: Full Stack with Docker

1. Start the observability infrastructure:
```bash
docker-compose up -d
```

2. Start the application:
```bash
PYTHONPATH=. python src/main.py
```

3. Access the services:
- Application: http://localhost:8000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)
- Jaeger UI: http://localhost:16686

### Option 2: Application Only (for development)

```bash
PYTHONPATH=. uvicorn src.main:app --reload
```

## Generating Traffic

Use the included traffic generator to create sample data:

```bash
python generate_traffic.py
```

This will send requests to various endpoints and trigger anomaly detection.

## Running Tests

```bash
pytest tests/ -v
```

## Viewing Metrics

1. Open Prometheus at http://localhost:9090
2. Try these queries:
   - `http_requests_total` - Total HTTP requests
   - `anomaly_score` - Current anomaly scores
   - `cpu_usage_percent` - CPU usage
   - `rate(http_requests_total[5m])` - Request rate

## Viewing Traces

1. Open Jaeger at http://localhost:16686
2. Select "observability-demo" from services
3. Click "Find Traces"
4. Click on any trace to see the full request flow

## Viewing Logs

Logs are output in JSON format with correlation IDs:

```bash
PYTHONPATH=. python src/main.py | jq
```

Look for `trace_id` and `span_id` fields to correlate with Jaeger traces.

## Simulating Git History

To recreate the realistic development timeline:

```bash
./setup_git.sh
```

This will create 18 commits spanning ~74 days with natural patterns.

## Troubleshooting

### Application won't start
- Make sure `PYTHONPATH` is set: `export PYTHONPATH=.`
- Check that port 8000 is available

### Docker services won't start
- Make sure Docker is running
- Check port conflicts (9090, 3000, 16686)
- Try: `docker-compose down && docker-compose up -d`

### Tests failing
- Ensure all dependencies installed: `pip install -r requirements.txt`
- Some tests may occasionally fail due to simulated errors (this is intentional)

## Next Steps

- Configure Grafana dashboards (see config/grafana/)
- Customize alert rules in config/alerts.yml
- Modify anomaly detection parameters in src/config.py
- Add your own metrics in src/metrics_collector.py

## Project Structure

```
├── src/               # Source code
├── tests/             # Test suite
├── config/            # Configuration files
├── docker-compose.yml # Docker infrastructure
├── requirements.txt   # Python dependencies
├── setup_git.sh      # Git history generator
└── TIMELINE.md       # Development history
```

## Support

This is a personal learning project. See README.md for more details.

# FinOpsFlow X
Turns cloud billing CSV files into cost insights.

## Features
- CSV ingestion (AWS, Azure and GCP-style columns) with row rejection and repeat-file skipping
- Costs by service, provider, account and month
- Cost spike detection, forecasting and recommendations
- Monthly budget tracking
- REST API and a basic dashboard

## Run
    pip install -r requirements.txt
    python make_sample.py      # creates SYNTHETIC data
    uvicorn app.main:app       # dashboard: http://127.0.0.1:8000  API: /docs
    python -m pytest

## Limitations
- CSV compatibility only, no cloud account integration. USD only.
- Only the AWS-style format is covered by tests.
- Files that partly overlap will be counted twice.
- No authentication: local use only.

## Roadmap
React frontend, PostgreSQL, Isolation Forest, scenario simulation, CSV exports, Docker.

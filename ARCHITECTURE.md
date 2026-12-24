# Architecture (planned)
```mermaid
flowchart LR
  A[Billing CSV] --> B[Ingestion and validation] --> C[(SQLite)]
  C --> D[Analytics, anomalies, forecasts] --> E[FastAPI] --> F[Dashboard]
```
Decisions: one modular application (simple to run and test); SQLite first; Decimal for money.

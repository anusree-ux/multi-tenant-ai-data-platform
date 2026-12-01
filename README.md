# Multi-Tenant AI Data Processing Platform

An experimental platform for processing customer data securely and reliably in a multi-tenant environment.

The project explores how to handle large CSV uploads, process data in the background, isolate tenant data, and recover from processing failures.

## Key Features

- Multi-tenant authentication and data isolation
- CSV upload and chunk-based processing
- Background processing using RabbitMQ workers
- Fair scheduling between tenants
- Reliable task handling and failure recovery
- Customer churn prediction using machine learning

## Tech Stack

- **Backend:** Python, FastAPI
- **Database:** PostgreSQL
- **Object Storage:** MinIO
- **Message Broker:** RabbitMQ
- **Machine Learning:** scikit-learn
- **Containerization:** Docker, Docker Compose
- **Monitoring:** Prometheus, Grafana
- **Deployment:** Kubernetes, AWS, Terraform


## Project Structure

```text
backend/          # Backend application
tests/            # Automated tests
docs/             # Project documentation
infrastructure/   # Deployment and infrastructure
scripts/          # Utility scripts
```

## Goal

To build and demonstrate a reliable multi-tenant data processing system with a focus on data isolation, fault tolerance, fair resource usage, and measurable performance.
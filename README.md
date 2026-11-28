# GCP Cloud Services & Web Application Deployment

![Google Cloud](https://img.shields.io/badge/Google_Cloud-4285F4)
![Python](https://img.shields.io/badge/Python-3776AB)
![Flask](https://img.shields.io/badge/Flask-000000)
![Docker](https://img.shields.io/badge/Docker-2496ED)
![Tests](https://img.shields.io/badge/Unit_Tests-23%2F23-success)

## Project Overview

A hands-on cloud engineering project demonstrating the
deployment of a containerized web application on Google Cloud.

The Cloud Task Manager integrates serverless computing,
managed databases, object storage, IAM, secret management,
cloud monitoring and cost governance.

## Application Features

- Create, read, update and delete tasks.
- Track pending and completed tasks.
- Export task records as JSON to Cloud Storage.
- Persist application data in Firestore.
- Responsive web dashboard.
- IAM-authenticated application access.
- CSRF protection and secure HTTP headers.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask, Gunicorn |
| Containerization | Docker |
| Compute | Cloud Run |
| Database | Firestore Native |
| Object Storage | Cloud Storage |
| Registry | Artifact Registry |
| Build Automation | Cloud Build |
| Security | IAM, Secret Manager |
| Monitoring | Cloud Monitoring |
| Logging | Cloud Logging |
| Testing | Pytest |
| Version Control | Git and GitHub |

## Architecture

    Authenticated User
           |
         HTTPS
           |
       Cloud Run
       /   |    \
      /    |     \
    Firestore  Cloud Storage  Secret Manager

    Source Code -> Cloud Build
                       |
                Artifact Registry
                       |
                   Cloud Run

    Cloud Run -> Cloud Logging
    Cloud Run -> Cloud Monitoring

    Independent Networking Exercise:
    Custom VPC -> Regional Subnet

## Cloud Configuration

- Region: us-central1
- CPU: 1 vCPU
- Memory: 512 MiB
- Minimum instances: 0
- Maximum instances: 1
- Concurrency: 20
- Request timeout: 60 seconds
- Storage class: STANDARD
- Database mode: Firestore Native

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Dashboard |
| GET | /api/health | Health check |
| GET | /api/tasks | List tasks |
| POST | /api/tasks | Create task |
| PUT | /api/tasks/:id | Update task |
| DELETE | /api/tasks/:id | Delete task |
| POST | /api/export | Export records |

## Security Implementation

- Dedicated runtime service account.
- Resource-level IAM permissions.
- Private Cloud Storage bucket.
- Public access prevention.
- Uniform bucket-level access.
- Versioned secrets through Secret Manager.
- Non-root container execution.
- Secure session cookies.
- CSRF validation.

## Verification Results

| Verification | Passed | Outstanding failures |
|---|---:|---:|
| Unit tests | 23/23 | 0 |
| Live integration checks | 25/25 | 0 |
| Final cloud inspection | 53/53 | 0 |

101 successful check executions across three stages.
Some checks overlap between stages.

## Local Unit Testing

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements-dev.txt
    python -m pytest tests/ -q

## Cost Governance

A monthly EUR 1 budget was configured with spending
alerts at 50%, 90% and 100%.

Cloud Run uses scale-to-zero to reduce idle compute costs.
Budget alerts are not hard spending limits.

## Documentation

- [Cloud Configuration](infrastructure/cloud-configuration.md)
- [Architecture](docs/architecture/architecture.md)
- [Deployment Guide](docs/deployment-guide.md)
- [Learning Notes](docs/learning-notes.md)
- [Verification Report](docs/reports/verification-summary.md)

## Limitations

This is an educational cloud engineering portfolio project.
Authorized users share the task collection.
Task listing and export are limited to 100 records.
The custom VPC is not attached to Cloud Run.
Unit tests mock cloud dependencies.

## Author

Haris Amjad

Cloud Engineering | DevOps | Cloud Infrastructure

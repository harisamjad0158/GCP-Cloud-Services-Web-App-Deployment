# System Architecture

## Application Flow

1. An authenticated user accesses Cloud Run over HTTPS.
2. Flask serves the dashboard and REST API.
3. Firestore persists task records.
4. Cloud Storage stores exported JSON records.
5. Secret Manager supplies the application secret.
6. IAM controls access to cloud resources.

## Deployment Flow

Source Code -> Cloud Build -> Artifact Registry -> Cloud Run

## Observability

Cloud Logging captures structured application events.

Cloud Monitoring provides:

- Request count
- Request latency
- Instance count
- CPU utilization
- Memory utilization

## Networking

A custom VPC and regional subnet were provisioned
and verified independently of the application.

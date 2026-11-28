# Module 03 - Cloud Services and Web App Deployment

## Compute

Cloud Run provides managed serverless container execution
with automatic scaling and HTTPS connectivity.

## Object Storage

Cloud Storage stores objects in buckets.
The application exports task records as JSON.

## Managed Databases

Firestore provides managed document-oriented storage.

## Virtual Networking

VPC networks and regional subnets provide logical
network isolation and address management.

## IAM

Dedicated service accounts and resource-level permissions
help implement least-privilege access.

## Environment Variables and Secrets

Environment variables provide application configuration.
Secret Manager stores sensitive application secrets.

## Observability

Structured logs support troubleshooting.
Monitoring metrics expose application behavior.

## Quotas and Billing

Quotas constrain resource consumption.
Budgets provide alerts but do not automatically stop spending.

## Troubleshooting

The original /healthz endpoint returned HTTP 404.
Changing it to /api/health resolved the observed problem.
The underlying cause was not conclusively established.

A storage validation failure was corrected by checking
default_storage_class instead of storage_class.

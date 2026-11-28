# Cloud Infrastructure Configuration

| Resource | Configuration |
|---|---|
| Cloud Run | 1 vCPU, 512 MiB |
| Scaling | Minimum 0, maximum 1 |
| Concurrency | 20 |
| Timeout | 60 seconds |
| Firestore | Native mode |
| Region | us-central1 |
| Cloud Storage | Regional STANDARD |
| Storage security | Uniform access, public access prevention |
| Artifact Registry | Docker repository |
| Secret Manager | Versioned secret |
| VPC | Custom subnet mode |
| Subnet | 10.20.1.0/24 |
| Private Google Access | Enabled |
| Monthly budget | EUR 1 |

## Runtime IAM Roles

- roles/datastore.user
- roles/storage.objectUser
- roles/secretmanager.secretAccessor

Storage and secret permissions are resource-scoped.
Cloud Run invocation requires authorized access.

## Networking

The custom VPC is an independent networking exercise.
Cloud Run uses default serverless networking.

## Future Security Improvements

Review the default Compute Engine service account
Editor binding before changing its permissions.

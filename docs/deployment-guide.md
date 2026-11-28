# Deployment Guide

## Prerequisites

- Google Cloud project with billing enabled.
- Google Cloud CLI and authenticated account.
- Required Google Cloud APIs enabled.
- Firestore Native database.
- Private Cloud Storage bucket.
- Artifact Registry Docker repository.
- Runtime service account with required IAM permissions.
- Secret Manager secret with an enabled version.

## Configuration

Set the following environment variables for your project:

    export PROJECT_ID="your-project-id"
    export REGION="us-central1"
    export REPOSITORY="webapp-images"
    export SERVICE="cloud-task-manager"
    export BUCKET="your-bucket-name"
    export RUNTIME_SA="your-runtime-service-account"
    export SECRET_NAME="app-secret-key"
    export SECRET_VERSION="1"

## Deployment

After provisioning all prerequisites:

    bash scripts/deploy.sh

## Application Access

Grant Cloud Run Invoker to the intended user.

Start an authenticated proxy:

    gcloud run services proxy cloud-task-manager \
      --project="$PROJECT_ID" \
      --region=us-central1 \
      --port=8081

Open port 8081 through Cloud Shell Web Preview.

## Verification

    bash scripts/verify.sh

## Cleanup

The cleanup script deletes the entire specified project.
Use it only for a dedicated disposable lab project.

Do not execute cleanup against a shared or production project.

## Script Validation

The reusable scripts require environment-specific configuration.
Syntax validation does not establish successful redeployment.

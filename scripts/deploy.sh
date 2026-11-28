#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

: "${PROJECT_ID:?Set PROJECT_ID}"
: "${BUCKET:?Set BUCKET}"
: "${RUNTIME_SA:?Set RUNTIME_SA}"

REGION="${REGION:-us-central1}"
REPOSITORY="${REPOSITORY:-webapp-images}"
SERVICE="${SERVICE:-cloud-task-manager}"
SECRET_NAME="${SECRET_NAME:-app-secret-key}"
SECRET_VERSION="${SECRET_VERSION:-1}"

TAG="$(date -u +%Y%m%d%H%M%S)"
IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/${SERVICE}:${TAG}"

gcloud builds submit \
    --project="$PROJECT_ID" \
    --tag="$IMAGE" .

gcloud run deploy "$SERVICE" \
    --project="$PROJECT_ID" \
    --region="$REGION" \
    --image="$IMAGE" \
    --service-account="$RUNTIME_SA" \
    --port=8080 \
    --cpu=1 \
    --memory=512Mi \
    --min-instances=0 \
    --max-instances=1 \
    --concurrency=20 \
    --timeout=60 \
    --set-env-vars="GCP_PROJECT=$PROJECT_ID,STORAGE_BUCKET=$BUCKET,APP_ENV=production" \
    --set-secrets="APP_SECRET_KEY=${SECRET_NAME}:${SECRET_VERSION}" \
    --no-allow-unauthenticated

echo "Deployment completed."

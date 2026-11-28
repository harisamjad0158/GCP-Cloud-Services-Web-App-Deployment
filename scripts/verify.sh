#!/usr/bin/env bash
set -Eeuo pipefail

: "${PROJECT_ID:?Set PROJECT_ID}"

REGION="${REGION:-us-central1}"
SERVICE="${SERVICE:-cloud-task-manager}"

URL=$(gcloud run services describe "$SERVICE" \
    --project="$PROJECT_ID" \
    --region="$REGION" \
    --format='value(status.url)')

TOKEN=$(gcloud auth print-identity-token)

curl --fail --silent --show-error \
    -H "Authorization: Bearer $TOKEN" \
    "$URL/api/health" |
    jq -e '.status == "healthy"'

echo "Application health verification passed."

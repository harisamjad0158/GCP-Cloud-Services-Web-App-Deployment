#!/usr/bin/env bash
set -Eeuo pipefail

: "${PROJECT_ID:?Set dedicated lab PROJECT_ID}"

echo "WARNING: This deletes the entire GCP project."
echo "Project: $PROJECT_ID"

gcloud projects describe "$PROJECT_ID" \
    --format='table(projectId,name,lifecycleState)'

read -r -p "Type the exact project ID to confirm deletion: " CONFIRM

if [[ "$CONFIRM" != "$PROJECT_ID" ]]; then
    echo "Cleanup cancelled."
    exit 1
fi

gcloud projects delete "$PROJECT_ID"

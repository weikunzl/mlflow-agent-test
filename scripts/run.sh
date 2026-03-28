#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="${IMAGE_NAME:-algo-service}"
IMAGE_TAG="${IMAGE_TAG:-0.1.0}"

APP_ENVIRONMENT="${APP_ENVIRONMENT:-local}"
DEPENDENCY_BASE_URL="${DEPENDENCY_BASE_URL:-http://localhost:8001}"
MODEL_STORE_URL="${MODEL_STORE_URL:-http://localhost:9000}"

docker run --rm -it \
  -p 8080:8080 \
  -e APP_APP_ENV="${APP_ENVIRONMENT}" \
  -e APP_DEPENDENCY_SERVICE_BASE_URL="${DEPENDENCY_BASE_URL}" \
  -e APP_MODEL_STORE_URL="${MODEL_STORE_URL}" \
  "${IMAGE_NAME}:${IMAGE_TAG}"


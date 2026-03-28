#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="${IMAGE_NAME:-algo-service}"
IMAGE_TAG="${IMAGE_TAG:-0.1.0}"

docker build \
  --build-arg PYTHON_VERSION=3.11 \
  --build-arg CUDA_VERSION=12.1.0 \
  --build-arg CUDNN_VERSION=9.1.0 \
  -t "${IMAGE_NAME}:${IMAGE_TAG}" .


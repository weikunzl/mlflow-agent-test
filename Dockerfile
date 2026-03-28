ARG PYTHON_VERSION=3.11
ARG CUDA_VERSION=12.1.0
ARG CUDNN_VERSION=9.1.0

FROM nvcr.io/nvidia/cuda:${CUDA_VERSION}-cudnn9-devel-ubuntu22.04 AS base

ARG PYTHON_VERSION

ENV DEBIAN_FRONTEND=noninteractive \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PYTHONUNBUFFERED=1

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl ca-certificates build-essential git && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh && \
    /root/.local/bin/uv --version

ENV PATH="/root/.local/bin:${PATH}"

COPY pyproject.toml ./pyproject.toml

# Configure internal Nexus index for uv
ENV UV_PYPI_INDEX_URL="http://192.168.11.173/repository/proxy-pypi/"

RUN uv sync --no-dev

COPY src ./src

ENV PYTHONPATH=/app/src

EXPOSE 8080

# Environment selection: local / test / prod
ENV APP_APP_ENV=local

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]


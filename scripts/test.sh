#!/usr/bin/env bash
set -euo pipefail

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required to run tests locally. Install from https://astral.sh/uv/."
  exit 1
fi

uv run pytest


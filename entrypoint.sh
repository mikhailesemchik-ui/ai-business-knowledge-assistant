#!/bin/sh
set -e

# Use Railway's PORT or default to 8000
PORT=${PORT:-8000}

echo "Starting uvicorn on port $PORT"
exec uv run uvicorn app.main:app --host 0.0.0.0 --port $PORT

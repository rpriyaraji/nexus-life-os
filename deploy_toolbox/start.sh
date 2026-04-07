#!/bin/bash
PORT="${PORT:-8080}"
echo "Starting toolbox on port $PORT"
exec /app/toolbox --tools-file /app/tools.yaml --port "$PORT"

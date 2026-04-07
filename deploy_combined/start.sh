#!/bin/bash
set -e
echo "Starting MCP Toolbox on port 5000..."
/app/toolbox --tools-file /app/tools.yaml --port 5000 &
sleep 5
echo "MCP Toolbox started"
echo "Starting ADK web UI on port ${PORT:-8080}..."
cd /app
exec adk web nexus_agent --host=0.0.0.0 --port=${PORT:-8080}

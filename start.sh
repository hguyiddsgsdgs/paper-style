#!/bin/bash
# Startup script for AutoDL deployment

set -e

echo "=========================================="
echo "Paper Style MCP - Starting Service"
echo "=========================================="

# Set working directory
cd /root/paper-style

# Activate virtual environment if exists
if [ -d ".venv" ]; then
    echo "Activating virtual environment..."
    source .venv/bin/activate
fi

# Set environment variables
export HOST=${HOST:-0.0.0.0}
export PORT=${PORT:-6006}
export PYTHONPATH=/root/paper-style/src:$PYTHONPATH

# Create necessary directories
mkdir -p output temp/uploads

echo "Environment:"
echo "  HOST: $HOST"
echo "  PORT: $PORT"
echo "  PYTHONPATH: $PYTHONPATH"
echo ""

# Start the server
echo "Starting HTTP server..."
python3 start.py

#!/bin/bash
# Startup script for production using virtual environment

# 0. Initialize Database
echo "Initializing Database..."
./.venv/bin/python3 -c "from database import init_db; init_db()"

# 1. Start the Telegram Bot in the background
echo "Starting Telegram Bot..."
./.venv/bin/python3 main.py &

# 2. Start the FastAPI Web API with Gunicorn/Uvicorn
echo "Starting Web API..."
./.venv/bin/gunicorn web_api:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:${PORT:-8000}

#!/bin/bash
# Start script for Render deployment

# Ensure we have the necessary binary for Whisper
# Render uses a Debian/Ubuntu-based image, ffmpeg is usually needed
# In Render's build command, we should add: apt-get update && apt-get install -y ffmpeg

# Start the bot in the background
python main.py &

# Start the Web API using Gunicorn on the port provided by Render
gunicorn web_api:app -w 2 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:${PORT:-8000}

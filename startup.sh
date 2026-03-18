#!/bin/bash
# Azure App Service startup command
# Deployed structure is FLAT: all backend + frontend files at /home/site/wwwroot/
cd /home/site/wwwroot

# Oryx handles pip install during build, but fall back just in case
if [ -f requirements.txt ]; then
    pip install -q --no-cache-dir -r requirements.txt 2>/dev/null
fi

gunicorn main:app --workers 1 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:${PORT:-8000} --timeout 120

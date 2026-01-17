#!/bin/bash
cd /home/developer/vivek/AI_AGENT/backend
python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload

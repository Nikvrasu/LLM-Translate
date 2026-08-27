#!/bin/bash
# filepath: d:\Uni\IUI\group-d\project-two\start.sh

# Start FastAPI backend
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload&

# Start Streamlit frontend
streamlit run frontend/frontend.py&

ollama serve

# Wait for background processes
wait
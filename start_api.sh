#!/bin/bash

# Start script for Nepal Tourism RAG Guide

echo "🏔️ Starting Nepal Tourism RAG Guide..."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found. Using default configuration."
fi

# Start the API server
echo "Starting API server on http://localhost:8000..."
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

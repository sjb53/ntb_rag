#!/bin/bash

echo "🚀 Starting Nepal Tourism RAG Guide..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
mkdir -p data/chroma_db
mkdir -p logs
mkdir -p src/frontend/assets

# Copy environment file
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env file with your API keys"
fi

# Run the application
echo "Starting Nepal Tourism RAG Guide..."
echo "1. API Server: http://localhost:8000"
echo "2. Frontend: http://localhost:8501"
echo "3. API Docs: http://localhost:8000/docs"

# Run in separate terminals or use tmux
echo "Starting API server..."
python src/main.py &

echo "Starting frontend..."
cd src/frontend && streamlit run app.py &

echo "✅ Application started successfully!"
echo "Press Ctrl+C to stop all services"
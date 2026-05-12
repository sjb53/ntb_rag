#!/bin/bash

# Nepal Tourism RAG Guide - Startup Script
# This script sets up and runs the complete application

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_header() {
    echo -e "${GREEN}"
    echo "╔════════════════════════════════════════════════════════╗"
    echo "║                                                        ║"
    echo "║        🏔️  Nepal Tourism RAG Guide  🏔️                ║"
    echo "║                                                        ║"
    echo "╚════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# Function to check if a port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        return 0  # Port is in use
    else
        return 1  # Port is free
    fi
}

# Function to kill process on port
kill_port() {
    print_info "Stopping process on port $1..."
    lsof -ti:$1 | xargs kill -9 2>/dev/null || true
    sleep 1
}

# Cleanup function
cleanup() {
    print_info "Shutting down services..."
    kill_port 8000
    kill_port 8501
    print_success "Services stopped"
    exit 0
}

# Set up trap for cleanup
trap cleanup SIGINT SIGTERM

# Main script starts here
print_header

# 1. Check Python version
print_info "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi

python_version=$(python3 --version 2>&1 | awk '{print $2}')
print_success "Python version: $python_version"

# 2. Check/Create virtual environment
if [ ! -d "venv" ]; then
    print_info "Creating virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_success "Virtual environment found"
fi

# 3. Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate

# 4. Install/Update dependencies
print_info "Checking dependencies..."
if ! pip show streamlit > /dev/null 2>&1; then
    print_warning "Dependencies not found. Installing..."
    pip install --upgrade pip -q
    pip install -r requirements.txt -q
    print_success "Dependencies installed"
else
    print_success "Dependencies already installed"
fi

# 5. Create necessary directories
print_info "Creating necessary directories..."
mkdir -p data/chroma_db
mkdir -p logs
mkdir -p src/frontend/assets
print_success "Directories created"

# 6. Check environment file
if [ ! -f ".env" ]; then
    print_warning ".env file not found"
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_info "Created .env from template"
        print_warning "Please edit .env file with your API keys"
    else
        print_warning "No .env.example found. Make sure to create .env with your API keys"
    fi
else
    print_success ".env file found"
fi

# 7. Check API key
if grep -q "your_groq_api_key_here" .env 2>/dev/null || ! grep -q "OPENAI_API_KEY" .env 2>/dev/null; then
    print_warning "API key not configured in .env file"
    print_info "The application will run with limited functionality"
fi

# 8. Run data pipeline
print_info "Running data pipeline..."
if [ -f "data/nepal_tourism_scraped.json" ]; then
    print_success "Data file found. Skipping scraping."
else
    print_info "Scraping data (this may take a few minutes)..."
    python src/data_pipeline/scraper.py
fi

# Check if vector database exists
if [ -d "data/chroma_db" ] && [ "$(ls -A data/chroma_db)" ]; then
    print_success "Vector database found"
else
    print_info "Initializing vector database..."
    python src/data_pipeline/scraper.py
fi

# 9. Check if ports are available
if check_port 8000; then
    print_warning "Port 8000 is already in use"
    read -p "Kill the process and continue? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        kill_port 8000
    else
        print_error "Cannot start API server. Port 8000 is in use."
        exit 1
    fi
fi

if check_port 8501; then
    print_warning "Port 8501 is already in use"
    read -p "Kill the process and continue? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        kill_port 8501
    else
        print_error "Cannot start frontend. Port 8501 is in use."
        exit 1
    fi
fi

# 10. Start the application
print_header
echo -e "${GREEN}🚀 Starting Nepal Tourism RAG Guide...${NC}\n"

print_info "Starting API server on http://localhost:8000"
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload > logs/api.log 2>&1 &
API_PID=$!

# Wait for API to start
sleep 3

# Check if API started successfully
if ! check_port 8000; then
    print_error "Failed to start API server. Check logs/api.log for details."
    cat logs/api.log
    exit 1
fi
print_success "API server started (PID: $API_PID)"

print_info "Starting frontend on http://localhost:8501"
cd src/frontend && streamlit run app.py --server.port 8501 > ../../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ../..

# Wait for frontend to start
sleep 3

# Check if frontend started successfully
if ! check_port 8501; then
    print_error "Failed to start frontend. Check logs/frontend.log for details."
    cat logs/frontend.log
    kill $API_PID
    exit 1
fi
print_success "Frontend started (PID: $FRONTEND_PID)"

# 11. Display success message
echo ""
print_header
echo -e "${GREEN}✅ Application started successfully!${NC}\n"

echo -e "${BLUE}📍 Access Points:${NC}"
echo -e "   🌐 Frontend:        ${GREEN}http://localhost:8501${NC}"
echo -e "   🔌 API Server:      ${GREEN}http://localhost:8000${NC}"
echo -e "   📚 API Docs:        ${GREEN}http://localhost:8000/docs${NC}"
echo -e "   ❤️  Health Check:    ${GREEN}http://localhost:8000/api/v1/health${NC}"
echo ""

echo -e "${BLUE}📝 Logs:${NC}"
echo -e "   API:      logs/api.log"
echo -e "   Frontend: logs/frontend.log"
echo ""

echo -e "${BLUE}🛑 To stop:${NC}"
echo -e "   Press ${YELLOW}Ctrl+C${NC} or run: ${YELLOW}./stop.sh${NC}"
echo ""

echo -e "${YELLOW}⏳ Waiting for services... (Press Ctrl+C to stop)${NC}\n"

# Wait for user interrupt
wait
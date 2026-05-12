#!/bin/bash

# Nepal Tourism RAG Guide - Stop Script
# This script stops all running services

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

echo -e "${YELLOW}"
echo "╔════════════════════════════════════════════════════════╗"
echo "║                                                        ║"
echo "║        🛑 Stopping Nepal Tourism RAG Guide            ║"
echo "║                                                        ║"
echo "╚════════════════════════════════════════════════════════╝"
echo -e "${NC}\n"

# Function to kill process on port
kill_port() {
    local port=$1
    local service=$2
    
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        print_info "Stopping $service on port $port..."
        lsof -ti:$port | xargs kill -9 2>/dev/null || true
        sleep 1
        
        if ! lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 ; then
            print_success "$service stopped"
        else
            print_warning "Failed to stop $service"
        fi
    else
        print_info "$service is not running on port $port"
    fi
}

# Stop API server
kill_port 8000 "API Server"

# Stop frontend
kill_port 8501 "Frontend"

# Kill any remaining uvicorn or streamlit processes
print_info "Cleaning up remaining processes..."
pkill -f "uvicorn src.api.main:app" 2>/dev/null || true
pkill -f "streamlit run app.py" 2>/dev/null || true

echo ""
print_success "All services stopped successfully!"
echo ""

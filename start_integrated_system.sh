#!/bin/bash

# L'Oréal Trend Analysis - Integrated System Startup Script
# This script starts both the backend API server and frontend development server

echo "🚀 Starting L'Oréal Trend Analysis Integrated System..."

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if a port is in use
port_in_use() {
    lsof -i :$1 >/dev/null 2>&1
}

# Check dependencies
echo -e "${BLUE}📋 Checking dependencies...${NC}"

if ! command_exists python3; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi

if ! command_exists npm; then
    echo -e "${RED}❌ Node.js/npm is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Dependencies check passed${NC}"

# Check if ports are available
echo -e "${BLUE}🔍 Checking ports...${NC}"

if port_in_use 5000; then
    echo -e "${YELLOW}⚠️  Port 5000 is already in use. Backend might already be running.${NC}"
fi

if port_in_use 5173; then
    echo -e "${YELLOW}⚠️  Port 5173 is already in use. Frontend might already be running.${NC}"
fi

# Start backend server
echo -e "${BLUE}🔧 Starting Backend API Server...${NC}"
cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d "bin" ]; then
    echo -e "${BLUE}📦 Activating virtual environment...${NC}"
    source bin/activate
fi

# Install backend dependencies if needed
if [ ! -f ".backend_deps_installed" ]; then
    echo -e "${BLUE}📦 Installing backend dependencies...${NC}"
    pip install -r requirements.txt
    touch .backend_deps_installed
fi

# Start backend in background
echo -e "${GREEN}🚀 Starting Flask API server on http://localhost:5000${NC}"
python src/api_server.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start frontend server
echo -e "${BLUE}🎨 Starting Frontend Development Server...${NC}"
cd frontend

# Install frontend dependencies if needed
if [ ! -d "node_modules" ]; then
    echo -e "${BLUE}📦 Installing frontend dependencies...${NC}"
    npm install
fi

# Start frontend in background
echo -e "${GREEN}🚀 Starting Vite dev server on http://localhost:5173${NC}"
npm run dev &
FRONTEND_PID=$!

# Wait a moment for frontend to start
sleep 5

echo ""
echo -e "${GREEN}🎉 L'Oréal Trend Analysis System is now running!${NC}"
echo ""
echo -e "${BLUE}📊 Backend API:${NC} http://localhost:5000"
echo -e "${BLUE}🎨 Frontend App:${NC} http://localhost:5173"
echo ""
echo -e "${BLUE}📋 Available API Endpoints:${NC}"
echo "   • GET  /api/health - System health check"
echo "   • GET  /api/dashboard/business - Business Intelligence data"
echo "   • GET  /api/dashboard/creator - Creator dashboard data"
echo "   • GET  /api/trends/summary - Trends summary"
echo "   • POST /api/refresh - Refresh all data"
echo "   • POST /api/demo/populate - Populate demo data"
echo ""
echo -e "${YELLOW}💡 Pro Tips:${NC}"
echo "   • Use Ctrl+C to stop both servers"
echo "   • Visit http://localhost:5000/api/health to check backend status"
echo "   • The frontend will auto-reload on code changes"
echo "   • Backend data refreshes every 10 minutes automatically"
echo ""
echo -e "${BLUE}🔄 To populate demo data, run:${NC}"
echo "   curl -X POST http://localhost:5000/api/demo/populate"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}🛑 Shutting down servers...${NC}"
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo -e "${GREEN}✅ Servers stopped successfully${NC}"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

# Wait for user to stop
echo -e "${BLUE}Press Ctrl+C to stop both servers${NC}"
wait

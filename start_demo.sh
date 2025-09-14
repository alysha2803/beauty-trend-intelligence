#!/bin/bash

# L'Oréal Trend Analysis - Clean Demo Startup
echo "🚀 Starting L'Oréal Trend Analysis Demo..."

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}🔧 Starting Backend API Server...${NC}"
cd "$(dirname "$0")"

# Start backend in background
python src/simple_api.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

echo -e "${BLUE}🎨 Starting Frontend Development Server...${NC}"
cd frontend

# Start frontend in background
npm run dev &
FRONTEND_PID=$!

# Wait for frontend to start
sleep 5

echo ""
echo -e "${GREEN}🎉 L'Oréal Trend Analysis Demo is now running!${NC}"
echo ""
echo -e "${BLUE}📊 Backend API:${NC} http://localhost:5000"
echo -e "${BLUE}🎨 Frontend App:${NC} http://localhost:8080"
echo ""
echo -e "${YELLOW}✨ Features:${NC}"
echo "   • Real backend data from NLP analysis"
echo "   • Prophet forecasting for trend lifecycle"
echo "   • Interactive React UI with shadcn components"
echo "   • Real hashtags and keywords from 92K+ videos"
echo ""
echo -e "${BLUE}📋 Available API Endpoints:${NC}"
echo "   • GET  /api/health - System health check"
echo "   • GET  /api/dashboard/business - Business Intelligence data"
echo "   • GET  /api/dashboard/creator - Creator dashboard data"
echo "   • GET  /api/forecasts - Prophet forecasting data"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}🛑 Shutting down servers...${NC}"
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo -e "${GREEN}✅ Demo stopped successfully${NC}"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

echo -e "${BLUE}Press Ctrl+C to stop the demo${NC}"
wait

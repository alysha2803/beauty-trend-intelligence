#!/bin/bash

# L'Oréal Trend Analysis System Startup Script
echo "🚀 Starting L'Oréal Trend Analysis System..."
echo "=================================================="

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down L'Oréal Trend Analysis System..."
    echo "Stopping backend..."
    pkill -f simple_api.py
    echo "Stopping frontend..."
    pkill -f vite
    echo "✅ System stopped successfully!"
    exit 0
}

# Set trap to cleanup on Ctrl+C
trap cleanup SIGINT SIGTERM

# Set environment variables
export GEMINI_API_KEY="AIzaSyDcmW-vOi6uE5S2Dfva8MVOy0DaP7Du_Yc"

# Start backend in background
echo "🔧 Starting Backend API Server..."
python src/simple_api.py &
BACKEND_PID=$!

# Wait for backend to start
echo "⏳ Waiting for backend to initialize..."
sleep 5

# Check if backend is running
if curl -s http://localhost:5000/api/health > /dev/null; then
    echo "✅ Backend running at http://localhost:5000"
else
    echo "❌ Backend failed to start"
    exit 1
fi

# Start frontend in background
echo "🎨 Starting Frontend Development Server..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

# Wait for frontend to start
echo "⏳ Waiting for frontend to initialize..."
sleep 8

# Check if frontend is running
if curl -s http://localhost:8080 > /dev/null; then
    echo "✅ Frontend running at http://localhost:8080"
else
    echo "❌ Frontend failed to start"
    kill $BACKEND_PID
    exit 1
fi

echo ""
echo "🎉 L'Oréal Trend Analysis System is now running!"
echo "=================================================="
echo "📊 Backend API: http://localhost:5000"
echo "🎨 Frontend App: http://localhost:8080"
echo ""
echo "🔗 MAIN APPLICATION: http://localhost:8080"
echo ""
echo "📋 Available Features:"
echo "   • Business Analyst Dashboard with AI-powered insights"
echo "   • Click-to-drill trend analysis with comprehensive details"
echo "   • Real Gemini AI integration for business intelligence"
echo "   • Prophet forecasting with trend lifecycle analysis"
echo "   • Creator Hub for campaign management"
echo "   • Push trends to creators with one click"
echo "   • AI script critique for content optimization"
echo ""
echo "💡 Demo Workflow:"
echo "   1. Visit http://localhost:8080"
echo "   2. Click any keyword card for detailed analysis"
echo "   3. Use 'Push to Creator Hub' to send trends to creators"
echo "   4. Switch to Creator Hub to see pushed campaigns"
echo "   5. Join campaigns and upload scripts for AI critique"
echo ""
echo "Press Ctrl+C to stop the system"
echo "=================================================="

# Keep script running and wait for processes
wait $BACKEND_PID $FRONTEND_PID

#!/bin/bash

echo "=========================================="
echo "Starting window-measure app on Replit"
echo "=========================================="

# Install backend dependencies
echo "Installing Python dependencies..."
cd backend
pip install -q -r requirements.txt

# Start backend in background
echo "Starting FastAPI backend on port 8000..."
uvicorn api.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start frontend
echo "Starting frontend on port 5500..."
cd ../web
python -m http.server 5500 &
FRONTEND_PID=$!

echo ""
echo "=========================================="
echo "✅ window-measure is running!"
echo "=========================================="
echo ""
echo "Backend API: http://0.0.0.0:8000"
echo "Frontend:    http://0.0.0.0:5500"
echo ""
echo "Access the app via your Replit URL"
echo "=========================================="

# Keep script running
wait $BACKEND_PID $FRONTEND_PID

#!/bin/bash

echo "Starting Restaurant Agent AI..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if required packages are installed
if ! python3 -c "import streamlit, fastapi, uvicorn" &> /dev/null; then
    echo "Installing required packages..."
    pip3 install -r requirements.txt
fi

# Start the backend server in the background
echo "Starting backend server..."
python3 run.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start the frontend
echo "Starting frontend..."
python3 start_frontend.py

# Cleanup when frontend exits
echo "Shutting down..."
kill $BACKEND_PID 2>/dev/null

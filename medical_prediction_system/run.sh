#!/bin/bash

# Medical Disease Prediction System - Startup Script
# This script starts the backend server

echo "=========================================="
echo "Medical Disease Prediction System"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed."
    echo "Please install Python 3.8 or higher."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip is not installed."
    echo "Please install pip to manage Python packages."
    exit 1
fi

echo "Checking dependencies..."

# Check if Flask is installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo "Installing required Python packages..."
    pip3 install -r requirements.txt
fi

echo ""
echo "Starting backend server..."
echo ""
echo "Once the server starts, open your browser to:"
echo "  → http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "=========================================="
echo ""

# Start the Flask application
cd backend
python3 app.py

#!/bin/bash
# Quick Start Script for News Verification System on macOS/Linux
# Run this to set everything up and start the application

clear
echo ""
echo "=========================================="
echo " News Verification System - Quick Start"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://python.org"
    exit 1
fi

echo "[1/4] Checking Python installation..."
python3 --version
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "[2/4] Creating virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created!"
    echo ""
else
    echo "[2/4] Virtual environment already exists..."
    echo ""
fi

# Activate virtual environment
echo "[3/4] Activating virtual environment..."
source venv/bin/activate
echo ""

# Install requirements
echo "[4/4] Installing dependencies (this may take a few minutes)..."
pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo "Dependencies installed successfully!"
echo ""

# Start the application
echo ""
echo "=========================================="
echo " Starting News Verification System..."
echo "=========================================="
echo ""
echo "Web interface will open at: http://localhost:5000"
echo ""
echo "Press CTRL+C to stop the server"
echo ""

python3 app.py

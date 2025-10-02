#!/bin/bash

# Intelligent Student Selection & Evaluation Platform Startup Script

echo "🎯 Intelligent Student Selection & Evaluation Platform"
echo "=================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+ first."
    exit 1
fi

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ Please run this script from the project root directory"
    exit 1
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p uploads/videos uploads/audio uploads/logs

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. Creating from template..."
    cp env.example .env
    echo "📝 Please edit .env file with your API keys:"
    echo "   nano .env"
    echo ""
fi

# Install requirements if needed
if [ ! -d "venv" ]; then
    echo "🐍 Creating virtual environment..."
    python3 -m venv venv
fi

echo "📦 Activating virtual environment..."
source venv/bin/activate

echo "📦 Installing requirements..."
pip install -r requirements.txt
pip install -r frontend/requirements.txt

echo ""
echo "🎯 Choose what to start:"
echo "1. Backend only (FastAPI on http://localhost:8000)"
echo "2. Frontend only (Flask on http://localhost:3000)"
echo "3. Both (requires two terminals)"
echo "4. Exit"
echo ""

read -p "Enter your choice (1-4): " choice

case $choice in
    1)
        echo "🚀 Starting FastAPI backend..."
        cd backend
        python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
        ;;
    2)
        echo "🚀 Starting Flask frontend..."
        cd frontend
        python app.py
        ;;
    3)
        echo "🚀 Starting both services..."
        echo "📝 Note: You'll need to run this script twice in separate terminals"
        echo "   Terminal 1: Choose option 1 (Backend)"
        echo "   Terminal 2: Choose option 2 (Frontend)"
        echo ""
        echo "🔄 Starting backend first..."
        sleep 2
        cd backend
        python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
        ;;
    4)
        echo "👋 Goodbye!"
        ;;
    *)
        echo "❌ Invalid choice"
        ;;
esac



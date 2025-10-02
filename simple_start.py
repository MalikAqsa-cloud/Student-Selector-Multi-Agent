#!/usr/bin/env python3
"""
Simple startup script for the Student Selection Platform
This script starts both backend and frontend services
"""

import subprocess
import sys
import os
import time
import signal
import threading
from pathlib import Path

def start_backend():
    """Start the FastAPI backend server"""
    print("🚀 Starting Backend Server...")
    os.chdir("backend")
    try:
        subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Backend server stopped")
    except Exception as e:
        print(f"❌ Backend error: {e}")

def start_frontend():
    """Start the Flask frontend server"""
    print("🌐 Starting Frontend Server...")
    os.chdir("frontend")
    try:
        subprocess.run([sys.executable, "app.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Frontend server stopped")
    except Exception as e:
        print(f"❌ Frontend error: {e}")

def main():
    """Main function to start both services"""
    print("=" * 60)
    print("🎯 Intelligent Student Selection & Evaluation Platform")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not os.path.exists("backend") or not os.path.exists("frontend"):
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Create .env file if it doesn't exist
    if not os.path.exists(".env"):
        print("📝 Creating .env file...")
        with open(".env", "w") as f:
            f.write("""# Database
DATABASE_URL=sqlite:///./student_selection.db

# API Keys (Optional - for production use)
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
ASSEMBLYAI_API_KEY=your_assemblyai_api_key_here

# Email Configuration (Optional - for production use)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SENDGRID_API_KEY=your_sendgrid_api_key_here

# Application URLs
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://localhost:5000
""")
        print("✅ .env file created with default values")
    
    print("\n🔧 Starting services...")
    print("📡 Backend will be available at: http://localhost:8000")
    print("🌐 Frontend will be available at: http://localhost:5000")
    print("📚 API docs will be available at: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop all services")
    print("=" * 60)
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Wait a moment for backend to start
    time.sleep(3)
    
    # Start frontend in the main thread
    try:
        start_frontend()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down all services...")
        sys.exit(0)

if __name__ == "__main__":
    main()

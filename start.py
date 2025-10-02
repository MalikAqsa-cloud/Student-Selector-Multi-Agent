#!/usr/bin/env python3
"""
Startup script for the Intelligent Student Selection & Evaluation Platform
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_requirements():
    """Check if required packages are installed"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import flask
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        return False

def create_directories():
    """Create necessary directories"""
    directories = [
        "uploads",
        "uploads/videos", 
        "uploads/audio",
        "uploads/logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def start_backend():
    """Start the FastAPI backend"""
    print("🚀 Starting FastAPI backend...")
    os.chdir("backend")
    try:
        subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"], check=True)
    except KeyboardInterrupt:
        print("🛑 Backend stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Backend failed to start: {e}")

def start_frontend():
    """Start the Flask frontend"""
    print("🚀 Starting Flask frontend...")
    os.chdir("frontend")
    try:
        subprocess.run([sys.executable, "app.py"], check=True)
    except KeyboardInterrupt:
        print("🛑 Frontend stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Frontend failed to start: {e}")

def main():
    """Main startup function"""
    print("🎯 Intelligent Student Selection & Evaluation Platform")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not Path("backend").exists() or not Path("frontend").exists():
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Check for .env file
    if not Path(".env").exists():
        print("⚠️  No .env file found. Please copy env.example to .env and configure it.")
        print("   cp env.example .env")
        print("   nano .env")
    
    print("\n🎯 Choose what to start:")
    print("1. Backend only (FastAPI)")
    print("2. Frontend only (Flask)")
    print("3. Both (requires two terminals)")
    print("4. Exit")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        start_backend()
    elif choice == "2":
        start_frontend()
    elif choice == "3":
        print("🚀 Starting both services...")
        print("📝 Note: You'll need to run this script twice in separate terminals")
        print("   Terminal 1: Choose option 1 (Backend)")
        print("   Terminal 2: Choose option 2 (Frontend)")
        print("\n🔄 Starting backend first...")
        time.sleep(2)
        start_backend()
    elif choice == "4":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()



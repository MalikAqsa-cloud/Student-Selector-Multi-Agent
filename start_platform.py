#!/usr/bin/env python3
"""
Complete Startup Script for Intelligent Student Selection & Evaluation Platform
"""

import os
import sys
import subprocess
import time
import signal
from pathlib import Path

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_banner():
    """Print the project banner"""
    print(f"{Colors.CYAN}{Colors.BOLD}")
    print("=" * 70)
    print("🎯 INTELLIGENT STUDENT SELECTION & EVALUATION PLATFORM")
    print("=" * 70)
    print(f"{Colors.END}")
    print(f"{Colors.WHITE}Multi-Agent System with CrewAI + FastAPI + Flask{Colors.END}")
    print(f"{Colors.YELLOW}No Docker Required - Runs Directly on Your System{Colors.END}")
    print()

def check_requirements():
    """Check if all requirements are met"""
    print(f"{Colors.BLUE}🔍 Checking system requirements...{Colors.END}")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print(f"{Colors.RED}❌ Python 3.8+ required. Current: {sys.version}{Colors.END}")
        return False
    
    print(f"{Colors.GREEN}✅ Python {sys.version.split()[0]} detected{Colors.END}")
    
    # Check if we're in the right directory
    if not Path("backend").exists() or not Path("frontend").exists():
        print(f"{Colors.RED}❌ Please run this script from the project root directory{Colors.END}")
        return False
    
    print(f"{Colors.GREEN}✅ Project structure detected{Colors.END}")
    
    # Check virtual environment
    if not Path("venv").exists():
        print(f"{Colors.YELLOW}⚠️  Virtual environment not found. Creating one...{Colors.END}")
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print(f"{Colors.GREEN}✅ Virtual environment created{Colors.END}")
    
    return True

def install_dependencies():
    """Install required dependencies"""
    print(f"{Colors.BLUE}📦 Installing dependencies...{Colors.END}")
    
    try:
        # Install backend dependencies
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], check=True, capture_output=True)
        print(f"{Colors.GREEN}✅ Backend dependencies installed{Colors.END}")
        
        # Install Flask dependencies
        subprocess.run([
            sys.executable, "-m", "pip", "install", "flask", "flask-wtf", "wtforms"
        ], check=True, capture_output=True)
        print(f"{Colors.GREEN}✅ Frontend dependencies installed{Colors.END}")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"{Colors.RED}❌ Error installing dependencies: {e}{Colors.END}")
        return False

def create_directories():
    """Create necessary directories"""
    print(f"{Colors.BLUE}📁 Creating directories...{Colors.END}")
    
    directories = [
        "uploads",
        "uploads/videos", 
        "uploads/audio",
        "uploads/logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print(f"{Colors.GREEN}✅ Directories created{Colors.END}")

def setup_environment():
    """Setup environment file"""
    print(f"{Colors.BLUE}⚙️  Setting up environment...{Colors.END}")
    
    if not Path(".env").exists():
        if Path("env.example").exists():
            subprocess.run(["cp", "env.example", ".env"], check=True)
            print(f"{Colors.GREEN}✅ Environment file created from template{Colors.END}")
            print(f"{Colors.YELLOW}📝 Please edit .env file with your API keys{Colors.END}")
        else:
            print(f"{Colors.YELLOW}⚠️  No env.example found. Creating basic .env{Colors.END}")
            with open(".env", "w") as f:
                f.write("""# Database
DATABASE_URL=sqlite:///./student_selection_platform.db

# AI APIs (at least one required)
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
ASSEMBLYAI_API_KEY=your_assemblyai_api_key_here

# Email Configuration (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
FROM_EMAIL=noreply@yourdomain.com

# Application
SECRET_KEY=your_secret_key_here
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
""")
            print(f"{Colors.GREEN}✅ Basic environment file created{Colors.END}")
    else:
        print(f"{Colors.GREEN}✅ Environment file already exists{Colors.END}")

def test_imports():
    """Test if all modules can be imported"""
    print(f"{Colors.BLUE}🧪 Testing imports...{Colors.END}")
    
    try:
        # Test backend
        sys.path.append('backend')
        from main import app
        print(f"{Colors.GREEN}✅ Backend imports successful{Colors.END}")
        
        # Test agents
        sys.path.append('agents')
        from multitool_agent import IntelligentStudentSelectionAgent
        print(f"{Colors.GREEN}✅ Agent imports successful{Colors.END}")
        
        # Test frontend
        sys.path.append('frontend')
        import app as flask_app
        print(f"{Colors.GREEN}✅ Frontend imports successful{Colors.END}")
        
        return True
    except ImportError as e:
        print(f"{Colors.RED}❌ Import error: {e}{Colors.END}")
        return False

def start_backend():
    """Start the FastAPI backend"""
    print(f"{Colors.BLUE}🚀 Starting FastAPI backend on http://localhost:8000{Colors.END}")
    print(f"{Colors.CYAN}📚 API Documentation: http://localhost:8000/docs{Colors.END}")
    
    try:
        os.chdir("backend")
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", "main:app", 
            "--host", "0.0.0.0", "--port", "8000", "--reload"
        ])
        return process
    except Exception as e:
        print(f"{Colors.RED}❌ Error starting backend: {e}{Colors.END}")
        return None

def start_frontend():
    """Start the Flask frontend"""
    print(f"{Colors.BLUE}🚀 Starting Flask frontend on http://localhost:3000{Colors.END}")
    
    try:
        os.chdir("frontend")
        process = subprocess.Popen([sys.executable, "app.py"])
        return process
    except Exception as e:
        print(f"{Colors.RED}❌ Error starting frontend: {e}{Colors.END}")
        return None

def main():
    """Main startup function"""
    print_banner()
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print(f"{Colors.YELLOW}⚠️  Some dependencies failed to install, but continuing...{Colors.END}")
    
    # Create directories
    create_directories()
    
    # Setup environment
    setup_environment()
    
    # Test imports
    if not test_imports():
        print(f"{Colors.RED}❌ Import tests failed. Please check the errors above.{Colors.END}")
        sys.exit(1)
    
    print(f"{Colors.GREEN}🎉 All checks passed! Ready to start the platform.{Colors.END}")
    print()
    
    # Choose what to start
    print(f"{Colors.CYAN}Choose what to start:{Colors.END}")
    print("1. Backend only (FastAPI)")
    print("2. Frontend only (Flask)")
    print("3. Both (requires two terminals)")
    print("4. Exit")
    print()
    
    choice = input(f"{Colors.WHITE}Enter your choice (1-4): {Colors.END}").strip()
    
    processes = []
    
    try:
        if choice == "1":
            process = start_backend()
            if process:
                processes.append(process)
                print(f"{Colors.GREEN}✅ Backend started! Press Ctrl+C to stop.{Colors.END}")
                process.wait()
        
        elif choice == "2":
            process = start_frontend()
            if process:
                processes.append(process)
                print(f"{Colors.GREEN}✅ Frontend started! Press Ctrl+C to stop.{Colors.END}")
                process.wait()
        
        elif choice == "3":
            print(f"{Colors.YELLOW}📝 Starting both services...{Colors.END}")
            print(f"{Colors.YELLOW}💡 Tip: Run this script twice in separate terminals for both services{Colors.END}")
            print()
            
            # Start backend first
            backend_process = start_backend()
            if backend_process:
                processes.append(backend_process)
                print(f"{Colors.GREEN}✅ Backend started!{Colors.END}")
                
                # Wait a moment then start frontend
                time.sleep(2)
                frontend_process = start_frontend()
                if frontend_process:
                    processes.append(frontend_process)
                    print(f"{Colors.GREEN}✅ Frontend started!{Colors.END}")
                    print(f"{Colors.GREEN}🎉 Both services running! Press Ctrl+C to stop all.{Colors.END}")
                    
                    # Wait for both processes
                    try:
                        while True:
                            time.sleep(1)
                    except KeyboardInterrupt:
                        print(f"\n{Colors.YELLOW}🛑 Stopping all services...{Colors.END}")
                        for p in processes:
                            p.terminate()
                        print(f"{Colors.GREEN}✅ All services stopped.{Colors.END}")
        
        elif choice == "4":
            print(f"{Colors.CYAN}👋 Goodbye!{Colors.END}")
        
        else:
            print(f"{Colors.RED}❌ Invalid choice{Colors.END}")
    
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}🛑 Stopping services...{Colors.END}")
        for p in processes:
            p.terminate()
        print(f"{Colors.GREEN}✅ Services stopped.{Colors.END}")

if __name__ == "__main__":
    main()





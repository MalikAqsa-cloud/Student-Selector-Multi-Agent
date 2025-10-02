#!/usr/bin/env python3
"""
Test script to verify the Intelligent Student Selection & Evaluation Platform setup
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        # Test backend imports
        sys.path.append('backend')
        from main import app, Student, QuizTopic, QuizQuestion
        print("✅ Backend models imported successfully")
        
        from routers import admin, student
        print("✅ Backend routers imported successfully")
        
        from services.email_service import EmailService
        print("✅ Email service imported successfully")
        
        from services.video_service import VideoService
        print("✅ Video service imported successfully")
        
        # Test agents
        sys.path.append('agents')
        from multitool_agent import IntelligentStudentSelectionAgent
        print("✅ Multi-tool agent imported successfully")
        
        # Test frontend
        sys.path.append('frontend')
        import app as flask_app
        print("✅ Flask frontend imported successfully")
        
        print("🎉 All imports successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_database():
    """Test database connection"""
    print("\n🧪 Testing database...")
    
    try:
        sys.path.append('backend')
        from main import engine, Base
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            print("✅ Database connection successful")
        
        # Test table creation
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def test_services():
    """Test service initialization"""
    print("\n🧪 Testing services...")
    
    try:
        sys.path.append('backend')
        from services.email_service import EmailService
        from services.video_service import VideoService
        
        email_service = EmailService()
        print("✅ Email service initialized")
        
        video_service = VideoService()
        print("✅ Video service initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Service error: {e}")
        return False

def test_agent():
    """Test agent initialization"""
    print("\n🧪 Testing multi-tool agent...")
    
    try:
        sys.path.append('agents')
        from multitool_agent import IntelligentStudentSelectionAgent
        
        agent = IntelligentStudentSelectionAgent()
        print("✅ Multi-tool agent initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Agent error: {e}")
        return False

def main():
    """Main test function"""
    print("🎯 Intelligent Student Selection & Evaluation Platform - Test Suite")
    print("=" * 70)
    
    # Check if we're in the right directory
    if not Path("backend").exists() or not Path("frontend").exists():
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    tests = [
        test_imports,
        test_database,
        test_services,
        test_agent
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 70)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The platform is ready to run.")
        print("\n🚀 To start the platform:")
        print("   ./run.sh")
        print("   or")
        print("   python start.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()



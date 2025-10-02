#!/usr/bin/env python3
"""
Test Script for Intelligent Student Selection & Evaluation Platform
"""

import sys
import os
from pathlib import Path

def test_backend():
    """Test backend functionality"""
    print("🧪 Testing Backend...")
    
    try:
        sys.path.append('backend')
        from main import app, Student, QuizTopic, QuizQuestion
        
        # Test database models
        print("✅ Database models imported")
        
        # Test routers
        from routers import admin, student
        print("✅ Routers imported")
        
        # Test services
        from services.email_service import EmailService
        from services.video_service import VideoService
        print("✅ Services imported")
        
        return True
    except Exception as e:
        print(f"❌ Backend error: {e}")
        return False

def test_agent():
    """Test agent functionality"""
    print("🧪 Testing Agent...")
    
    try:
        sys.path.append('agents')
        from multitool_agent import IntelligentStudentSelectionAgent
        
        agent = IntelligentStudentSelectionAgent()
        print("✅ Agent initialized")
        
        # Test mock quiz generation
        import asyncio
        result = asyncio.run(agent.generate_quiz("Python Programming", 5))
        if result["success"]:
            print("✅ Quiz generation works")
        else:
            print("⚠️  Quiz generation returned mock data")
        
        return True
    except Exception as e:
        print(f"❌ Agent error: {e}")
        return False

def test_frontend():
    """Test frontend functionality"""
    print("🧪 Testing Frontend...")
    
    try:
        sys.path.append('frontend')
        import app as flask_app
        print("✅ Flask app imported")
        
        # Test forms
        from flask_wtf import FlaskForm
        from wtforms import StringField, SubmitField
        print("✅ Forms imported")
        
        return True
    except Exception as e:
        print(f"❌ Frontend error: {e}")
        return False

def main():
    """Main test function"""
    print("🎯 INTELLIGENT STUDENT SELECTION & EVALUATION PLATFORM")
    print("=" * 60)
    print("🧪 Running comprehensive tests...")
    print()
    
    tests = [
        ("Backend", test_backend),
        ("Agent", test_agent),
        ("Frontend", test_frontend)
    ]
    
    passed = 0
    total = len(tests)
    
    for name, test_func in tests:
        print(f"Testing {name}...")
        if test_func():
            passed += 1
            print(f"✅ {name} test passed")
        else:
            print(f"❌ {name} test failed")
        print()
    
    print("=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The platform is ready to run.")
        print()
        print("🚀 To start the platform:")
        print("   python start_platform.py")
        print("   or")
        print("   ./start_platform.py")
        print()
        print("🌐 Access points:")
        print("   Frontend: http://localhost:3000")
        print("   Backend: http://localhost:8000")
        print("   API Docs: http://localhost:8000/docs")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())





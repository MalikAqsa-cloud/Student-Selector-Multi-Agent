#!/usr/bin/env python3
"""
Simplified Frontend for Student Selection Platform
This version works without complex dependencies
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import requests
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Backend API URL
BACKEND_URL = "http://localhost:8000"

def make_api_request(method, endpoint, data=None):
    """Make API request to backend"""
    try:
        url = f"{BACKEND_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PUT":
            response = requests.put(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        return response
    except requests.exceptions.ConnectionError:
        flash("Backend server is not running. Please start the backend first.", "error")
        return None
    except Exception as e:
        flash(f"API request failed: {str(e)}", "error")
        return None

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/admin')
def admin_dashboard():
    """Admin dashboard"""
    # Get students
    students_response = make_api_request('GET', '/api/v1/students')
    students = students_response.json() if students_response and students_response.status_code == 200 else []
    
    # Get quiz topics
    topics_response = make_api_request('GET', '/api/v1/quiz-topics')
    topics = topics_response.json() if topics_response and topics_response.status_code == 200 else []
    
    # Get leaderboard
    leaderboard_response = make_api_request('GET', '/api/v1/leaderboard')
    leaderboard = leaderboard_response.json() if leaderboard_response and leaderboard_response.status_code == 200 else []
    
    # Get selected students
    selected_response = make_api_request('GET', '/api/v1/selected-students')
    selected_students = selected_response.json() if selected_response and selected_response.status_code == 200 else []
    
    return render_template('admin_dashboard.html', 
                         students=students, 
                         topics=topics, 
                         leaderboard=leaderboard,
                         selected_students=selected_students)

@app.route('/admin/register-student', methods=['POST'])
def register_student():
    """Register a new student"""
    data = {
        'name': request.form['name'],
        'email': request.form['email'],
        'phone': request.form.get('phone', '')
    }
    
    response = make_api_request('POST', '/api/v1/students', data)
    if response and response.status_code == 200:
        flash('Student registered successfully!', 'success')
    else:
        flash('Failed to register student', 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/create-topic', methods=['POST'])
def create_topic():
    """Create a new quiz topic"""
    data = {'topic': request.form['topic']}
    
    response = make_api_request('POST', '/api/v1/quiz-topics', data)
    if response and response.status_code == 200:
        flash('Quiz topic created successfully!', 'success')
    else:
        flash('Failed to create quiz topic', 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/generate-quiz/<int:topic_id>')
def generate_quiz(topic_id):
    """Generate quiz questions for a topic (simplified version)"""
    # This is a simplified version - in production, you'd use AI to generate questions
    sample_questions = [
        {
            "question": "What is the capital of France?",
            "option_a": "London",
            "option_b": "Paris",
            "option_c": "Berlin",
            "option_d": "Madrid",
            "correct_answer": "B"
        },
        {
            "question": "Which planet is closest to the Sun?",
            "option_a": "Venus",
            "option_b": "Mercury",
            "option_c": "Earth",
            "option_d": "Mars",
            "correct_answer": "B"
        },
        {
            "question": "What is 2 + 2?",
            "option_a": "3",
            "option_b": "4",
            "option_c": "5",
            "option_d": "6",
            "correct_answer": "B"
        }
    ]
    
    for q in sample_questions:
        q['topic_id'] = topic_id
        response = make_api_request('POST', '/api/v1/quiz-questions', q)
    
    flash('Quiz questions generated successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/student/<int:student_id>')
def student_dashboard(student_id):
    """Student dashboard"""
    # Get student info
    student_response = make_api_request('GET', f'/api/v1/students/{student_id}')
    if not student_response or student_response.status_code != 200:
        flash('Student not found', 'error')
        return redirect(url_for('index'))
    
    student = student_response.json()
    
    # Get quiz topics
    topics_response = make_api_request('GET', '/api/v1/quiz-topics')
    topics = topics_response.json() if topics_response and topics_response.status_code == 200 else []
    
    return render_template('student_dashboard.html', student=student, topics=topics)

@app.route('/student/<int:student_id>/quiz/<int:topic_id>')
def take_quiz(student_id, topic_id):
    """Take quiz page"""
    # Get student info
    student_response = make_api_request('GET', f'/api/v1/students/{student_id}')
    if not student_response or student_response.status_code != 200:
        flash('Student not found', 'error')
        return redirect(url_for('index'))
    
    student = student_response.json()
    
    # Get quiz questions
    questions_response = make_api_request('GET', f'/api/v1/quiz-questions/{topic_id}')
    questions = questions_response.json() if questions_response and questions_response.status_code == 200 else []
    
    return render_template('quiz.html', student=student, questions=questions)

@app.route('/student/<int:student_id>/submit-quiz', methods=['POST'])
def submit_quiz(student_id):
    """Submit quiz answers"""
    answers = {}
    for key, value in request.form.items():
        if key.startswith('question_'):
            question_id = int(key.split('_')[1])
            answers[question_id] = value
    
    data = {
        'student_id': student_id,
        'answers': answers
    }
    
    response = make_api_request('POST', '/api/v1/submit-quiz', data)
    if response and response.status_code == 200:
        result = response.json()
        flash(f'Quiz submitted! Score: {result["score"]:.1f}%', 'success')
        if result['is_selected']:
            flash('Congratulations! You have been selected for the next round.', 'success')
    else:
        flash('Failed to submit quiz', 'error')
    
    return redirect(url_for('student_dashboard', student_id=student_id))

@app.route('/student/<int:student_id>/submit-video', methods=['POST'])
def submit_video(student_id):
    """Submit video"""
    response = make_api_request('POST', f'/api/v1/submit-video/{student_id}')
    if response and response.status_code == 200:
        flash('Video submission recorded!', 'success')
    else:
        flash('Failed to record video submission', 'error')
    
    return redirect(url_for('student_dashboard', student_id=student_id))

@app.route('/student/<int:student_id>/schedule-interview', methods=['POST'])
def schedule_interview(student_id):
    """Schedule interview"""
    response = make_api_request('POST', f'/api/v1/schedule-interview/{student_id}')
    if response and response.status_code == 200:
        flash('Interview scheduled!', 'success')
    else:
        flash('Failed to schedule interview', 'error')
    
    return redirect(url_for('student_dashboard', student_id=student_id))

if __name__ == '__main__':
    print("🌐 Starting Student Selection Platform Frontend...")
    print("🌐 Frontend will be available at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, FileField, RadioField, IntegerField
from wtforms.validators import DataRequired, Email, Length
import requests
import os
from datetime import datetime
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')

# Backend API URL
BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8000')

# Forms
class StudentRegistrationForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)])
    submit = SubmitField('Register')

class QuizTopicForm(FlaskForm):
    topic_name = StringField('Topic Name', validators=[DataRequired(), Length(min=2, max=100)])
    description = TextAreaField('Description', validators=[DataRequired(), Length(min=10, max=500)])
    submit = SubmitField('Create Topic')

class VideoUploadForm(FlaskForm):
    video = FileField('Video File (MP4)', validators=[DataRequired()])
    submit = SubmitField('Upload Video')

# Helper functions
def make_api_request(method, endpoint, data=None, files=None):
    """Make API request to backend"""
    try:
        url = f"{BACKEND_URL}{endpoint}"
        
        if method == 'GET':
            response = requests.get(url)
        elif method == 'POST':
            if files:
                response = requests.post(url, data=data, files=files)
            else:
                response = requests.post(url, json=data)
        elif method == 'PUT':
            response = requests.put(url, json=data)
        elif method == 'DELETE':
            response = requests.delete(url)
        
        return response
    except requests.exceptions.RequestException as e:
        print(f"API request error: {e}")
        return None

# Routes
@app.route('/')
def index():
    """Home page with student registration"""
    form = StudentRegistrationForm()
    return render_template('index.html', form=form)

@app.route('/register', methods=['POST'])
def register_student():
    """Register a new student"""
    form = StudentRegistrationForm()
    
    if form.validate_on_submit():
        data = {
            'name': form.name.data,
            'email': form.email.data,
            'phone': form.phone.data
        }
        
        response = make_api_request('POST', '/api/v1/register-student', data)
        
        if response and response.status_code == 200:
            result = response.json()
            flash(f'Registration successful! Your Student ID is: {result["student_id"]}', 'success')
            return redirect(url_for('student_dashboard', student_id=result['student_id']))
        else:
            error_msg = "Registration failed. Please try again."
            if response:
                error_data = response.json()
                error_msg = error_data.get('detail', error_msg)
            flash(error_msg, 'error')
    
    return render_template('index.html', form=form)

@app.route('/student/<int:student_id>')
def student_dashboard(student_id):
    """Student dashboard"""
    # Get student status
    response = make_api_request('GET', f'/api/v1/student/{student_id}/status')
    
    if not response or response.status_code != 200:
        flash('Student not found', 'error')
        return redirect(url_for('index'))
    
    student_data = response.json()
    
    # Get available quiz topics
    topics_response = make_api_request('GET', '/api/v1/quiz-topics')
    topics = []
    if topics_response and topics_response.status_code == 200:
        topics = topics_response.json().get('topics', [])
    
    return render_template('student_dashboard.html', 
                         student=student_data, 
                         topics=topics)

@app.route('/student/<int:student_id>/quiz/<int:topic_id>')
def take_quiz(student_id, topic_id):
    """Take quiz page"""
    # Get quiz questions
    response = make_api_request('GET', f'/api/v1/student/{student_id}/quiz/{topic_id}')
    
    if not response or response.status_code != 200:
        flash('Quiz not found or already completed', 'error')
        return redirect(url_for('student_dashboard', student_id=student_id))
    
    quiz_data = response.json()
    return render_template('quiz.html', 
                         student_id=student_id, 
                         topic_id=topic_id,
                         questions=quiz_data['questions'])

@app.route('/student/<int:student_id>/submit-quiz', methods=['POST'])
def submit_quiz(student_id):
    """Submit quiz answers"""
    topic_id = request.form.get('topic_id')
    answers = []
    
    # Collect answers from form
    for key, value in request.form.items():
        if key.startswith('question_'):
            answers.append(int(value))
    
    data = {
        'answers': answers
    }
    
    response = make_api_request('POST', f'/api/v1/student/{student_id}/submit-quiz', data)
    
    if response and response.status_code == 200:
        result = response.json()
        flash(f'Quiz submitted successfully! Your score: {result["score"]}%', 'success')
        return redirect(url_for('student_dashboard', student_id=student_id))
    else:
        error_msg = "Quiz submission failed. Please try again."
        if response:
            error_data = response.json()
            error_msg = error_data.get('detail', error_msg)
        flash(error_msg, 'error')
        return redirect(url_for('student_dashboard', student_id=student_id))

@app.route('/student/<int:student_id>/upload-video', methods=['GET', 'POST'])
def upload_video(student_id):
    """Video upload page"""
    form = VideoUploadForm()
    
    if form.validate_on_submit():
        video_file = form.video.data
        
        # Check file type
        if not video_file.filename.lower().endswith('.mp4'):
            flash('Only MP4 files are allowed', 'error')
            return render_template('upload_video.html', form=form, student_id=student_id)
        
        files = {'video': (video_file.filename, video_file.stream, video_file.content_type)}
        data = {'student_id': student_id}
        
        response = make_api_request('POST', f'/api/v1/student/{student_id}/upload-video', data, files)
        
        if response and response.status_code == 200:
            result = response.json()
            flash('Video uploaded successfully! Processing will begin shortly.', 'success')
            return redirect(url_for('student_dashboard', student_id=student_id))
        else:
            error_msg = "Video upload failed. Please try again."
            if response:
                error_data = response.json()
                error_msg = error_data.get('detail', error_msg)
            flash(error_msg, 'error')
    
    return render_template('upload_video.html', form=form, student_id=student_id)

@app.route('/student/<int:student_id>/transcript')
def view_transcript(student_id):
    """View transcript page"""
    response = make_api_request('GET', f'/api/v1/student/{student_id}/transcript')
    
    if not response or response.status_code != 200:
        flash('Transcript not yet generated', 'error')
        return redirect(url_for('student_dashboard', student_id=student_id))
    
    transcript_data = response.json()
    return render_template('transcript.html', 
                         student_id=student_id,
                         transcript=transcript_data['transcript'],
                         summary=transcript_data['summary'])

@app.route('/admin')
def admin_dashboard():
    """Admin dashboard"""
    # Get all data
    students_response = make_api_request('GET', '/api/v1/students')
    topics_response = make_api_request('GET', '/api/v1/quiz-topics')
    leaderboard_response = make_api_request('GET', '/api/v1/leaderboard')
    
    students = []
    topics = []
    leaderboard = []
    
    if students_response and students_response.status_code == 200:
        students = students_response.json().get('students', [])
    
    if topics_response and topics_response.status_code == 200:
        topics = topics_response.json().get('topics', [])
    
    if leaderboard_response and leaderboard_response.status_code == 200:
        leaderboard = leaderboard_response.json().get('leaderboard', [])
    
    # Calculate stats
    stats = {
        'total_students': len(students),
        'completed_quiz': len([s for s in students if s['quiz_completed']]),
        'selected_students': len([s for s in students if s['is_selected']]),
        'video_submitted': len([s for s in students if s['video_submitted']]),
        'transcript_generated': len([s for s in students if s['transcript_generated']])
    }
    
    return render_template('admin_dashboard.html', 
                         students=students,
                         topics=topics,
                         leaderboard=leaderboard,
                         stats=stats)

@app.route('/admin/create-topic', methods=['GET', 'POST'])
def create_topic():
    """Create quiz topic"""
    form = QuizTopicForm()
    
    if form.validate_on_submit():
        data = {
            'topic_name': form.topic_name.data,
            'description': form.description.data
        }
        
        response = make_api_request('POST', '/api/v1/create-quiz-topic', data)
        
        if response and response.status_code == 200:
            flash('Quiz topic created successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            error_msg = "Failed to create topic. Please try again."
            if response:
                error_data = response.json()
                error_msg = error_data.get('detail', error_msg)
            flash(error_msg, 'error')
    
    return render_template('create_topic.html', form=form)

@app.route('/admin/generate-quiz/<int:topic_id>', methods=['POST'])
def generate_quiz(topic_id):
    """Generate quiz for topic"""
    response = make_api_request('POST', f'/api/v1/generate-quiz/{topic_id}')
    
    if response and response.status_code == 200:
        flash('Quiz generated successfully!', 'success')
    else:
        error_msg = "Failed to generate quiz. Please try again."
        if response:
            error_data = response.json()
            error_msg = error_data.get('detail', error_msg)
        flash(error_msg, 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/run-selection', methods=['POST'])
def run_selection():
    """Run student selection process"""
    response = make_api_request('POST', '/api/v1/run-selection')
    
    if response and response.status_code == 200:
        result = response.json()
        flash(f'Selection completed! {result["selected_count"]} students selected.', 'success')
    else:
        error_msg = "Selection failed. Please try again."
        if response:
            error_data = response.json()
            error_msg = error_data.get('detail', error_msg)
        flash(error_msg, 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/quiz/<int:topic_id>/questions')
def view_quiz_questions(topic_id):
    """View quiz questions"""
    response = make_api_request('GET', f'/api/v1/quiz/{topic_id}/questions')
    
    if not response or response.status_code != 200:
        flash('Quiz questions not found', 'error')
        return redirect(url_for('admin_dashboard'))
    
    quiz_data = response.json()
    return render_template('quiz_questions.html', 
                         topic_id=topic_id,
                         questions=quiz_data['questions'])

@app.route('/admin/export-students')
def export_students():
    """Export students data to CSV"""
    response = make_api_request('GET', '/api/v1/export-students-csv')
    
    if response and response.status_code == 200:
        from flask import Response
        return Response(
            response.content,
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=students_export.csv'}
        )
    else:
        flash('Export failed', 'error')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/export-leaderboard')
def export_leaderboard():
    """Export leaderboard data to CSV"""
    response = make_api_request('GET', '/api/v1/export-leaderboard-csv')
    
    if response and response.status_code == 200:
        from flask import Response
        return Response(
            response.content,
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=leaderboard_export.csv'}
        )
    else:
        flash('Export failed', 'error')
        return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=3000)

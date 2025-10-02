#!/usr/bin/env python3
"""
Simplified Backend for Student Selection Platform
This version works without complex dependencies like CrewAI
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Text, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database setup
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./student_selection.db")
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    phone = Column(String(20))
    registration_date = Column(DateTime, default=datetime.utcnow)
    quiz_score = Column(Float, default=0.0)
    is_selected = Column(Boolean, default=False)
    video_submitted = Column(Boolean, default=False)
    transcript = Column(Text)
    interview_scheduled = Column(Boolean, default=False)

class QuizTopic(Base):
    __tablename__ = "quiz_topics"
    
    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(200), nullable=False)
    created_date = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, nullable=False)
    question = Column(Text, nullable=False)
    option_a = Column(String(200), nullable=False)
    option_b = Column(String(200), nullable=False)
    option_c = Column(String(200), nullable=False)
    option_d = Column(String(200), nullable=False)
    correct_answer = Column(String(1), nullable=False)  # 'A', 'B', 'C', or 'D'

class QuizAnswer(Base):
    __tablename__ = "quiz_answers"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, nullable=False)
    question_id = Column(Integer, nullable=False)
    answer = Column(String(1), nullable=False)
    is_correct = Column(Boolean, default=False)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic models
class StudentCreate(BaseModel):
    name: str
    email: str
    phone: str = None

class StudentResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    quiz_score: float
    is_selected: bool
    video_submitted: bool
    interview_scheduled: bool

class QuizTopicCreate(BaseModel):
    topic: str

class QuizQuestionCreate(BaseModel):
    topic_id: int
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str

class QuizSubmission(BaseModel):
    student_id: int
    answers: dict  # {question_id: answer}

# FastAPI app
app = FastAPI(title="Student Selection Platform", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5000", "http://127.0.0.1:5000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Routes
@app.get("/")
async def root():
    return {"message": "Student Selection Platform API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# Student routes
@app.post("/api/v1/students", response_model=StudentResponse)
async def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    """Register a new student"""
    # Check if email already exists
    existing_student = db.query(Student).filter(Student.email == student.email).first()
    if existing_student:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_student = Student(
        name=student.name,
        email=student.email,
        phone=student.phone
    )
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

@app.get("/api/v1/students", response_model=list[StudentResponse])
async def get_students(db: Session = Depends(get_db)):
    """Get all students"""
    return db.query(Student).all()

@app.get("/api/v1/students/{student_id}", response_model=StudentResponse)
async def get_student(student_id: int, db: Session = Depends(get_db)):
    """Get a specific student"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

# Quiz routes
@app.post("/api/v1/quiz-topics")
async def create_quiz_topic(topic: QuizTopicCreate, db: Session = Depends(get_db)):
    """Create a new quiz topic"""
    db_topic = QuizTopic(topic=topic.topic)
    db.add(db_topic)
    db.commit()
    db.refresh(db_topic)
    return db_topic

@app.get("/api/v1/quiz-topics")
async def get_quiz_topics(db: Session = Depends(get_db)):
    """Get all quiz topics"""
    return db.query(QuizTopic).all()

@app.post("/api/v1/quiz-questions")
async def create_quiz_question(question: QuizQuestionCreate, db: Session = Depends(get_db)):
    """Create a quiz question"""
    db_question = QuizQuestion(**question.dict())
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question

@app.get("/api/v1/quiz-questions/{topic_id}")
async def get_quiz_questions(topic_id: int, db: Session = Depends(get_db)):
    """Get quiz questions for a topic"""
    questions = db.query(QuizQuestion).filter(QuizQuestion.topic_id == topic_id).all()
    return questions

@app.post("/api/v1/submit-quiz")
async def submit_quiz(submission: QuizSubmission, db: Session = Depends(get_db)):
    """Submit quiz answers and calculate score"""
    student = db.query(Student).filter(Student.id == submission.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    correct_answers = 0
    total_questions = len(submission.answers)
    
    # Check each answer
    for question_id, answer in submission.answers.items():
        question = db.query(QuizQuestion).filter(QuizQuestion.id == question_id).first()
        if question and question.correct_answer == answer:
            correct_answers += 1
            is_correct = True
        else:
            is_correct = False
        
        # Save answer
        db_answer = QuizAnswer(
            student_id=submission.student_id,
            question_id=question_id,
            answer=answer,
            is_correct=is_correct
        )
        db.add(db_answer)
    
    # Calculate score
    score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
    student.quiz_score = score
    
    # Select top 10% (simplified logic)
    all_students = db.query(Student).filter(Student.quiz_score > 0).order_by(Student.quiz_score.desc()).all()
    if all_students:
        top_10_percent_count = max(1, len(all_students) // 10)
        top_students = all_students[:top_10_percent_count]
        
        # Reset all selections
        for s in all_students:
            s.is_selected = False
        
        # Select top students
        for s in top_students:
            s.is_selected = True
    
    db.commit()
    return {"score": score, "correct_answers": correct_answers, "total_questions": total_questions, "is_selected": student.is_selected}

@app.get("/api/v1/leaderboard")
async def get_leaderboard(db: Session = Depends(get_db)):
    """Get student leaderboard"""
    students = db.query(Student).filter(Student.quiz_score > 0).order_by(Student.quiz_score.desc()).all()
    return students

@app.get("/api/v1/selected-students")
async def get_selected_students(db: Session = Depends(get_db)):
    """Get selected students"""
    return db.query(Student).filter(Student.is_selected == True).all()

@app.post("/api/v1/submit-video/{student_id}")
async def submit_video(student_id: int, db: Session = Depends(get_db)):
    """Mark video as submitted"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    if not student.is_selected:
        raise HTTPException(status_code=400, detail="Student not selected for video submission")
    
    student.video_submitted = True
    db.commit()
    return {"message": "Video submission recorded"}

@app.post("/api/v1/schedule-interview/{student_id}")
async def schedule_interview(student_id: int, db: Session = Depends(get_db)):
    """Schedule interview for student"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    student.interview_scheduled = True
    db.commit()
    return {"message": "Interview scheduled"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Student Selection Platform Backend...")
    print("📡 Backend will be available at: http://localhost:8000")
    print("📚 API docs will be available at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)

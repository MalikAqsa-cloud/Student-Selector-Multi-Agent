from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
import os
from datetime import datetime
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./student_selection_platform.db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    registration_date = Column(DateTime, default=datetime.utcnow)
    
    # Quiz related
    quiz_score = Column(Float, default=0.0)
    quiz_completed = Column(Boolean, default=False)
    quiz_completed_at = Column(DateTime)
    
    # Selection status
    is_selected = Column(Boolean, default=False)
    selection_rank = Column(Integer)
    selection_date = Column(DateTime)
    
    # Video submission
    video_submitted = Column(Boolean, default=False)
    video_filename = Column(String)
    video_path = Column(String)
    video_submitted_at = Column(DateTime)
    
    # Transcript and processing
    transcript_generated = Column(Boolean, default=False)
    transcript_text = Column(Text)
    transcript_summary = Column(Text)
    transcript_generated_at = Column(DateTime)
    
    # Email notifications
    selection_email_sent = Column(Boolean, default=False)
    interview_email_sent = Column(Boolean, default=False)
    
    # Relationships
    quiz_answers = relationship("QuizAnswer", back_populates="student")
    video_submissions = relationship("VideoSubmission", back_populates="student")

class QuizTopic(Base):
    __tablename__ = "quiz_topics"
    
    id = Column(Integer, primary_key=True, index=True)
    topic_name = Column(String, index=True)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    questions = relationship("QuizQuestion", back_populates="topic")

class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("quiz_topics.id"))
    question_text = Column(Text)
    options = Column(Text)  # JSON string of options
    correct_answer = Column(Integer)  # Index of correct option
    explanation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    topic = relationship("QuizTopic", back_populates="questions")
    answers = relationship("QuizAnswer", back_populates="question")

class QuizAnswer(Base):
    __tablename__ = "quiz_answers"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    question_id = Column(Integer, ForeignKey("quiz_questions.id"))
    selected_answer = Column(Integer)  # Index of selected option
    is_correct = Column(Boolean)
    answered_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="quiz_answers")
    question = relationship("QuizQuestion", back_populates="answers")

class VideoSubmission(Base):
    __tablename__ = "video_submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    filename = Column(String)
    file_path = Column(String)
    file_size = Column(Integer)
    duration = Column(Float)  # Video duration in seconds
    status = Column(String, default="uploaded")  # uploaded, processing, completed, failed
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)
    
    # Relationships
    student = relationship("Student", back_populates="video_submissions")

class EmailLog(Base):
    __tablename__ = "email_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    email_type = Column(String)  # selection, interview
    subject = Column(String)
    content = Column(Text)
    sent_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="sent")  # sent, failed, pending
    
    # Relationships
    student = relationship("Student")

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic models
class StudentRegistration(BaseModel):
    name: str
    email: EmailStr
    phone: str

class QuizTopicCreate(BaseModel):
    topic_name: str
    description: str

class QuizSubmission(BaseModel):
    answers: List[int]  # List of selected answer indices

class VideoUploadResponse(BaseModel):
    submission_id: int
    message: str

class StudentStatus(BaseModel):
    student_id: int
    quiz_completed: bool
    quiz_score: float
    is_selected: bool
    selection_rank: Optional[int]
    video_submitted: bool
    transcript_generated: bool
    selection_email_sent: bool
    interview_email_sent: bool

class LeaderboardEntry(BaseModel):
    student_id: int
    name: str
    email: str
    score: float
    rank: int
    is_selected: bool

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize FastAPI app
app = FastAPI(
    title="Intelligent Student Selection & Evaluation Platform",
    description="A multi-agent platform for intelligent student selection through quiz-based ranking",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include routers
from routers import admin, student
app.include_router(admin.router)
app.include_router(student.router)

@app.get("/")
async def root():
    return {"message": "Intelligent Student Selection & Evaluation Platform API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
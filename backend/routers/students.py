from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
from datetime import datetime
import logging

from main import get_db, Student, VideoSubmission, StudentRegistration, VideoUploadResponse
from services.google_sheets_service import GoogleSheetsService
from services.agent_service import AgentService

router = APIRouter(prefix="/api/v1", tags=["students"])
logger = logging.getLogger(__name__)

@router.post("/register-student")
async def register_student(
    student_data: StudentRegistration,
    db: Session = Depends(get_db)
):
    """Register a new student and save to Google Sheets"""
    try:
        # Check if student already exists
        existing_student = db.query(Student).filter(Student.email == student_data.email).first()
        if existing_student:
            raise HTTPException(status_code=400, detail="Student with this email already exists")
        
        # Save to Google Sheets
        sheets_service = GoogleSheetsService()
        sheets_id = await sheets_service.add_student(student_data.dict())
        
        # Save to local database
        db_student = Student(
            name=student_data.name,
            email=student_data.email,
            phone=student_data.phone,
            google_sheets_id=sheets_id,
            status="pending"
        )
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        
        logger.info(f"Student registered: {student_data.email}")
        return {"message": "Student registered successfully", "student_id": db_student.id}
        
    except Exception as e:
        logger.error(f"Error registering student: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@router.get("/students")
async def get_students(db: Session = Depends(get_db)):
    """Get all students (for admin dashboard)"""
    try:
        students = db.query(Student).all()
        return {"students": [
            {
                "id": student.id,
                "name": student.name,
                "email": student.email,
                "phone": student.phone,
                "status": student.status,
                "created_at": student.created_at
            } for student in students
        ]}
    except Exception as e:
        logger.error(f"Error fetching students: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch students")

@router.get("/students/{student_id}/status")
async def get_student_status(student_id: int, db: Session = Depends(get_db)):
    """Check if student is selected and can proceed"""
    try:
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Check Google Sheets for updated status
        sheets_service = GoogleSheetsService()
        updated_status = await sheets_service.get_student_status(student.google_sheets_id)
        
        # Update local database if status changed
        if updated_status != student.status:
            student.status = updated_status
            db.commit()
        
        return {
            "student_id": student.id,
            "status": student.status,
            "can_proceed": student.status == "selected"
        }
    except Exception as e:
        logger.error(f"Error checking student status: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to check student status")

@router.post("/upload-video")
async def upload_video(
    student_id: int = Form(...),
    video: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload video file for selected students"""
    try:
        # Check if student is selected
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        if student.status != "selected":
            raise HTTPException(status_code=403, detail="Student not selected for video submission")
        
        # Validate file type
        if not video.filename.lower().endswith('.mp4'):
            raise HTTPException(status_code=400, detail="Only MP4 files are allowed")
        
        # Create uploads directory if it doesn't exist
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename
        file_extension = os.path.splitext(video.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(upload_dir, unique_filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            content = await video.read()
            buffer.write(content)
        
        # Create video submission record
        video_submission = VideoSubmission(
            student_id=student_id,
            video_filename=video.filename,
            video_path=file_path,
            status="uploaded"
        )
        db.add(video_submission)
        db.commit()
        db.refresh(video_submission)
        
        logger.info(f"Video uploaded for student {student_id}: {video.filename}")
        return VideoUploadResponse(
            submission_id=video_submission.id,
            message="Video uploaded successfully"
        )
        
    except Exception as e:
        logger.error(f"Error uploading video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/students/{student_id}/submissions")
async def get_student_submissions(student_id: int, db: Session = Depends(get_db)):
    """Get all submissions for a student"""
    try:
        submissions = db.query(VideoSubmission).filter(VideoSubmission.student_id == student_id).all()
        return {"submissions": [
            {
                "id": submission.id,
                "video_filename": submission.video_filename,
                "status": submission.status,
                "created_at": submission.created_at,
                "has_transcript": bool(submission.transcript),
                "has_summary": bool(submission.summary)
            } for submission in submissions
        ]}
    except Exception as e:
        logger.error(f"Error fetching submissions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch submissions")



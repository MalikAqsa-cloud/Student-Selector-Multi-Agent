from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import logging
from datetime import datetime

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from main import get_db, Student, QuizQuestion, QuizAnswer, VideoSubmission, QuizSubmission
from agents.multitool_agent import IntelligentStudentSelectionAgent
from services.video_service import VideoService

router = APIRouter(prefix="/api/v1", tags=["student"])
logger = logging.getLogger(__name__)

@router.get("/student/{student_id}/status")
async def get_student_status(student_id: int, db: Session = Depends(get_db)):
    """Get student status and progress"""
    try:
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        return {
            "student_id": student.id,
            "name": student.name,
            "email": student.email,
            "quiz_completed": student.quiz_completed,
            "quiz_score": student.quiz_score,
            "is_selected": student.is_selected,
            "selection_rank": student.selection_rank,
            "video_submitted": student.video_submitted,
            "transcript_generated": student.transcript_generated,
            "selection_email_sent": student.selection_email_sent,
            "interview_email_sent": student.interview_email_sent,
            "registration_date": student.registration_date
        }
    except Exception as e:
        logger.error(f"Error fetching student status: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch student status")

@router.get("/student/{student_id}/quiz/{topic_id}")
async def get_student_quiz(student_id: int, topic_id: int, db: Session = Depends(get_db)):
    """Get quiz questions for student to take"""
    try:
        # Check if student exists
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Check if student already completed quiz
        if student.quiz_completed:
            raise HTTPException(status_code=400, detail="Student has already completed the quiz")
        
        # Get quiz questions
        questions = db.query(QuizQuestion).filter(QuizQuestion.topic_id == topic_id).all()
        
        if not questions:
            raise HTTPException(status_code=404, detail="No questions found for this topic")
        
        return {
            "student_id": student_id,
            "topic_id": topic_id,
            "questions": [
                {
                    "id": question.id,
                    "question": question.question_text,
                    "options": eval(question.options)  # Convert JSON string to list
                } for question in questions
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching quiz: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch quiz")

@router.post("/student/{student_id}/submit-quiz")
async def submit_quiz(
    student_id: int,
    quiz_submission: QuizSubmission,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Submit quiz answers and get evaluation"""
    try:
        # Check if student exists
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Check if student already completed quiz
        if student.quiz_completed:
            raise HTTPException(status_code=400, detail="Student has already completed the quiz")
        
        # Get questions for evaluation
        questions = []
        for answer in quiz_submission.answers:
            question = db.query(QuizQuestion).filter(QuizQuestion.id == answer).first()
            if question:
                questions.append({
                    "id": question.id,
                    "question": question.question_text,
                    "options": eval(question.options),
                    "correct_answer": question.correct_answer,
                    "explanation": question.explanation
                })
        
        if not questions:
            raise HTTPException(status_code=400, detail="No valid questions found")
        
        # Initialize agent for evaluation
        agent = IntelligentStudentSelectionAgent()
        
        # Evaluate quiz
        result = await agent.evaluate_quiz(questions, quiz_submission.answers)
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=f"Quiz evaluation failed: {result.get('error', 'Unknown error')}")
        
        evaluation = result["evaluation"]
        
        # Save quiz answers
        for i, (question, answer) in enumerate(zip(questions, quiz_submission.answers)):
            db_answer = QuizAnswer(
                student_id=student_id,
                question_id=question["id"],
                selected_answer=answer,
                is_correct=answer == question["correct_answer"]
            )
            db.add(db_answer)
        
        # Update student record
        student.quiz_completed = True
        student.quiz_score = evaluation["score"]
        student.quiz_completed_at = datetime.utcnow()
        
        db.commit()
        
        logger.info(f"Quiz submitted successfully for student {student_id}. Score: {evaluation['score']}")
        return {
            "message": "Quiz submitted successfully",
            "score": evaluation["score"],
            "correct_count": evaluation["correct_count"],
            "total_questions": evaluation["total_questions"],
            "feedback": evaluation["feedback"],
            "detailed_results": evaluation["detailed_results"]
        }
        
    except Exception as e:
        logger.error(f"Error submitting quiz: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Quiz submission failed: {str(e)}")

@router.post("/student/{student_id}/upload-video")
async def upload_video(
    student_id: int,
    background_tasks: BackgroundTasks,
    video: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload video for selected students"""
    try:
        # Check if student exists and is selected
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        if not student.is_selected:
            raise HTTPException(status_code=403, detail="Student not selected for video submission")
        
        if student.video_submitted:
            raise HTTPException(status_code=400, detail="Student has already submitted a video")
        
        # Validate file type
        if not video.filename.lower().endswith('.mp4'):
            raise HTTPException(status_code=400, detail="Only MP4 files are allowed")
        
        # Read file content
        file_content = await video.read()
        
        # Save video using video service
        video_service = VideoService()
        video_path = video_service.save_video(file_content, video.filename)
        
        if not video_path:
            raise HTTPException(status_code=500, detail="Failed to save video file")
        
        # Validate video
        if not video_service.validate_video(video_path):
            raise HTTPException(status_code=400, detail="Invalid video file")
        
        # Get video info
        video_info = video_service.get_video_info(video_path)
        
        # Create video submission record
        video_submission = VideoSubmission(
            student_id=student_id,
            filename=video.filename,
            file_path=video_path,
            file_size=video_info["file_size"] if video_info else 0,
            duration=video_info["duration"] if video_info else 0
        )
        db.add(video_submission)
        
        # Update student record
        student.video_submitted = True
        student.video_filename = video.filename
        student.video_path = video_path
        student.video_submitted_at = datetime.utcnow()
        
        db.commit()
        db.refresh(video_submission)
        
        # Process video in background
        background_tasks.add_task(process_video_task, video_submission.id, video_path, student_id)
        
        logger.info(f"Video uploaded successfully for student {student_id}: {video.filename}")
        return {
            "message": "Video uploaded successfully",
            "submission_id": video_submission.id,
            "filename": video.filename,
            "status": "uploaded"
        }
        
    except Exception as e:
        logger.error(f"Error uploading video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Video upload failed: {str(e)}")

@router.get("/student/{student_id}/transcript")
async def get_student_transcript(student_id: int, db: Session = Depends(get_db)):
    """Get student's transcript"""
    try:
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        if not student.transcript_generated:
            raise HTTPException(status_code=404, detail="Transcript not yet generated")
        
        return {
            "student_id": student_id,
            "transcript": student.transcript_text,
            "summary": student.transcript_summary,
            "generated_at": student.transcript_generated_at
        }
    except Exception as e:
        logger.error(f"Error fetching transcript: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch transcript")

async def process_video_task(submission_id: int, video_path: str, student_id: int):
    """Background task to process video and generate transcript"""
    try:
        logger.info(f"Processing video for submission {submission_id}")
        
        # Initialize services
        video_service = VideoService()
        agent = IntelligentStudentSelectionAgent()
        
        # Extract audio
        audio_path = video_service.extract_audio(video_path)
        
        if audio_path:
            # Generate transcript
            result = await agent.generate_transcript(audio_path, student_id)
            
            if result["success"]:
                transcript_data = result["transcript"]
                
                # Update database
                from main import SessionLocal
                db = SessionLocal()
                try:
                    student = db.query(Student).filter(Student.id == student_id).first()
                    if student:
                        student.transcript_generated = True
                        student.transcript_text = transcript_data["transcript"]
                        student.transcript_generated_at = datetime.utcnow()
                        
                        # Generate summary (simplified)
                        student.transcript_summary = transcript_data["transcript"][:500] + "..."
                        
                        db.commit()
                        
                        # Send interview email
                        await agent.send_interview_emails([{
                            "name": student.name,
                            "email": student.email
                        }])
                        
                        logger.info(f"Video processing completed for student {student_id}")
                finally:
                    db.close()
            else:
                logger.error(f"Failed to generate transcript for student {student_id}")
        else:
            logger.error(f"Failed to extract audio from video {video_path}")
            
    except Exception as e:
        logger.error(f"Error processing video: {str(e)}")

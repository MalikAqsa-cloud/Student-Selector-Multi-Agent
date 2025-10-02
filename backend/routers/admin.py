from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
import logging
import csv
import io
from datetime import datetime

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from main import get_db, Student, QuizTopic, QuizQuestion, StudentRegistration, QuizTopicCreate
from agents.multitool_agent import IntelligentStudentSelectionAgent

router = APIRouter(prefix="/api/v1", tags=["admin"])
logger = logging.getLogger(__name__)

@router.post("/register-student")
async def register_student(
    student_data: StudentRegistration,
    db: Session = Depends(get_db)
):
    """Register a new student"""
    try:
        # Check if student already exists
        existing_student = db.query(Student).filter(Student.email == student_data.email).first()
        if existing_student:
            raise HTTPException(status_code=400, detail="Student with this email already exists")
        
        # Create new student
        db_student = Student(
            name=student_data.name,
            email=student_data.email,
            phone=student_data.phone
        )
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        
        logger.info(f"Student registered: {student_data.email}")
        return {"message": "Student registered successfully", "student_id": db_student.id}
        
    except Exception as e:
        logger.error(f"Error registering student: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@router.post("/create-quiz-topic")
async def create_quiz_topic(
    topic_data: QuizTopicCreate,
    db: Session = Depends(get_db)
):
    """Create a new quiz topic"""
    try:
        # Check if topic already exists
        existing_topic = db.query(QuizTopic).filter(
            QuizTopic.topic_name == topic_data.topic_name,
            QuizTopic.is_active == True
        ).first()
        
        if existing_topic:
            raise HTTPException(status_code=400, detail="Active topic with this name already exists")
        
        # Create new topic
        db_topic = QuizTopic(
            topic_name=topic_data.topic_name,
            description=topic_data.description
        )
        db.add(db_topic)
        db.commit()
        db.refresh(db_topic)
        
        logger.info(f"Quiz topic created: {topic_data.topic_name}")
        return {"message": "Quiz topic created successfully", "topic_id": db_topic.id}
        
    except Exception as e:
        logger.error(f"Error creating quiz topic: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Topic creation failed: {str(e)}")

@router.post("/generate-quiz/{topic_id}")
async def generate_quiz(
    topic_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Generate quiz questions for a topic using AI agent"""
    try:
        # Get topic
        topic = db.query(QuizTopic).filter(QuizTopic.id == topic_id).first()
        if not topic:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        # Check if questions already exist
        existing_questions = db.query(QuizQuestion).filter(QuizQuestion.topic_id == topic_id).count()
        if existing_questions > 0:
            raise HTTPException(status_code=400, detail="Questions already exist for this topic")
        
        # Initialize agent
        agent = IntelligentStudentSelectionAgent()
        
        # Generate questions
        result = await agent.generate_quiz(topic.topic_name, 10)
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=f"Quiz generation failed: {result.get('error', 'Unknown error')}")
        
        # Save questions to database
        questions_data = result["questions"]
        for i, question_data in enumerate(questions_data):
            db_question = QuizQuestion(
                topic_id=topic_id,
                question_text=question_data["question"],
                options=str(question_data["options"]),  # Store as JSON string
                correct_answer=question_data["correct_answer"],
                explanation=question_data["explanation"]
            )
            db.add(db_question)
        
        db.commit()
        
        logger.info(f"Quiz generated successfully for topic: {topic.topic_name}")
        return {
            "message": "Quiz generated successfully",
            "topic_id": topic_id,
            "questions_count": len(questions_data)
        }
        
    except Exception as e:
        logger.error(f"Error generating quiz: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Quiz generation failed: {str(e)}")

@router.get("/quiz-topics")
async def get_quiz_topics(db: Session = Depends(get_db)):
    """Get all active quiz topics"""
    try:
        topics = db.query(QuizTopic).filter(QuizTopic.is_active == True).all()
        return {
            "topics": [
                {
                    "id": topic.id,
                    "topic_name": topic.topic_name,
                    "description": topic.description,
                    "created_at": topic.created_at,
                    "questions_count": db.query(QuizQuestion).filter(QuizQuestion.topic_id == topic.id).count()
                } for topic in topics
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching topics: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch topics")

@router.get("/quiz/{topic_id}/questions")
async def get_quiz_questions(topic_id: int, db: Session = Depends(get_db)):
    """Get quiz questions for a topic"""
    try:
        questions = db.query(QuizQuestion).filter(QuizQuestion.topic_id == topic_id).all()
        
        if not questions:
            raise HTTPException(status_code=404, detail="No questions found for this topic")
        
        return {
            "topic_id": topic_id,
            "questions": [
                {
                    "id": question.id,
                    "question": question.question_text,
                    "options": eval(question.options),  # Convert JSON string to list
                    "correct_answer": question.correct_answer,
                    "explanation": question.explanation
                } for question in questions
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching questions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch questions")

@router.get("/students")
async def get_all_students(db: Session = Depends(get_db)):
    """Get all students with their status"""
    try:
        students = db.query(Student).all()
        return {
            "students": [
                {
                    "id": student.id,
                    "name": student.name,
                    "email": student.email,
                    "phone": student.phone,
                    "quiz_completed": student.quiz_completed,
                    "quiz_score": student.quiz_score,
                    "is_selected": student.is_selected,
                    "selection_rank": student.selection_rank,
                    "video_submitted": student.video_submitted,
                    "transcript_generated": student.transcript_generated,
                    "selection_email_sent": student.selection_email_sent,
                    "interview_email_sent": student.interview_email_sent,
                    "registration_date": student.registration_date
                } for student in students
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching students: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch students")

@router.get("/leaderboard")
async def get_leaderboard(db: Session = Depends(get_db)):
    """Get student leaderboard"""
    try:
        students = db.query(Student).filter(Student.quiz_completed == True).order_by(Student.quiz_score.desc()).all()
        
        leaderboard = []
        for i, student in enumerate(students):
            leaderboard.append({
                "rank": i + 1,
                "student_id": student.id,
                "name": student.name,
                "email": student.email,
                "score": student.quiz_score,
                "is_selected": student.is_selected,
                "quiz_completed_at": student.quiz_completed_at
            })
        
        return {"leaderboard": leaderboard}
    except Exception as e:
        logger.error(f"Error fetching leaderboard: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch leaderboard")

@router.post("/run-selection")
async def run_student_selection(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Run student selection process"""
    try:
        # Get all students who completed the quiz
        students = db.query(Student).filter(Student.quiz_completed == True).all()
        
        if not students:
            raise HTTPException(status_code=400, detail="No students have completed the quiz")
        
        # Prepare student scores for agent
        student_scores = [
            {
                "student_id": student.id,
                "name": student.name,
                "email": student.email,
                "score": student.quiz_score
            } for student in students
        ]
        
        # Initialize agent
        agent = IntelligentStudentSelectionAgent()
        
        # Run selection
        result = await agent.select_students(student_scores, 10)  # Top 10%
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=f"Selection failed: {result.get('error', 'Unknown error')}")
        
        # Update database with selection results
        selection_data = result["selection"]
        for student_data in selection_data["students"]:
            db_student = db.query(Student).filter(Student.id == student_data["student_id"]).first()
            if db_student:
                db_student.is_selected = student_data["is_selected"]
                db_student.selection_rank = student_data["rank"]
                if student_data["is_selected"]:
                    db_student.selection_date = datetime.utcnow()
        
        db.commit()
        
        # Send emails to selected students in background
        selected_students = [s for s in selection_data["students"] if s["is_selected"]]
        if selected_students:
            background_tasks.add_task(send_selection_emails_task, selected_students)
        
        logger.info(f"Student selection completed. {len(selected_students)} students selected")
        return {
            "message": "Student selection completed successfully",
            "total_students": len(students),
            "selected_count": len(selected_students),
            "selection_threshold": selection_data["selection_threshold"]
        }
        
    except Exception as e:
        logger.error(f"Error running selection: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Selection failed: {str(e)}")

async def send_selection_emails_task(selected_students: List[dict]):
    """Background task to send selection emails"""
    try:
        agent = IntelligentStudentSelectionAgent()
        await agent.send_selection_emails(selected_students)
    except Exception as e:
        logger.error(f"Error sending selection emails: {str(e)}")

@router.get("/export-students-csv")
async def export_students_csv(db: Session = Depends(get_db)):
    """Export all students data to CSV for manual Excel management"""
    try:
        students = db.query(Student).all()
        
        # Create CSV content
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Student ID', 'Name', 'Email', 'Phone', 'Registration Date',
            'Quiz Completed', 'Quiz Score', 'Quiz Completed At',
            'Is Selected', 'Selection Rank', 'Selection Date',
            'Video Submitted', 'Video Filename', 'Video Submitted At',
            'Transcript Generated', 'Transcript Generated At',
            'Selection Email Sent', 'Interview Email Sent'
        ])
        
        # Write student data
        for student in students:
            writer.writerow([
                student.id,
                student.name,
                student.email,
                student.phone,
                student.registration_date.strftime('%Y-%m-%d %H:%M:%S') if student.registration_date else '',
                student.quiz_completed,
                student.quiz_score,
                student.quiz_completed_at.strftime('%Y-%m-%d %H:%M:%S') if student.quiz_completed_at else '',
                student.is_selected,
                student.selection_rank,
                student.selection_date.strftime('%Y-%m-%d %H:%M:%S') if student.selection_date else '',
                student.video_submitted,
                student.video_filename,
                student.video_submitted_at.strftime('%Y-%m-%d %H:%M:%S') if student.video_submitted_at else '',
                student.transcript_generated,
                student.transcript_generated_at.strftime('%Y-%m-%d %H:%M:%S') if student.transcript_generated_at else '',
                student.selection_email_sent,
                student.interview_email_sent
            ])
        
        # Prepare response
        output.seek(0)
        
        def generate():
            yield output.getvalue()
        
        return StreamingResponse(
            generate(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=students_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"}
        )
        
    except Exception as e:
        logger.error(f"Error exporting students: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

@router.get("/export-leaderboard-csv")
async def export_leaderboard_csv(db: Session = Depends(get_db)):
    """Export leaderboard data to CSV"""
    try:
        students = db.query(Student).filter(Student.quiz_completed == True).order_by(Student.quiz_score.desc()).all()
        
        # Create CSV content
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Rank', 'Student ID', 'Name', 'Email', 'Quiz Score', 
            'Is Selected', 'Quiz Completed At'
        ])
        
        # Write leaderboard data
        for i, student in enumerate(students):
            writer.writerow([
                i + 1,
                student.id,
                student.name,
                student.email,
                student.quiz_score,
                student.is_selected,
                student.quiz_completed_at.strftime('%Y-%m-%d %H:%M:%S') if student.quiz_completed_at else ''
            ])
        
        # Prepare response
        output.seek(0)
        
        def generate():
            yield output.getvalue()
        
        return StreamingResponse(
            generate(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=leaderboard_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"}
        )
        
    except Exception as e:
        logger.error(f"Error exporting leaderboard: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import logging

from main import get_db, VideoSubmission, Quiz, QuizSubmission, QuizResponse, QuizSubmissionRequest, QuizResult
from services.agent_service import AgentService

router = APIRouter(prefix="/api/v1", tags=["processing"])
logger = logging.getLogger(__name__)

@router.post("/generate-transcript/{submission_id}")
async def generate_transcript(submission_id: int, db: Session = Depends(get_db)):
    """Generate transcript and summary from uploaded video"""
    try:
        # Get video submission
        submission = db.query(VideoSubmission).filter(VideoSubmission.id == submission_id).first()
        if not submission:
            raise HTTPException(status_code=404, detail="Video submission not found")
        
        if submission.status != "uploaded":
            raise HTTPException(status_code=400, detail="Video already processed or processing")
        
        # Update status to processing
        submission.status = "processing"
        db.commit()
        
        # Initialize agent service
        agent_service = AgentService()
        
        # Run Video Scraper Agent
        logger.info(f"Running Video Scraper Agent for submission {submission_id}")
        transcript = await agent_service.run_video_scraper_agent(submission.video_path)
        
        if not transcript:
            submission.status = "failed"
            db.commit()
            raise HTTPException(status_code=500, detail="Failed to generate transcript")
        
        # Run Transcript Summarizer Agent
        logger.info(f"Running Transcript Summarizer Agent for submission {submission_id}")
        summary = await agent_service.run_transcript_summarizer_agent(transcript)
        
        if not summary:
            submission.status = "failed"
            db.commit()
            raise HTTPException(status_code=500, detail="Failed to generate summary")
        
        # Update submission with transcript and summary
        submission.transcript = transcript
        submission.summary = summary
        submission.status = "completed"
        db.commit()
        
        logger.info(f"Successfully processed submission {submission_id}")
        return {
            "message": "Transcript and summary generated successfully",
            "transcript": transcript,
            "summary": summary
        }
        
    except Exception as e:
        logger.error(f"Error generating transcript: {str(e)}")
        # Update status to failed
        submission = db.query(VideoSubmission).filter(VideoSubmission.id == submission_id).first()
        if submission:
            submission.status = "failed"
            db.commit()
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@router.post("/generate-quiz/{submission_id}")
async def generate_quiz(submission_id: int, db: Session = Depends(get_db)):
    """Generate quiz questions from transcript summary"""
    try:
        # Get video submission
        submission = db.query(VideoSubmission).filter(VideoSubmission.id == submission_id).first()
        if not submission:
            raise HTTPException(status_code=404, detail="Video submission not found")
        
        if submission.status != "completed":
            raise HTTPException(status_code=400, detail="Video must be processed first")
        
        if not submission.summary:
            raise HTTPException(status_code=400, detail="No summary available for quiz generation")
        
        # Check if quiz already exists
        existing_quiz = db.query(Quiz).filter(Quiz.video_submission_id == submission_id).first()
        if existing_quiz:
            raise HTTPException(status_code=400, detail="Quiz already generated for this submission")
        
        # Initialize agent service
        agent_service = AgentService()
        
        # Run Quiz Maker Agent
        logger.info(f"Running Quiz Maker Agent for submission {submission_id}")
        questions = await agent_service.run_quiz_maker_agent(submission.summary)
        
        if not questions:
            raise HTTPException(status_code=500, detail="Failed to generate quiz questions")
        
        # Save quiz to database
        quiz = Quiz(
            video_submission_id=submission_id,
            questions=str(questions)  # Store as JSON string
        )
        db.add(quiz)
        db.commit()
        db.refresh(quiz)
        
        logger.info(f"Successfully generated quiz for submission {submission_id}")
        return QuizResponse(
            quiz_id=quiz.id,
            questions=questions
        )
        
    except Exception as e:
        logger.error(f"Error generating quiz: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Quiz generation failed: {str(e)}")

@router.get("/quiz/{quiz_id}")
async def get_quiz(quiz_id: int, db: Session = Depends(get_db)):
    """Get quiz questions for student to take"""
    try:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        # Parse questions from JSON string
        import json
        questions = json.loads(quiz.questions)
        
        return QuizResponse(
            quiz_id=quiz.id,
            questions=questions
        )
        
    except Exception as e:
        logger.error(f"Error fetching quiz: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch quiz")

@router.post("/submit-quiz")
async def submit_quiz(
    quiz_submission: QuizSubmissionRequest,
    db: Session = Depends(get_db)
):
    """Submit quiz answers and get results"""
    try:
        # Get quiz
        quiz = db.query(Quiz).filter(Quiz.id == quiz_submission.quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        # Get video submission to find student
        video_submission = db.query(VideoSubmission).filter(
            VideoSubmission.id == quiz.video_submission_id
        ).first()
        
        if not video_submission:
            raise HTTPException(status_code=404, detail="Video submission not found")
        
        # Check if already submitted
        existing_submission = db.query(QuizSubmission).filter(
            QuizSubmission.student_id == video_submission.student_id,
            QuizSubmission.quiz_id == quiz_submission.quiz_id
        ).first()
        
        if existing_submission:
            raise HTTPException(status_code=400, detail="Quiz already submitted")
        
        # Initialize agent service
        agent_service = AgentService()
        
        # Parse quiz questions
        import json
        questions = json.loads(quiz.questions)
        
        # Run Quiz Checker Agent
        logger.info(f"Running Quiz Checker Agent for quiz {quiz_submission.quiz_id}")
        result = await agent_service.run_quiz_checker_agent(
            questions, 
            quiz_submission.answers
        )
        
        # Determine pass/fail status
        status = "passed" if result["score"] >= 70 else "failed"
        
        # Save quiz submission
        quiz_submission_record = QuizSubmission(
            student_id=video_submission.student_id,
            quiz_id=quiz_submission.quiz_id,
            answers=str(quiz_submission.answers),
            score=result["score"],
            feedback=result["feedback"],
            status=status
        )
        db.add(quiz_submission_record)
        db.commit()
        db.refresh(quiz_submission_record)
        
        # Run Student Selector Agent to update Google Sheets
        logger.info(f"Running Student Selector Agent for student {video_submission.student_id}")
        await agent_service.run_student_selector_agent(
            video_submission.student_id,
            result["score"],
            status,
            db
        )
        
        logger.info(f"Successfully processed quiz submission for quiz {quiz_submission.quiz_id}")
        return QuizResult(
            score=result["score"],
            feedback=result["feedback"],
            status=status,
            correct_answers=result["correct_answers"]
        )
        
    except Exception as e:
        logger.error(f"Error submitting quiz: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Quiz submission failed: {str(e)}")

@router.get("/submissions/{submission_id}/transcript")
async def get_transcript(submission_id: int, db: Session = Depends(get_db)):
    """Get transcript and summary for a submission"""
    try:
        submission = db.query(VideoSubmission).filter(VideoSubmission.id == submission_id).first()
        if not submission:
            raise HTTPException(status_code=404, detail="Submission not found")
        
        return {
            "transcript": submission.transcript,
            "summary": submission.summary,
            "status": submission.status
        }
        
    except Exception as e:
        logger.error(f"Error fetching transcript: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch transcript")



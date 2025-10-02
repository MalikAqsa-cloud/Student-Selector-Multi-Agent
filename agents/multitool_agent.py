"""
Simplified Multi-Tool Agent for Intelligent Student Selection & Evaluation Platform
Compatible with CrewAI 0.1.0
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import httpx
import assemblyai as aai
from crewai import Agent, Task, Crew
import openai
import google.generativeai as genai

logger = logging.getLogger(__name__)

class IntelligentStudentSelectionAgent:
    """Simplified multi-tool agent for student selection and evaluation"""
    
    def __init__(self):
        """Initialize the agent"""
        logger.info("Initializing Intelligent Student Selection Agent")
        
        # Initialize AI models
        self.openai_client = None
        self.gemini_model = None
        
        # Set up OpenAI
        if os.getenv("OPENAI_API_KEY"):
            openai.api_key = os.getenv("OPENAI_API_KEY")
            self.openai_client = openai
        
        # Set up Gemini
        if os.getenv("GOOGLE_API_KEY"):
            genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
            self.gemini_model = genai.GenerativeModel('gemini-pro')
        
        # Set up AssemblyAI
        if os.getenv("ASSEMBLYAI_API_KEY"):
            aai.settings.api_key = os.getenv("ASSEMBLYAI_API_KEY")
        
        # Create the agent
        self.agent = Agent(
            role="Intelligent Student Selection Specialist",
            goal="""Manage the complete student selection and evaluation process including:
            1. Generate quiz questions from topics
            2. Evaluate student quiz answers
            3. Rank students and select top performers
            4. Send notification emails to selected students
            5. Process video submissions
            6. Generate transcripts from videos
            7. Send interview invitation emails""",
            backstory="""You are an expert educational assessment coordinator with advanced AI capabilities.
            You specialize in creating fair and challenging assessments, evaluating student performance,
            and managing the complete selection process from quiz generation to final interview invitations.""",
            verbose=True,
            memory=True,
            max_iter=5
        )
    
    async def generate_quiz(self, topic: str, num_questions: int = 10) -> Dict:
        """Generate quiz questions for a topic"""
        try:
            logger.info(f"Generating quiz for topic: {topic}")
            
            # Use OpenAI or Gemini to generate questions
            if self.openai_client:
                response = self.openai_client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": f"Generate {num_questions} multiple choice questions about {topic}. Each question should have 4 options (A, B, C, D) and clearly indicate the correct answer. Format as JSON."},
                        {"role": "user", "content": f"Topic: {topic}"}
                    ],
                    temperature=0.7
                )
                content = response.choices[0].message.content
            elif self.gemini_model:
                prompt = f"Generate {num_questions} multiple choice questions about {topic}. Each question should have 4 options (A, B, C, D) and clearly indicate the correct answer. Format as JSON."
                response = self.gemini_model.generate_content(prompt)
                content = response.text
            else:
                # Fallback to mock data
                content = self._generate_mock_quiz(topic, num_questions)
            
            # Parse the response
            try:
                questions = json.loads(content)
            except json.JSONDecodeError:
                # If JSON parsing fails, create mock questions
                questions = self._generate_mock_quiz(topic, num_questions)
            
            return {
                "success": True,
                "questions": questions,
                "topic": topic,
                "num_questions": len(questions)
            }
            
        except Exception as e:
            logger.error(f"Error generating quiz: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "questions": self._generate_mock_quiz(topic, num_questions)
            }
    
    def _generate_mock_quiz(self, topic: str, num_questions: int) -> List[Dict]:
        """Generate mock quiz questions as fallback"""
        mock_questions = []
        for i in range(num_questions):
            mock_questions.append({
                "id": i + 1,
                "question": f"Sample question {i+1} about {topic}?",
                "options": [
                    f"Option A for question {i+1}",
                    f"Option B for question {i+1}",
                    f"Option C for question {i+1}",
                    f"Option D for question {i+1}"
                ],
                "correct_answer": 0,  # Index of correct answer
                "explanation": f"This is the correct answer for question {i+1}"
            })
        return mock_questions
    
    async def evaluate_quiz(self, questions: List[Dict], answers: List[int]) -> Dict:
        """Evaluate quiz answers and calculate score"""
        try:
            logger.info(f"Evaluating quiz with {len(questions)} questions")
            
            correct_answers = 0
            total_questions = len(questions)
            results = []
            
            for i, question in enumerate(questions):
                if i < len(answers):
                    student_answer = answers[i]
                    correct_answer = question.get("correct_answer", 0)
                    is_correct = student_answer == correct_answer
                    
                    if is_correct:
                        correct_answers += 1
                    
                    results.append({
                        "question_id": question.get("id", i+1),
                        "student_answer": student_answer,
                        "correct_answer": correct_answer,
                        "is_correct": is_correct,
                        "explanation": question.get("explanation", "")
                    })
            
            score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
            
            return {
                "success": True,
                "score": score,
                "correct_answers": correct_answers,
                "total_questions": total_questions,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Error evaluating quiz: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "score": 0
            }
    
    async def select_top_students(self, student_scores: List[Dict], top_percentage: int = 10) -> Dict:
        """Select top percentage of students based on scores"""
        try:
            logger.info(f"Selecting top {top_percentage}% of students")
            
            # Sort students by score (descending)
            sorted_students = sorted(student_scores, key=lambda x: x.get("score", 0), reverse=True)
            
            # Calculate number of students to select
            total_students = len(sorted_students)
            num_to_select = max(1, int(total_students * top_percentage / 100))
            
            # Select top students
            selected_students = sorted_students[:num_to_select]
            
            # Add selection rank
            for i, student in enumerate(selected_students):
                student["selection_rank"] = i + 1
                student["is_selected"] = True
            
            # Mark remaining students as not selected
            for student in sorted_students[num_to_select:]:
                student["is_selected"] = False
                student["selection_rank"] = None
            
            return {
                "success": True,
                "selected_students": selected_students,
                "total_students": total_students,
                "num_selected": len(selected_students),
                "top_percentage": top_percentage
            }
            
        except Exception as e:
            logger.error(f"Error selecting students: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "selected_students": []
            }
    
    async def send_selection_emails(self, students: List[Dict]) -> Dict:
        """Send selection notification emails to students"""
        try:
            logger.info(f"Sending selection emails to {len(students)} students")
            
            # Import email service
            import sys
            import os
            sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
            from backend.services.email_service import EmailService
            email_service = EmailService()
            
            results = []
            for student in students:
                try:
                    success = email_service.send_selection_email(
                        student["email"], 
                        student["name"]
                    )
                    results.append({
                        "student_id": student.get("id"),
                        "email": student["email"],
                        "success": success
                    })
                except Exception as e:
                    logger.error(f"Error sending email to {student['email']}: {str(e)}")
                    results.append({
                        "student_id": student.get("id"),
                        "email": student["email"],
                        "success": False,
                        "error": str(e)
                    })
            
            return {
                "success": True,
                "results": results,
                "total_sent": len([r for r in results if r["success"]])
            }
            
        except Exception as e:
            logger.error(f"Error sending selection emails: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "results": []
            }
    
    async def process_video(self, video_path: str, student_id: int) -> Dict:
        """Process video and extract audio"""
        try:
            logger.info(f"Processing video for student {student_id}: {video_path}")
            
            # Import video processing service
            import sys
            import os
            sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
            from backend.services.video_service import VideoService
            video_service = VideoService()
            
            # Extract audio from video
            audio_path = video_service.extract_audio(video_path)
            
            if audio_path:
                return {
                    "success": True,
                    "audio_path": audio_path,
                    "student_id": student_id
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to extract audio from video",
                    "student_id": student_id
                }
                
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "student_id": student_id
            }
    
    async def generate_transcript(self, audio_path: str, student_id: int) -> Dict:
        """Generate transcript from audio"""
        try:
            logger.info(f"Generating transcript for student {student_id}")
            
            # Use AssemblyAI or OpenAI Whisper
            if os.getenv("ASSEMBLYAI_API_KEY"):
                # Use AssemblyAI
                transcriber = aai.Transcriber()
                transcript = transcriber.transcribe(audio_path)
                transcript_text = transcript.text
            else:
                # Fallback to mock transcript
                transcript_text = f"Mock transcript for student {student_id}. This is a sample transcript generated from the audio file."
            
            # Generate summary using AI
            if self.openai_client:
                response = self.openai_client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "Summarize the following transcript into key points:"},
                        {"role": "user", "content": transcript_text}
                    ],
                    temperature=0.3
                )
                summary = response.choices[0].message.content
            elif self.gemini_model:
                prompt = f"Summarize the following transcript into key points:\n\n{transcript_text}"
                response = self.gemini_model.generate_content(prompt)
                summary = response.text
            else:
                summary = transcript_text[:200] + "..." if len(transcript_text) > 200 else transcript_text
            
            return {
                "success": True,
                "transcript": transcript_text,
                "summary": summary,
                "student_id": student_id
            }
            
        except Exception as e:
            logger.error(f"Error generating transcript: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "student_id": student_id,
                "transcript": f"Error generating transcript: {str(e)}",
                "summary": "Error generating summary"
            }
    
    async def send_interview_emails(self, students: List[Dict]) -> Dict:
        """Send interview invitation emails to students"""
        try:
            logger.info(f"Sending interview emails to {len(students)} students")
            
            # Import email service
            import sys
            import os
            sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
            from backend.services.email_service import EmailService
            email_service = EmailService()
            
            results = []
            for student in students:
                try:
                    success = email_service.send_interview_email(
                        student["email"], 
                        student["name"]
                    )
                    results.append({
                        "student_id": student.get("id"),
                        "email": student["email"],
                        "success": success
                    })
                except Exception as e:
                    logger.error(f"Error sending interview email to {student['email']}: {str(e)}")
                    results.append({
                        "student_id": student.get("id"),
                        "email": student["email"],
                        "success": False,
                        "error": str(e)
                    })
            
            return {
                "success": True,
                "results": results,
                "total_sent": len([r for r in results if r["success"]])
            }
            
        except Exception as e:
            logger.error(f"Error sending interview emails: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "results": []
            }
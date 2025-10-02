import os
import json
import logging
from typing import Dict, List, Optional
import httpx
import whisper
import assemblyai as aai
from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

logger = logging.getLogger(__name__)

class AgentService:
    """Service for managing CrewAI agents"""
    
    def __init__(self):
        # Initialize LLM models
        self.openai_llm = None
        self.gemini_llm = None
        
        # Try to initialize OpenAI
        if os.getenv("OPENAI_API_KEY"):
            self.openai_llm = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0.7,
                api_key=os.getenv("OPENAI_API_KEY")
            )
        
        # Try to initialize Gemini
        if os.getenv("GOOGLE_API_KEY"):
            self.gemini_llm = ChatGoogleGenerativeAI(
                model="gemini-pro",
                temperature=0.7,
                google_api_key=os.getenv("GOOGLE_API_KEY")
            )
        
        # Use available LLM
        self.llm = self.openai_llm or self.gemini_llm
        
        if not self.llm:
            logger.warning("No LLM configured. Using mock responses.")
        
        # Initialize AssemblyAI
        if os.getenv("ASSEMBLYAI_API_KEY"):
            aai.settings.api_key = os.getenv("ASSEMBLYAI_API_KEY")
    
    async def run_video_scraper_agent(self, video_path: str) -> Optional[str]:
        """Run Video Scraper Agent to extract audio and generate transcript"""
        try:
            logger.info(f"Video Scraper Agent processing: {video_path}")
            
            # For this implementation, we'll use local Whisper or AssemblyAI
            # In a real scenario, you might want to use CrewAI agents for this
            
            # Try AssemblyAI first
            if os.getenv("ASSEMBLYAI_API_KEY"):
                transcript = await self._transcribe_with_assemblyai(video_path)
                if transcript:
                    return transcript
            
            # Fallback to local Whisper
            transcript = await self._transcribe_with_whisper(video_path)
            if transcript:
                return transcript
            
            # Mock transcript for development
            logger.warning("Using mock transcript for development")
            return "This is a mock transcript for development purposes. The video content discusses various topics including technology, education, and innovation. The speaker provides insights on modern learning approaches and digital transformation in educational institutions."
            
        except Exception as e:
            logger.error(f"Video Scraper Agent error: {str(e)}")
            return None
    
    async def _transcribe_with_assemblyai(self, video_path: str) -> Optional[str]:
        """Transcribe using AssemblyAI"""
        try:
            # Note: AssemblyAI requires audio files, so you'd need to extract audio first
            # For now, return None to use Whisper fallback
            return None
        except Exception as e:
            logger.error(f"AssemblyAI transcription error: {str(e)}")
            return None
    
    async def _transcribe_with_whisper(self, video_path: str) -> Optional[str]:
        """Transcribe using local Whisper"""
        try:
            model = whisper.load_model("base")
            result = model.transcribe(video_path)
            return result["text"]
        except Exception as e:
            logger.error(f"Whisper transcription error: {str(e)}")
            return None
    
    async def run_transcript_summarizer_agent(self, transcript: str) -> Optional[str]:
        """Run Transcript Summarizer Agent to clean and summarize transcript"""
        try:
            logger.info("Transcript Summarizer Agent processing")
            
            if not self.llm:
                # Mock summary for development
                return "• Technology and innovation in education\n• Digital transformation strategies\n• Modern learning approaches\n• Educational institution improvements\n• Future of digital learning"
            
            # Create CrewAI agent
            summarizer_agent = Agent(
                role="Transcript Summarizer",
                goal="Clean and summarize transcripts into concise bullet points",
                backstory="You are an expert at analyzing transcripts and extracting key information.",
                verbose=True,
                llm=self.llm
            )
            
            # Create task
            summarizer_task = Task(
                description=f"""
                Analyze the following transcript and create a clean summary with 5-7 key bullet points.
                Focus on the main topics, important concepts, and actionable insights.
                
                Transcript: {transcript}
                
                Return only the bullet points, one per line, starting with •.
                """,
                agent=summarizer_agent,
                expected_output="Clean bullet point summary of the transcript"
            )
            
            # Create crew and execute
            crew = Crew(
                agents=[summarizer_agent],
                tasks=[summarizer_task],
                verbose=True
            )
            
            result = crew.kickoff()
            return str(result)
            
        except Exception as e:
            logger.error(f"Transcript Summarizer Agent error: {str(e)}")
            return None
    
    async def run_quiz_maker_agent(self, summary: str) -> Optional[List[Dict]]:
        """Run Quiz Maker Agent to generate MCQs from summary"""
        try:
            logger.info("Quiz Maker Agent processing")
            
            if not self.llm:
                # Mock quiz for development
                return [
                    {
                        "question": "What is the main focus of the video content?",
                        "options": ["Technology", "Sports", "Cooking", "Travel"],
                        "correct_answer": 0,
                        "explanation": "The video discusses technology and innovation in education."
                    },
                    {
                        "question": "Which area does the speaker emphasize for improvement?",
                        "options": ["Physical infrastructure", "Digital transformation", "Student uniforms", "Cafeteria food"],
                        "correct_answer": 1,
                        "explanation": "The speaker focuses on digital transformation strategies."
                    }
                ]
            
            # Create CrewAI agent
            quiz_maker_agent = Agent(
                role="Quiz Maker",
                goal="Generate high-quality multiple choice questions from content summaries",
                backstory="You are an expert educator who creates engaging and fair quiz questions.",
                verbose=True,
                llm=self.llm
            )
            
            # Create task
            quiz_maker_task = Task(
                description=f"""
                Based on the following summary, create 5 multiple choice questions.
                Each question should have 4 options with one correct answer.
                
                Summary: {summary}
                
                Return a JSON array with this structure:
                [
                    {{
                        "question": "Question text",
                        "options": ["Option A", "Option B", "Option C", "Option D"],
                        "correct_answer": 0,
                        "explanation": "Why this answer is correct"
                    }}
                ]
                
                Make sure the questions test understanding of key concepts.
                """,
                agent=quiz_maker_agent,
                expected_output="JSON array of quiz questions"
            )
            
            # Create crew and execute
            crew = Crew(
                agents=[quiz_maker_agent],
                tasks=[quiz_maker_task],
                verbose=True
            )
            
            result = crew.kickoff()
            
            # Parse JSON result
            try:
                questions = json.loads(str(result))
                return questions
            except json.JSONDecodeError:
                logger.error("Failed to parse quiz questions JSON")
                return None
            
        except Exception as e:
            logger.error(f"Quiz Maker Agent error: {str(e)}")
            return None
    
    async def run_quiz_checker_agent(self, questions: List[Dict], answers: List[str]) -> Dict:
        """Run Quiz Checker Agent to evaluate answers and provide feedback"""
        try:
            logger.info("Quiz Checker Agent processing")
            
            correct_count = 0
            total_questions = len(questions)
            feedback_items = []
            correct_answers = []
            
            for i, (question, answer) in enumerate(zip(questions, answers)):
                correct_index = question["correct_answer"]
                correct_text = question["options"][correct_index]
                correct_answers.append(correct_text)
                
                if answer == correct_text:
                    correct_count += 1
                    feedback_items.append(f"Question {i+1}: ✓ Correct - {question['explanation']}")
                else:
                    feedback_items.append(f"Question {i+1}: ✗ Incorrect - Correct answer: {correct_text}. {question['explanation']}")
            
            score = (correct_count / total_questions) * 100 if total_questions > 0 else 0
            feedback = "\n".join(feedback_items)
            
            return {
                "score": round(score, 2),
                "feedback": feedback,
                "correct_answers": correct_answers
            }
            
        except Exception as e:
            logger.error(f"Quiz Checker Agent error: {str(e)}")
            return {
                "score": 0,
                "feedback": "Error processing quiz answers",
                "correct_answers": []
            }
    
    async def run_student_selector_agent(self, student_id: int, score: float, status: str, db) -> bool:
        """Run Student Selector Agent to update Google Sheets with results"""
        try:
            logger.info(f"Student Selector Agent processing for student {student_id}")
            
            # Get student from database
            from main import Student
            student = db.query(Student).filter(Student.id == student_id).first()
            if not student:
                logger.error(f"Student {student_id} not found")
                return False
            
            # Update Google Sheets
            sheets_service = GoogleSheetsService()
            success = await sheets_service.update_student_result(
                student.google_sheets_id,
                score,
                status
            )
            
            if success:
                logger.info(f"Successfully updated Google Sheets for student {student_id}")
            else:
                logger.warning(f"Failed to update Google Sheets for student {student_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"Student Selector Agent error: {str(e)}")
            return False



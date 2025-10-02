"""
CrewAI Agent Definitions for Student Submission & Evaluation Platform
"""

import os
import json
import logging
from typing import Dict, List, Optional
from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

logger = logging.getLogger(__name__)

class VideoScraperAgent:
    """Agent responsible for downloading videos and extracting audio for transcription"""
    
    def __init__(self):
        self.llm = self._get_llm()
    
    def _get_llm(self):
        """Get available LLM"""
        if os.getenv("OPENAI_API_KEY"):
            return ChatOpenAI(model="gpt-3.5-turbo", temperature=0.1)
        elif os.getenv("GOOGLE_API_KEY"):
            return ChatGoogleGenerativeAI(model="gemini-pro", temperature=0.1)
        return None
    
    def create_agent(self) -> Agent:
        """Create the Video Scraper Agent"""
        return Agent(
            role="Video Scraper Specialist",
            goal="Download videos from URLs, extract audio, and prepare for transcription",
            backstory="""You are an expert in video processing and audio extraction. 
            You specialize in downloading videos from various platforms (YouTube, Vimeo, etc.) 
            and extracting high-quality audio for transcription purposes. You ensure that 
            the audio is properly formatted and ready for ASR processing.""",
            verbose=True,
            llm=self.llm,
            tools=[]  # Add specific tools for video processing if needed
        )
    
    def create_task(self, video_url: str) -> Task:
        """Create a task for video scraping"""
        return Task(
            description=f"""
            Process the following video URL: {video_url}
            
            Your tasks:
            1. Download the video from the provided URL
            2. Extract audio from the video file
            3. Ensure audio quality is suitable for transcription
            4. Return the path to the extracted audio file
            
            If the URL is invalid or processing fails, return an error message.
            """,
            agent=self.create_agent(),
            expected_output="Path to extracted audio file or error message"
        )

class TranscriptSummarizerAgent:
    """Agent responsible for cleaning and summarizing transcripts"""
    
    def __init__(self):
        self.llm = self._get_llm()
    
    def _get_llm(self):
        """Get available LLM"""
        if os.getenv("OPENAI_API_KEY"):
            return ChatOpenAI(model="gpt-3.5-turbo", temperature=0.3)
        elif os.getenv("GOOGLE_API_KEY"):
            return ChatGoogleGenerativeAI(model="gemini-pro", temperature=0.3)
        return None
    
    def create_agent(self) -> Agent:
        """Create the Transcript Summarizer Agent"""
        return Agent(
            role="Transcript Analysis Expert",
            goal="Clean transcripts and create concise, informative summaries",
            backstory="""You are a skilled content analyst who specializes in processing 
            transcripts from educational videos. You excel at identifying key concepts, 
            removing filler words and repetitions, and creating clear, structured summaries 
            that capture the essential information.""",
            verbose=True,
            llm=self.llm
        )
    
    def create_task(self, transcript: str) -> Task:
        """Create a task for transcript summarization"""
        return Task(
            description=f"""
            Analyze and summarize the following transcript:
            
            {transcript}
            
            Your tasks:
            1. Clean the transcript by removing filler words, repetitions, and irrelevant content
            2. Identify the main topics and key concepts
            3. Create a structured summary with 5-7 bullet points
            4. Ensure the summary captures the essential educational content
            5. Format the output as clean bullet points starting with •
            
            Focus on educational value and actionable insights.
            """,
            agent=self.create_agent(),
            expected_output="Clean bullet point summary of the transcript"
        )

class QuizMakerAgent:
    """Agent responsible for generating quiz questions from summaries"""
    
    def __init__(self):
        self.llm = self._get_llm()
    
    def _get_llm(self):
        """Get available LLM"""
        if os.getenv("OPENAI_API_KEY"):
            return ChatOpenAI(model="gpt-3.5-turbo", temperature=0.5)
        elif os.getenv("GOOGLE_API_KEY"):
            return ChatGoogleGenerativeAI(model="gemini-pro", temperature=0.5)
        return None
    
    def create_agent(self) -> Agent:
        """Create the Quiz Maker Agent"""
        return Agent(
            role="Educational Assessment Designer",
            goal="Create high-quality multiple choice questions that test understanding",
            backstory="""You are an experienced educator and assessment specialist. 
            You design fair, challenging, and educational quiz questions that test 
            students' understanding of key concepts. You create questions with 
            plausible distractors and clear explanations.""",
            verbose=True,
            llm=self.llm
        )
    
    def create_task(self, summary: str) -> Task:
        """Create a task for quiz generation"""
        return Task(
            description=f"""
            Based on the following summary, create 5 multiple choice questions:
            
            {summary}
            
            Requirements:
            1. Create 5 questions that test understanding of key concepts
            2. Each question should have exactly 4 options (A, B, C, D)
            3. Include one correct answer and three plausible distractors
            4. Provide clear explanations for correct answers
            5. Ensure questions are fair and educational
            
            Return the questions in this JSON format:
            [
                {{
                    "question": "Question text here?",
                    "options": ["Option A", "Option B", "Option C", "Option D"],
                    "correct_answer": 0,
                    "explanation": "Explanation of why this answer is correct"
                }}
            ]
            
            Make sure the JSON is valid and properly formatted.
            """,
            agent=self.create_agent(),
            expected_output="JSON array of quiz questions"
        )

class QuizCheckerAgent:
    """Agent responsible for evaluating quiz submissions and providing feedback"""
    
    def __init__(self):
        self.llm = self._get_llm()
    
    def _get_llm(self):
        """Get available LLM"""
        if os.getenv("OPENAI_API_KEY"):
            return ChatOpenAI(model="gpt-3.5-turbo", temperature=0.2)
        elif os.getenv("GOOGLE_API_KEY"):
            return ChatGoogleGenerativeAI(model="gemini-pro", temperature=0.2)
        return None
    
    def create_agent(self) -> Agent:
        """Create the Quiz Checker Agent"""
        return Agent(
            role="Assessment Evaluator",
            goal="Evaluate quiz submissions and provide detailed feedback",
            backstory="""You are a fair and thorough assessment evaluator. 
            You carefully review student answers, provide constructive feedback, 
            and calculate accurate scores. You help students understand their 
            mistakes and learn from them.""",
            verbose=True,
            llm=self.llm
        )
    
    def create_task(self, questions: List[Dict], answers: List[str]) -> Task:
        """Create a task for quiz evaluation"""
        return Task(
            description=f"""
            Evaluate the following quiz submission:
            
            Questions: {json.dumps(questions, indent=2)}
            Student Answers: {json.dumps(answers, indent=2)}
            
            Your tasks:
            1. Compare each student answer with the correct answer
            2. Calculate the total score as a percentage
            3. Provide detailed feedback for each question
            4. Identify areas where the student did well
            5. Suggest areas for improvement
            
            Return the evaluation in this JSON format:
            {{
                "score": 85.0,
                "feedback": "Detailed feedback text",
                "correct_answers": ["Answer 1", "Answer 2", ...],
                "question_feedback": [
                    "Question 1: Correct - Good understanding of the concept",
                    "Question 2: Incorrect - The correct answer is X because..."
                ]
            }}
            """,
            agent=self.create_agent(),
            expected_output="JSON object with score, feedback, and detailed analysis"
        )

class StudentSelectorAgent:
    """Agent responsible for determining student eligibility and updating results"""
    
    def __init__(self):
        self.llm = self._get_llm()
    
    def _get_llm(self):
        """Get available LLM"""
        if os.getenv("OPENAI_API_KEY"):
            return ChatOpenAI(model="gpt-3.5-turbo", temperature=0.1)
        elif os.getenv("GOOGLE_API_KEY"):
            return ChatGoogleGenerativeAI(model="gemini-pro", temperature=0.1)
        return None
    
    def create_agent(self) -> Agent:
        """Create the Student Selector Agent"""
        return Agent(
            role="Student Assessment Coordinator",
            goal="Determine student eligibility and update assessment results",
            backstory="""You are a responsible coordinator who manages student assessments. 
            You ensure that only eligible students can participate, evaluate their performance 
            against established criteria, and update records accurately.""",
            verbose=True,
            llm=self.llm
        )
    
    def create_task(self, student_id: int, score: float, status: str) -> Task:
        """Create a task for student selection and result updating"""
        return Task(
            description=f"""
            Process the following student assessment result:
            
            Student ID: {student_id}
            Score: {score}%
            Status: {status}
            
            Your tasks:
            1. Verify the student's eligibility for assessment
            2. Determine if the score meets the passing criteria (70% threshold)
            3. Update the student's status in the system
            4. Generate a summary of the assessment outcome
            5. Ensure all records are properly updated
            
            Return a confirmation of the processing:
            {{
                "student_id": {student_id},
                "final_status": "passed" or "failed",
                "score": {score},
                "updated": true,
                "summary": "Brief summary of the assessment outcome"
            }}
            """,
            agent=self.create_agent(),
            expected_output="JSON object confirming student assessment processing"
        )

# Agent Factory
class AgentFactory:
    """Factory for creating and managing CrewAI agents"""
    
    @staticmethod
    def create_video_scraper_agent() -> VideoScraperAgent:
        return VideoScraperAgent()
    
    @staticmethod
    def create_transcript_summarizer_agent() -> TranscriptSummarizerAgent:
        return TranscriptSummarizerAgent()
    
    @staticmethod
    def create_quiz_maker_agent() -> QuizMakerAgent:
        return QuizMakerAgent()
    
    @staticmethod
    def create_quiz_checker_agent() -> QuizCheckerAgent:
        return QuizCheckerAgent()
    
    @staticmethod
    def create_student_selector_agent() -> StudentSelectorAgent:
        return StudentSelectorAgent()
    
    @staticmethod
    def create_crew(agents: List[Agent], tasks: List[Task]) -> Crew:
        """Create a crew with multiple agents and tasks"""
        return Crew(
            agents=agents,
            tasks=tasks,
            verbose=True,
            memory=True
        )



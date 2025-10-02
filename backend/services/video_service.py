"""
Video Processing Service for handling video uploads and audio extraction
"""

import os
import logging
from typing import Optional
import uuid
from datetime import datetime
import moviepy.editor as mp
from pydub import AudioSegment

logger = logging.getLogger(__name__)

class VideoService:
    """Service for processing video files"""
    
    def __init__(self):
        self.upload_dir = "uploads/videos"
        self.audio_dir = "uploads/audio"
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories if they don't exist"""
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(self.audio_dir, exist_ok=True)
    
    def save_video(self, file_content: bytes, filename: str) -> Optional[str]:
        """Save uploaded video file"""
        try:
            # Generate unique filename
            file_extension = os.path.splitext(filename)[1]
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            file_path = os.path.join(self.upload_dir, unique_filename)
            
            # Save file
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            logger.info(f"Video saved successfully: {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error saving video: {str(e)}")
            return None
    
    def extract_audio(self, video_path: str) -> Optional[str]:
        """Extract audio from video file"""
        try:
            logger.info(f"Extracting audio from video: {video_path}")
            
            # Generate unique audio filename
            audio_filename = f"{uuid.uuid4()}.wav"
            audio_path = os.path.join(self.audio_dir, audio_filename)
            
            # Extract audio using moviepy
            video = mp.VideoFileClip(video_path)
            audio = video.audio
            
            if audio is None:
                logger.error("No audio track found in video")
                return None
            
            # Write audio file
            audio.write_audiofile(audio_path, verbose=False, logger=None)
            
            # Clean up
            audio.close()
            video.close()
            
            logger.info(f"Audio extracted successfully: {audio_path}")
            return audio_path
            
        except Exception as e:
            logger.error(f"Error extracting audio: {str(e)}")
            return None
    
    def get_video_info(self, video_path: str) -> Optional[dict]:
        """Get video information (duration, size, etc.)"""
        try:
            video = mp.VideoFileClip(video_path)
            
            info = {
                "duration": video.duration,
                "fps": video.fps,
                "size": video.size,
                "has_audio": video.audio is not None,
                "file_size": os.path.getsize(video_path)
            }
            
            video.close()
            return info
            
        except Exception as e:
            logger.error(f"Error getting video info: {str(e)}")
            return None
    
    def validate_video(self, file_path: str) -> bool:
        """Validate video file format and content"""
        try:
            # Check file extension
            allowed_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv']
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension not in allowed_extensions:
                logger.error(f"Invalid file extension: {file_extension}")
                return False
            
            # Check if file can be opened as video
            video = mp.VideoFileClip(file_path)
            video.close()
            
            return True
            
        except Exception as e:
            logger.error(f"Video validation failed: {str(e)}")
            return False
    
    def cleanup_old_files(self, max_age_hours: int = 24):
        """Clean up old video and audio files"""
        try:
            import time
            current_time = time.time()
            max_age_seconds = max_age_hours * 3600
            
            # Clean up video files
            for filename in os.listdir(self.upload_dir):
                file_path = os.path.join(self.upload_dir, filename)
                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getmtime(file_path)
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        logger.info(f"Cleaned up old video file: {filename}")
            
            # Clean up audio files
            for filename in os.listdir(self.audio_dir):
                file_path = os.path.join(self.audio_dir, filename)
                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getmtime(file_path)
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        logger.info(f"Cleaned up old audio file: {filename}")
            
        except Exception as e:
            logger.error(f"Error cleaning up files: {str(e)}")



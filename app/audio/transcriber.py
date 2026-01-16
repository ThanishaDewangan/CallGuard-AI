"""
Audio transcription module using OpenAI Whisper.
"""
import os
import whisper
from typing import Optional
from app.models.schemas import Transcript, TranscriptSegment
from app.utils.logger import logger


class AudioTranscriber:
    """Handles audio transcription using Whisper."""
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize the transcriber.
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
        """
        self.model_size = model_size
        self.model = None
        logger.info(f"Initializing Whisper model: {model_size}")
        self._load_model()
    
    def _load_model(self):
        """Load the Whisper model."""
        try:
            self.model = whisper.load_model(self.model_size)
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error("Failed to load Whisper model", error=e)
            raise
    
    def transcribe(self, audio_file_path: str) -> Transcript:
        """
        Transcribe an audio file.
        
        Args:
            audio_file_path: Path to the audio file
        
        Returns:
            Transcript object with text and segments
        """
        # Convert to absolute path if relative
        audio_file_path = os.path.abspath(audio_file_path)
        
        if not os.path.exists(audio_file_path):
            raise FileNotFoundError(f"Audio file not found: {audio_file_path}")
        
        logger.info(f"Transcribing audio file: {audio_file_path}")
        
        try:
            # Transcribe with word-level timestamps
            result = self.model.transcribe(
                audio_file_path,
                word_timestamps=True
            )
            
            # Extract full text
            text = result["text"].strip()
            
            # Extract segments with timestamps
            segments = []
            if "segments" in result:
                for seg in result["segments"]:
                    segments.append(
                        TranscriptSegment(
                            start=seg.get("start", 0.0),
                            end=seg.get("end", 0.0),
                            text=seg.get("text", "").strip()
                        )
                    )
            
            logger.info(f"Transcription completed | Text length: {len(text)} | Segments: {len(segments)}")
            
            return Transcript(text=text, segments=segments)
        
        except Exception as e:
            logger.error(f"Transcription failed for {audio_file_path}", error=e)
            raise
    
    def format_timestamp(self, seconds: float) -> str:
        """
        Format seconds to MM:SS format.
        
        Args:
            seconds: Time in seconds
        
        Returns:
            Formatted timestamp string
        """
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"


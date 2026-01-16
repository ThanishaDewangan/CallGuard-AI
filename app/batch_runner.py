"""
Batch processing runner for multiple audio files.
"""
import os
import json
import time
from pathlib import Path
from typing import List, Optional
from app.audio.transcriber import AudioTranscriber
from app.compliance.agent import ComplianceAgent
from app.models.schemas import ComplianceReport, BatchProcessingResult
from app.utils.logger import logger


class BatchRunner:
    """Handles batch processing of audio files."""
    
    def __init__(
        self,
        whisper_model: str = "base",
        compliance_model: str = "llama3.2:1b",
        output_dir: str = "./data/reports"
    ):
        """
        Initialize batch runner.
        
        Args:
            whisper_model: Whisper model size
            compliance_model: Ollama model for compliance checking (default: llama3.2)
            output_dir: Directory to save reports
        """
        self.transcriber = AudioTranscriber(model_size=whisper_model)
        self.agent = ComplianceAgent(model=compliance_model)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Batch runner initialized | Output dir: {output_dir}")
    
    def process_file(
        self,
        audio_file_path: str,
        call_id: Optional[str] = None
    ) -> ComplianceReport:
        """
        Process a single audio file.
        
        Args:
            audio_file_path: Path to audio file
            call_id: Optional call identifier (defaults to filename)
        
        Returns:
            ComplianceReport object
        """
        start_time = time.time()
        
        # Generate call ID from filename if not provided
        if not call_id:
            call_id = Path(audio_file_path).stem
        
        try:
            # Step 1: Transcribe
            logger.info(f"Processing file: {audio_file_path} | Call ID: {call_id}")
            transcript = self.transcriber.transcribe(audio_file_path)
            
            # Step 2: Analyze compliance
            report = self.agent.analyze(
                transcript_text=transcript.text,
                call_id=call_id,
                segments=[seg.dict() for seg in transcript.segments]
            )
            
            # Add metadata
            processing_time = time.time() - start_time
            report.metadata = {
                "audio_file": audio_file_path,
                "processing_time_seconds": round(processing_time, 2),
                "transcript_length": len(transcript.text),
                "segments_count": len(transcript.segments)
            }
            
            logger.info(
                f"File processed successfully | Call ID: {call_id} | "
                f"Status: {report.compliance_status} | Time: {processing_time:.2f}s"
            )
            
            return report
        
        except Exception as e:
            logger.error(f"Failed to process file: {audio_file_path}", error=e)
            # Return error report
            return ComplianceReport(
                call_id=call_id or Path(audio_file_path).stem,
                compliance_status="FAIL",
                violations=[],
                confidence=0.0,
                notes=f"Processing error: {str(e)}",
                metadata={
                    "audio_file": audio_file_path,
                    "error": str(e),
                    "processing_time_seconds": round(time.time() - start_time, 2)
                }
            )
    
    def process_batch(
        self,
        audio_folder_path: str,
        file_extensions: List[str] = None
    ) -> BatchProcessingResult:
        """
        Process all audio files in a folder.
        
        Args:
            audio_folder_path: Path to folder containing audio files
            file_extensions: List of file extensions to process (default: ['wav', 'mp3'])
        
        Returns:
            BatchProcessingResult object
        """
        if file_extensions is None:
            file_extensions = ["wav", "mp3", "mp4"]
        
        audio_folder = Path(audio_folder_path)
        if not audio_folder.exists():
            raise FileNotFoundError(f"Audio folder not found: {audio_folder_path}")
        
        # Find all audio files (avoid duplicates)
        audio_files = []
        seen_files = set()
        for ext in file_extensions:
            # Check both lowercase and uppercase extensions
            for pattern in [f"*.{ext}", f"*.{ext.upper()}"]:
                for file_path in audio_folder.glob(pattern):
                    # Use absolute path to avoid duplicates
                    abs_path = str(file_path.resolve())
                    if abs_path not in seen_files:
                        audio_files.append(file_path)
                        seen_files.add(abs_path)
        
        total_files = len(audio_files)
        logger.info(f"Starting batch processing | Total files: {total_files}")
        
        results = []
        errors = []
        successful = 0
        failed = 0
        
        # Process each file
        for audio_file in audio_files:
            try:
                # Convert to absolute path to avoid path resolution issues
                audio_file_path = str(audio_file.resolve())
                report = self.process_file(audio_file_path)
                
                # Save report to JSON file
                self._save_report(report)
                
                results.append(report)
                
                if report.compliance_status == "FAIL" and "Processing error" in report.notes:
                    failed += 1
                    errors.append({
                        "file": str(audio_file),
                        "error": report.notes
                    })
                else:
                    successful += 1
            
            except Exception as e:
                failed += 1
                error_info = {
                    "file": str(audio_file),
                    "error": str(e)
                }
                errors.append(error_info)
                logger.error(f"Unexpected error processing {audio_file}", error=e)
        
        logger.info(
            f"Batch processing completed | Total: {total_files} | "
            f"Successful: {successful} | Failed: {failed}"
        )
        
        return BatchProcessingResult(
            total_files=total_files,
            successful=successful,
            failed=failed,
            results=results,
            errors=errors
        )
    
    def _save_report(self, report: ComplianceReport):
        """
        Save compliance report to JSON file.
        
        Args:
            report: ComplianceReport to save
        """
        output_file = self.output_dir / f"{report.call_id}_report.json"
        
        try:
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(report.dict(), f, indent=2, ensure_ascii=False)
            
            logger.debug(f"Report saved: {output_file}")
        
        except Exception as e:
            logger.error(f"Failed to save report: {output_file}", error=e)


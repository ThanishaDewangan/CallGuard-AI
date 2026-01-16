"""
Pydantic models for data structures.
"""
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class TranscriptSegment(BaseModel):
    """Represents a segment of transcribed audio with timestamps."""
    start: float = Field(..., description="Start time in seconds")
    end: float = Field(..., description="End time in seconds")
    text: str = Field(..., description="Transcribed text for this segment")


class Transcript(BaseModel):
    """Complete transcript with segments."""
    text: str = Field(..., description="Full transcript text")
    segments: List[TranscriptSegment] = Field(default_factory=list, description="Segments with timestamps")


class Violation(BaseModel):
    """Represents a compliance violation."""
    rule_id: str = Field(..., description="Identifier of the violated rule")
    description: str = Field(..., description="Human-readable description")
    evidence: str = Field(..., description="Evidence text from transcript")
    timestamp: Optional[str] = Field(None, description="Time range where violation occurred (e.g., '00:00-00:15')")


class ComplianceReport(BaseModel):
    """Compliance analysis report for a single call."""
    call_id: str = Field(..., description="Unique identifier for the call")
    compliance_status: str = Field(..., description="PASS or FAIL")
    violations: List[Violation] = Field(default_factory=list, description="List of violations found")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)")
    notes: str = Field(default="", description="Additional notes or observations")
    metadata: Optional[dict] = Field(default_factory=dict, description="Execution metadata")


class BatchProcessingResult(BaseModel):
    """Result of batch processing operation."""
    total_files: int = Field(..., description="Total number of files processed")
    successful: int = Field(..., description="Number of successfully processed files")
    failed: int = Field(..., description="Number of failed files")
    results: List[ComplianceReport] = Field(default_factory=list, description="List of compliance reports")
    errors: List[dict] = Field(default_factory=list, description="List of errors encountered")


class AnalyzeCallRequest(BaseModel):
    """Request model for single call analysis."""
    audio_file_path: str = Field(..., description="Path to audio file")
    call_id: Optional[str] = Field(None, description="Optional call identifier")


class AnalyzeBatchRequest(BaseModel):
    """Request model for batch analysis."""
    audio_folder_path: str = Field(..., description="Path to folder containing audio files")
    file_extensions: List[str] = Field(default=["wav", "mp3", "mp4"], description="File extensions to process")


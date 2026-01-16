"""
FastAPI entry point for the Call Compliance Agent.
"""
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from app.models.schemas import (
    ComplianceReport,
    BatchProcessingResult,
    AnalyzeCallRequest,
    AnalyzeBatchRequest
)
from app.batch_runner import BatchRunner
from app.utils.logger import logger

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Enterprise Call Compliance AI Agent",
    description="Local MVP for analyzing call recordings for compliance",
    version="1.0.0"
)

# Initialize batch runner
batch_runner = BatchRunner(
    whisper_model=os.getenv("WHISPER_MODEL", "base"),
    compliance_model=os.getenv("COMPLIANCE_MODEL", "llama3.2:1b"),
    output_dir=os.getenv("OUTPUT_DIR", "./data/reports")
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Enterprise Call Compliance AI Agent",
        "version": "1.0.0",
        "endpoints": {
            "analyze_call": "/analyze-call",
            "analyze_batch": "/analyze-batch"
        }
    }


@app.post("/analyze-call", response_model=ComplianceReport)
async def analyze_call(request: AnalyzeCallRequest):
    """
    Analyze a single call audio file.
    
    Args:
        request: Request containing audio file path and optional call_id
    
    Returns:
        ComplianceReport object
    """
    try:
        logger.info(f"Received analyze-call request | File: {request.audio_file_path}")
        
        report = batch_runner.process_file(
            audio_file_path=request.audio_file_path,
            call_id=request.call_id
        )
        
        return report
    
    except FileNotFoundError as e:
        logger.error("File not found", error=e)
        raise HTTPException(status_code=404, detail=str(e))
    
    except Exception as e:
        logger.error("Error analyzing call", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze-batch", response_model=BatchProcessingResult)
async def analyze_batch(request: AnalyzeBatchRequest):
    """
    Analyze multiple call audio files from a folder.
    
    Args:
        request: Request containing folder path and file extensions
    
    Returns:
        BatchProcessingResult object
    """
    try:
        logger.info(f"Received analyze-batch request | Folder: {request.audio_folder_path}")
        
        result = batch_runner.process_batch(
            audio_folder_path=request.audio_folder_path,
            file_extensions=request.file_extensions
        )
        
        return result
    
    except FileNotFoundError as e:
        logger.error("Folder not found", error=e)
        raise HTTPException(status_code=404, detail=str(e))
    
    except Exception as e:
        logger.error("Error analyzing batch", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload-and-analyze", response_model=ComplianceReport)
async def upload_and_analyze(file: UploadFile = File(...), call_id: str = None):
    """
    Upload an audio file and analyze it.
    
    Args:
        file: Uploaded audio file
        call_id: Optional call identifier
    
    Returns:
        ComplianceReport object
    """
    try:
        # Save uploaded file temporarily
        upload_dir = Path("./data/uploads")
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = upload_dir / file.filename
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        logger.info(f"File uploaded: {file.filename}")
        
        # Process the file
        report = batch_runner.process_file(
            audio_file_path=str(file_path),
            call_id=call_id or Path(file.filename).stem
        )
        
        # Clean up uploaded file
        try:
            file_path.unlink()
        except:
            pass
        
        return report
    
    except Exception as e:
        logger.error("Error uploading and analyzing file", error=e)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


# Enterprise Call Compliance AI Agent (Local MVP)

A local, student-level MVP for analyzing customer service call recordings for compliance violations using AI transcription and reasoning.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Educational-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-success.svg)]()

## Features

- **Local Processing**: All processing happens on your machine - no cloud dependencies
- **Free**: Uses Ollama (free LLM) instead of paid APIs
- **Batch Processing**: Process multiple audio files automatically
- **Structured Output**: JSON reports with compliance status, violations, and evidence
- **Multiple Formats**: Supports WAV, MP3, and MP4 audio files
- **Type Safety**: Pydantic models for data validation
- **Error Handling**: Graceful failure handling - continues processing on errors

## Problem Statement

Customer service calls must comply with various regulations and company policies. Manual review is time-consuming and error-prone. This system automates compliance checking by:

1. Transcribing call audio using OpenAI Whisper (local)
2. Analyzing transcripts for compliance violations using Ollama (free, local LLM)
3. Generating structured JSON reports with evidence and timestamps

## Architecture Overview

```
┌─────────────────┐
│  Audio Files    │ (.wav, .mp3, .mp4)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Transcriber   │ (Whisper)
│   (Whisper)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Transcript    │ (Text + Timestamps)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Compliance Agent│ (Ollama - llama3.2:1b)
│   (LLM)         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  JSON Report    │ (Compliance Status + Violations)
└─────────────────┘
```

## How the System Works

1. **Audio Input**: System accepts audio files (.wav, .mp3, .mp4) from a folder
2. **Transcription**: OpenAI Whisper transcribes audio to text with timestamps
3. **Compliance Analysis**: Ollama (llama3.2:1b) analyzes transcript against predefined rules:
   - Greeting present
   - Recording disclosure present
   - Prohibited phrases absent
   - Proper closing present
   - Escalation language present
4. **Report Generation**: System outputs structured JSON with:
   - Compliance status (PASS/FAIL)
   - List of violations with evidence
   - Confidence score
   - Execution metadata

## How to Run Locally

### Prerequisites

- Python 3.10 or higher
- Ollama (free, local LLM - no API key needed)
- FFmpeg (for audio processing)

### Installation

1. **Clone or download the project**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Install and set up Ollama** (free, local LLM):
```bash
# Install Ollama from https://ollama.ai/download
# Then pull a model (1B model for lower memory usage):
ollama pull llama3.2:1b

# Alternative: For better quality (requires more RAM):
# ollama pull llama3.2
```

4. **Set up environment variables** (optional):
```bash
# Copy .env.example to .env
cp .env.example .env

# Edit .env (no API key needed!)
COMPLIANCE_MODEL=llama3.2:1b
WHISPER_MODEL=base
OUTPUT_DIR=./data/reports
```

5. **Install FFmpeg** (if not already installed):
   - Windows: Download from https://ffmpeg.org/download.html
   - macOS: `brew install ffmpeg`
   - Linux: `sudo apt-get install ffmpeg`

### Running the Application

#### Option 1: Batch Processing (Recommended)

```bash
# Simple command-line script
python run_batch.py

# Or specify a folder
python run_batch.py ./data/audio_samples
```

Or use Python directly:

```python
from app.batch_runner import BatchRunner

runner = BatchRunner()
result = runner.process_batch(
    audio_folder_path="./data/audio_samples",
    file_extensions=["wav", "mp3", "mp4"]
)

print(f"Processed {result.successful} files successfully")
print(f"Failed: {result.failed} files")
```

#### Option 2: FastAPI Server

```bash
# Start the server
python -m app.main

# Or using uvicorn directly
uvicorn app.main:app --reload
```

Then use the API endpoints:

```bash
# Analyze a single call
curl -X POST "http://localhost:8000/analyze-call" \
  -H "Content-Type: application/json" \
  -d '{"audio_file_path": "./data/audio_samples/call_001.wav", "call_id": "call_001"}'

# Analyze batch
curl -X POST "http://localhost:8000/analyze-batch" \
  -H "Content-Type: application/json" \
  -d '{"audio_folder_path": "./data/audio_samples", "file_extensions": ["wav", "mp3"]}'
```

#### Option 3: Command Line Script

The project includes `run_batch.py` for easy command-line usage:

```bash
# Process default folder (./data/audio_samples)
python run_batch.py

# Process specific folder
python run_batch.py ./path/to/audio/folder
```

## Sample Output JSON

### Pass Example

```json
{
  "call_id": "call_001",
  "compliance_status": "PASS",
  "violations": [],
  "confidence": 0.95,
  "notes": "All compliance checks passed. Agent greeted customer, disclosed recording, and closed properly.",
  "metadata": {
    "audio_file": "./data/audio_samples/call_001.wav",
    "processing_time_seconds": 12.34,
    "transcript_length": 1250,
    "segments_count": 45
  }
}
```

### Fail Example

```json
{
  "call_id": "call_002",
  "compliance_status": "FAIL",
  "violations": [
    {
      "rule_id": "RECORDING_DISCLOSURE_PRESENT",
      "description": "Call recording disclosure missing",
      "evidence": "No disclosure found in opening segment",
      "timestamp": "00:00-00:15"
    },
    {
      "rule_id": "PROHIBITED_PHRASES_ABSENT",
      "description": "Prohibited phrase detected",
      "evidence": "Agent said: 'guaranteed returns'",
      "timestamp": "02:30-02:35"
    }
  ],
  "confidence": 0.9,
  "notes": "Two violations detected: missing recording disclosure and use of prohibited phrase.",
  "metadata": {
    "audio_file": "./data/audio_samples/call_002.wav",
    "processing_time_seconds": 15.67,
    "transcript_length": 2100,
    "segments_count": 78
  }
}
```

## Design Decisions

### Why Batch Processing?

- **Efficiency**: Process multiple files in one run
- **Offline-first**: No need for real-time streaming
- **Student-friendly**: Simpler than async streaming pipelines

### Why JSON Output?

- **Structured**: Easy to parse and integrate
- **Machine-readable**: Can be consumed by other systems
- **Debuggable**: Clear structure for troubleshooting

### Why Rule-Based + LLM?

- **Transparency**: Rules are explicit and explainable
- **Accuracy**: LLM reasoning handles context better than keyword matching alone
- **Flexibility**: Easy to add/modify rules without retraining models

### Why Local Processing?

- **Privacy**: Audio files stay local
- **Cost**: No cloud storage/processing fees
- **Learning**: Students understand the full pipeline

## Project Structure

```
call-compliance-agent/
│
├── app/
│   ├── main.py                 # FastAPI entry point
│   ├── batch_runner.py         # Batch processing logic
│   │
│   ├── audio/
│   │   └── transcriber.py      # Whisper integration
│   │
│   ├── compliance/
│   │   ├── rules.py            # Compliance rules definitions
│   │   ├── agent.py            # LLM-based compliance checker
│   │   └── prompts.py          # Prompt templates
│   │
│   ├── models/
│   │   └── schemas.py          # Pydantic data models
│   │
│   ├── utils/
│   │   └── logger.py           # Structured logging
│
├── data/
│   ├── audio_samples/          # Input audio files
│   ├── reports/                # Output JSON reports
│   └── uploads/                # Temporary uploads (if using API)
│
├── README.md
├── requirements.txt
└── .env.example
```

## Limitations

1. **Accuracy**: LLM reasoning may have false positives/negatives
2. **Language**: Currently optimized for English
3. **Audio Quality**: Poor quality audio may affect transcription
4. **Memory**: Requires sufficient RAM for Ollama models (1B model recommended for low-memory systems)
5. **Speed**: Processing time depends on audio length and system performance
6. **Rules**: Hardcoded rules may not cover all compliance scenarios
7. **Model Size**: Using smaller models (llama3.2:1b) may have slightly lower accuracy than larger models

## Future Improvements

### Scaling
- **Batch API**: Process files in parallel using async/await
- **Caching**: Cache transcripts to avoid re-transcription
- **Queue System**: Use Redis/RabbitMQ for large-scale processing

### Enhanced Features
- **Multi-language**: Support multiple languages
- **Custom Rules**: Allow users to define custom compliance rules
- **Dashboard**: Web UI for viewing reports and statistics
- **Real-time**: Stream processing for live calls

### Production Considerations
- **Vertex AI**: Migrate to Google Cloud Vertex AI for enterprise scale
- **Model Fine-tuning**: Fine-tune models on domain-specific data
- **Monitoring**: Add Prometheus/Grafana for observability
- **Security**: Add authentication, encryption, audit logs

## Troubleshooting

### Common Issues

1. **Whisper model download fails**
   - Check internet connection
   - Manually download model from Hugging Face

2. **Ollama errors**
   - Make sure Ollama is installed and running
   - Pull the model: `ollama pull llama3.2:1b` (or `llama3.2` for better quality)
   - Check if Ollama is accessible: `curl http://localhost:11434/api/tags`
   - Verify model is downloaded: `ollama list`
   - Memory issues: Use `llama3.2:1b` instead of `llama3.2` if you have limited RAM

3. **FFmpeg not found**
   - Install FFmpeg and ensure it's in PATH
   - Restart terminal after installation

4. **Audio file format issues**
   - Supported formats: .wav, .mp3, .mp4
   - Ensure audio is not corrupted
   - For MP4 files, FFmpeg must be installed

5. **Memory errors**
   - If you see "model requires more system memory", use a smaller model:
     ```bash
     ollama pull llama3.2:1b
     ```
   - Update `.env` file: `COMPLIANCE_MODEL=llama3.2:1b`

## Technology Stack

- **Python 3.10+**: Core language
- **OpenAI Whisper**: Local audio transcription
- **Ollama**: Free, local LLM (replaces OpenAI API)
- **FastAPI**: REST API framework
- **Pydantic**: Data validation and serialization
- **FFmpeg**: Audio processing (for MP4 support)

## Compliance Rules

The system checks for the following compliance rules:

1. **GREETING_PRESENT**: Agent should greet the customer at the start
2. **RECORDING_DISCLOSURE_PRESENT**: Agent should inform about call recording
3. **PROHIBITED_PHRASES_ABSENT**: Agent should not use prohibited phrases
4. **PROPER_CLOSING_PRESENT**: Agent should close the call politely
5. **ESCALATION_LANGUAGE_PRESENT**: Agent should use appropriate escalation language

Rules can be customized in `app/compliance/rules.py`.

## Contributing

This is a student project. Contributions and suggestions are welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is for educational purposes. See LICENSE file for details.

## Author

Built as a final-year BTech CSE project demonstrating AI engineering principles.

## Acknowledgments

- OpenAI Whisper for transcription capabilities
- Ollama for providing free, local LLM access
- FastAPI for the web framework


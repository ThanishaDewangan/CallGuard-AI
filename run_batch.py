"""
Simple command-line script to run batch processing.
Usage: python run_batch.py [audio_folder_path]
"""
import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from app.batch_runner import BatchRunner
from app.utils.logger import logger

# Load environment variables
load_dotenv()


def main():
    """Main entry point for batch processing."""
    # Get folder path from command line or use default
    if len(sys.argv) > 1:
        audio_folder = sys.argv[1]
    else:
        audio_folder = "./data/audio_samples"
    
    # Check if folder exists
    if not Path(audio_folder).exists():
        print(f"Error: Folder not found: {audio_folder}")
        print("Usage: python run_batch.py [audio_folder_path]")
        sys.exit(1)
    
    print(f"Starting batch processing for folder: {audio_folder}")
    print("-" * 60)
    
    try:
        # Initialize batch runner
        runner = BatchRunner(
            whisper_model=os.getenv("WHISPER_MODEL", "base"),
            compliance_model=os.getenv("COMPLIANCE_MODEL", "llama3.2:1b"),
            output_dir=os.getenv("OUTPUT_DIR", "./data/reports")
        )
        
        # Process batch
        result = runner.process_batch(
            audio_folder_path=audio_folder,
            file_extensions=["wav", "mp3", "mp4"]
        )
        
        # Print summary
        print("-" * 60)
        print("Batch Processing Summary:")
        print(f"  Total files: {result.total_files}")
        print(f"  Successful: {result.successful}")
        print(f"  Failed: {result.failed}")
        
        if result.errors:
            print("\nErrors:")
            for error in result.errors:
                print(f"  - {error['file']}: {error['error']}")
        
        print(f"\nReports saved to: {runner.output_dir}")
        
    except Exception as e:
        logger.error("Batch processing failed", error=e)
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()


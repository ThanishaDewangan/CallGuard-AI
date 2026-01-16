"""
Script to download a sample audio file for testing.
"""
import urllib.request
import os
from pathlib import Path

def download_test_audio():
    """Download a sample audio file for testing."""
    
    # Create audio_samples directory if it doesn't exist
    audio_dir = Path("data/audio_samples")
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    # Sample audio URLs (public domain / free to use)
    test_files = {
        "sample1.mp3": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
        # Alternative: You can use any public audio file URL
    }
    
    print("Downloading test audio file...")
    
    for filename, url in test_files.items():
        filepath = audio_dir / filename
        try:
            print(f"Downloading {filename}...")
            urllib.request.urlretrieve(url, filepath)
            print(f"✅ Downloaded: {filepath}")
            print(f"   File size: {filepath.stat().st_size / 1024:.2f} KB")
            return str(filepath)
        except Exception as e:
            print(f"❌ Failed to download {filename}: {e}")
            print("\nTrying alternative method...")
    
    print("\n" + "="*60)
    print("Alternative: Create your own test file")
    print("="*60)
    print("""
You can:
1. Record a short audio file using your phone/computer
2. Convert any video to audio using:
   - Online: https://convertio.co/mp4-mp3/
   - FFmpeg: ffmpeg -i video.mp4 audio.mp3
3. Use free audio from:
   - https://freesound.org/
   - https://www.zapsplat.com/
   - https://pixabay.com/music/
   
Then place the .mp3 or .wav file in: data/audio_samples/
    """)
    
    return None

if __name__ == "__main__":
    download_test_audio()


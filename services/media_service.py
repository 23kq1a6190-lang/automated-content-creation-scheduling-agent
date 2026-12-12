import os
import base64
import shutil
import subprocess
import uuid
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
MEDIA_DIR = BASE / "generated_media"
MEDIA_DIR.mkdir(exist_ok=True)

def create_image(prompt):
    """Optional image generation through OpenAI Images API."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing. Image generation is optional.")
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    result = client.images.generate(
        model=os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1"),
        prompt=f"Create a polished social media visual about: {prompt}. No text or watermark.",
        size="1024x1024"
    )
    image_bytes = base64.b64decode(result.data[0].b64_json)
    path = MEDIA_DIR / f"image_{uuid.uuid4().hex[:10]}.png"
    path.write_bytes(image_bytes)
    return str(path)

def create_video_from_image(image_path, caption):
    """Create a simple 10-second MP4 from one still image. Requires FFmpeg installed."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg was not found. Install FFmpeg and add it to PATH.")
    output = MEDIA_DIR / f"video_{uuid.uuid4().hex[:10]}.mp4"
    command = [
        ffmpeg, "-y", "-loop", "1", "-i", str(image_path),
        "-t", "10", "-vf", "scale=1080:1080:force_original_aspect_ratio=decrease,"
        "pad=1080:1080:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-r", "25", "-an", str(output)
    ]
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode != 0:
        raise RuntimeError("FFmpeg video creation failed: " + completed.stderr[-1200:])
    return str(output)

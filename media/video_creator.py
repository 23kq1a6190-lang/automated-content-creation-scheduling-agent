from pathlib import Path
import subprocess, uuid, textwrap, shutil

def create_short_video(title, narration, scenes):
    """
    Creates a simple MP4 slideshow with title/scene cards.
    FFmpeg must be installed and available on PATH.
    For narrated output, install edge-tts and uncomment/use add_voiceover below.
    """
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg was not found. Install FFmpeg and add its bin folder to PATH.")
    folder = Path(__file__).resolve().parents[1] / "generated_media"
    folder.mkdir(exist_ok=True)
    output = folder / f"short_{uuid.uuid4().hex[:8]}.mp4"
    cards = [title or "Your social media story"] + (scenes or ["Introduction", "Key information", "Helpful takeaway", "Follow for more"])
    # Create a text file for FFmpeg's drawtext filter; use simple ASCII-safe text.
    clips = []
    for i, card in enumerate(cards[:5]):
        safe = "".join(ch if ch.isalnum() or ch in " .,!?'-" else " " for ch in card)
        txt = folder / f"scene_{uuid.uuid4().hex[:8]}.txt"
        txt.write_text(safe, encoding="utf-8")
        clip = folder / f"clip_{uuid.uuid4().hex[:8]}.mp4"
        vf = f"drawtext=textfile='{txt.as_posix()}':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=black@0.55:boxborderw=30"
        cmd = [ffmpeg, "-y", "-f", "lavfi", "-i", "color=c=0x202938:s=1080x1920:d=4:r=25",
               "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", str(clip)]
        run = subprocess.run(cmd, capture_output=True, text=True)
        if run.returncode != 0:
            raise RuntimeError("FFmpeg could not create a scene. Check FFmpeg installation.")
        clips.append((clip, txt))
    concat_file = folder / f"concat_{uuid.uuid4().hex[:8]}.txt"
    concat_file.write_text("\n".join(f"file '{p.as_posix()}'" for p, _ in clips), encoding="utf-8")
    run = subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
                          "-c", "copy", str(output)], capture_output=True, text=True)
    if run.returncode != 0:
        raise RuntimeError("Could not assemble the video. Check FFmpeg output.")
    for clip, txt in clips:
        clip.unlink(missing_ok=True)
        txt.unlink(missing_ok=True)
    concat_file.unlink(missing_ok=True)
    return str(output)

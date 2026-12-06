from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def ensure_ffmpeg() -> str:
    """Verify that FFmpeg is available in the system PATH."""
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError(
            "FFmpeg was not found in PATH. Install FFmpeg to enable audio/video operations."
        )
    return ffmpeg_bin


def _escape_ffmpeg_filter_path(path: Path) -> str:
    """Escape file paths for safe use inside FFmpeg filter graphs on Windows/Linux."""
    resolved = str(path.resolve()).replace("\\", "/")
    return resolved.replace(":", "\\:")


def extract_audio(video_path: Path, output_wav: Path, sample_rate: int = 16000) -> Path:
    """Extract mono 16kHz WAV audio optimized for speech recognition."""
    ffmpeg = ensure_ffmpeg()
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    output_wav.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        str(sample_rate),
        "-ac",
        "1",
        str(output_wav),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return output_wav


def burn_subtitles(
    video_path: Path,
    srt_path: Path,
    output_path: Path,
    font_size: int = 22,
) -> Path:
    """Hardcode SRT subtitles onto a video stream using FFmpeg."""
    ffmpeg = ensure_ffmpeg()
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")
    if not srt_path.exists():
        raise FileNotFoundError(f"Subtitle file not found: {srt_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    escaped_srt = _escape_ffmpeg_filter_path(srt_path)
    style = f"FontSize={font_size},PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2"
    vf_arg = f"subtitles='{escaped_srt}':force_style='{style}'"

    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(video_path),
        "-vf",
        vf_arg,
        "-c:a",
        "copy",
        str(output_path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return output_path

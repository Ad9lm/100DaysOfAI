from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Segment:
    start: float
    end: float
    text: str


def format_timestamp_srt(seconds: float) -> str:
    """Convert seconds into SRT timestamp format (HH:MM:SS,mmm)."""
    total_ms = max(0, int(round(seconds * 1000)))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def format_timestamp_vtt(seconds: float) -> str:
    """Convert seconds into WebVTT timestamp format (HH:MM:SS.mmm)."""
    return format_timestamp_srt(seconds).replace(",", ".")


def export_srt(segments: list[Segment], output_path: Path) -> Path:
    """Write transcription segments to an SRT subtitle file."""
    lines: list[str] = []
    for idx, seg in enumerate(segments, start=1):
        start_ts = format_timestamp_srt(seg.start)
        end_ts = format_timestamp_srt(seg.end)
        lines.append(f"{idx}\n{start_ts} --> {end_ts}\n{seg.text.strip()}\n")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def export_vtt(segments: list[Segment], output_path: Path) -> Path:
    """Write transcription segments to a WebVTT subtitle file."""
    lines: list[str] = ["WEBVTT\n"]
    for seg in segments:
        start_ts = format_timestamp_vtt(seg.start)
        end_ts = format_timestamp_vtt(seg.end)
        lines.append(f"{start_ts} --> {end_ts}\n{seg.text.strip()}\n")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def export_json(segments: list[Segment], output_path: Path) -> Path:
    """Write structured transcription segments to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(seg) for seg in segments]
    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return output_path


def transcribe_media(
    media_path: Path,
    model_size: str = "base",
    device: str = "auto",
    compute_type: str = "default",
    language: str | None = None,
) -> list[Segment]:
    """Transcribe an audio or video file locally using faster-whisper."""
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError(
            "faster-whisper is not installed. Run: pip install -r requirements.txt"
        ) from exc

    if not media_path.exists():
        raise FileNotFoundError(f"Input file not found: {media_path}")

    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    raw_segments, _ = model.transcribe(
        str(media_path),
        language=language,
        vad_filter=True,
    )

    return [
        Segment(start=float(seg.start), end=float(seg.end), text=seg.text.strip())
        for seg in raw_segments
        if seg.text.strip()
    ]

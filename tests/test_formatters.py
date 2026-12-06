from pathlib import Path

from src.transcriber import (
    Segment,
    export_json,
    export_srt,
    export_vtt,
    format_timestamp_srt,
    format_timestamp_vtt,
)


def test_timestamp_formatting() -> None:
    assert format_timestamp_srt(0.0) == "00:00:00,000"
    assert format_timestamp_srt(65.432) == "00:01:05,432"
    assert format_timestamp_vtt(3661.5) == "01:01:01.500"


def test_export_srt_and_vtt(tmp_path: Path) -> None:
    segments = [
        Segment(start=0.5, end=2.75, text="Hello world"),
        Segment(start=3.0, end=5.2, text="Local AI transcription"),
    ]

    srt_path = export_srt(segments, tmp_path / "sample.srt")
    vtt_path = export_vtt(segments, tmp_path / "sample.vtt")
    json_path = export_json(segments, tmp_path / "sample.json")

    srt_content = srt_path.read_text(encoding="utf-8")
    assert "1\n00:00:00,500 --> 00:00:02,750\nHello world" in srt_content
    assert vtt_path.read_text(encoding="utf-8").startswith("WEBVTT")
    assert '"text": "Local AI transcription"' in json_path.read_text(encoding="utf-8")

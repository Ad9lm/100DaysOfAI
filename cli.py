from __future__ import annotations

import argparse
from pathlib import Path

from src.transcriber import export_json, export_srt, export_vtt, transcribe_media
from src.video_processor import burn_subtitles, extract_audio


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="localvox",
        description="Local AI speech-to-text and automated video subtitle pipeline.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Subcommand: transcribe
    t_parser = subparsers.add_parser(
        "transcribe", help="Transcribe audio or video into SRT, VTT, and JSON."
    )
    t_parser.add_argument("input", type=Path, help="Path to input audio/video file.")
    t_parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory for generated files (default: ./output).",
    )
    t_parser.add_argument(
        "-m",
        "--model",
        default="base",
        help="Whisper model size (tiny, base, small, medium, large-v3).",
    )
    t_parser.add_argument(
        "-d",
        "--device",
        default="auto",
        choices=["auto", "cpu", "cuda"],
        help="Inference device (default: auto).",
    )
    t_parser.add_argument(
        "-l",
        "--language",
        default=None,
        help="Optional ISO language code (e.g., en, ar, id).",
    )
    t_parser.add_argument(
        "--burn",
        action="store_true",
        help="Burn generated SRT subtitles directly into a copy of the input video.",
    )

    # Subcommand: burn
    b_parser = subparsers.add_parser(
        "burn", help="Burn an existing SRT subtitle file into a video."
    )
    b_parser.add_argument("video", type=Path, help="Path to input video file.")
    b_parser.add_argument("srt", type=Path, help="Path to SRT subtitle file.")
    b_parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output video path (default: <video>_subtitled.mp4).",
    )
    b_parser.add_argument(
        "--font-size", type=int, default=22, help="Subtitle font size (default: 22)."
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "transcribe":
        input_path: Path = args.input
        out_dir: Path = args.output_dir
        stem = input_path.stem

        print(f"[1/3] Running Whisper ({args.model}) on '{input_path.name}'...")
        segments = transcribe_media(
            media_path=input_path,
            model_size=args.model,
            device=args.device,
            language=args.language,
        )

        srt_file = export_srt(segments, out_dir / f"{stem}.srt")
        vtt_file = export_vtt(segments, out_dir / f"{stem}.vtt")
        json_file = export_json(segments, out_dir / f"{stem}.json")
        print(f"[2/3] Exported: {srt_file}, {vtt_file}, {json_file}")

        if args.burn:
            subtitled_video = out_dir / f"{stem}_subtitled{input_path.suffix}"
            print(f"[3/3] Burning subtitles into '{subtitled_video.name}'...")
            burn_subtitles(input_path, srt_file, subtitled_video)
            print(f"Done! Output video saved to: {subtitled_video}")
        else:
            print("[3/3] Completed transcription.")

    elif args.command == "burn":
        video_path: Path = args.video
        output_path = args.output or video_path.with_name(
            f"{video_path.stem}_subtitled{video_path.suffix}"
        )
        burn_subtitles(video_path, args.srt, output_path, font_size=args.font_size)
        print(f"Subtitled video saved to: {output_path}")


if __name__ == "__main__":
    main()
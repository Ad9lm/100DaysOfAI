# 100DaysOfAI — LocalVox Pipeline

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green.svg)](https://www.python.org/)

**LocalVox** is a lightweight, 100% local CLI pipeline for automated speech-to-text transcription and video subtitle burning. Built on `faster-whisper` and `FFmpeg`, it eliminates cloud API costs and privacy bottlenecks for developers, researchers, and content creators.

## Features

- **Zero-Cloud Local Inference:** Runs on CUDA GPUs or falls back gracefully to CPU with Voice Activity Detection (VAD) filtering.
- **Multi-Format Subtitle Export:** Generates clean `.srt`, `.vtt`, and structured `.json` transcripts in a single pass.
- **Automated Subtitle Burning:** Hardcodes styled subtitles directly onto video streams via FFmpeg with cross-platform path escaping.
- **Modular & Tested:** Clean separation between transcription logic (`src/transcriber.py`) and media processing (`src/video_processor.py`) with unit test coverage.

## Prerequisites

1. **Python 3.10+**
2. **FFmpeg** installed and available in your system `PATH`.

## Installation

```bash
git clone [https://github.com/Ad9lm/100DaysOfAI.git](https://github.com/Ad9lm/100DaysOfAI.git)
cd 100DaysOfAI
pip install -r requirements.txt
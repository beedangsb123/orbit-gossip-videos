#!/bin/sh
# free voices (Qwen3-TTS, Apache-2.0): ~5 min first time each run (models ~9 GB from Hugging Face, no login)
mkdir -p /home/claude/tts && cd /home/claude/tts && python3 -m venv q && q/bin/pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu && q/bin/pip install -q qwen-tts soundfile
pip install -q --break-system-packages faster-whisper soundfile

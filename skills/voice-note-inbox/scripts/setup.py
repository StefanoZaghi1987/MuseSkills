#!/usr/bin/env python3
"""Simplified setup for voice-note-inbox external dependencies.

Declares what is needed and asks before installing anything. It installs
the Python libraries itself; transcription model weights are downloaded
manually from their Hugging Face model card (licence checked first),
guided by the instructions this script prints. ``--check`` verifies
presence only — ffmpeg on the path, libraries importable, model files
present and non-empty. It does not prove transcription quality: that
verification is transcribing a short real sample end to end and showing
the result. See references/external-tools.md in this skill.
"""

import argparse
import os
import shutil
import subprocess
import sys

MODELS_DIR = os.environ.get(
    "VOICE_NOTE_MODELS_DIR", os.path.expanduser("~/musesskills-data/models")
)
LIBRARIES = ["sherpa-onnx", "numpy"]
WHISPER_LIBRARIES = ["faster-whisper"]
EXPECTED_MODEL_FILES = ("encoder.int8.onnx", "decoder.int8.onnx", "joiner.int8.onnx", "tokens.txt")


def check(whisper=False):
    missing = []
    if not shutil.which("ffmpeg"):
        missing.append("ffmpeg (system package manager, LGPL/GPL)")
    for library in LIBRARIES + (WHISPER_LIBRARIES if whisper else []):
        try:
            __import__(library.replace("-", "_"))
        except ImportError:
            missing.append(f"Python library {library} (PyPI)")
    model_dir = os.path.join(MODELS_DIR, "sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8")
    absent = [name for name in EXPECTED_MODEL_FILES
              if not os.path.isfile(os.path.join(model_dir, name))
              or os.path.getsize(os.path.join(model_dir, name)) == 0]
    if absent:
        missing.append(f"Parakeet model files {', '.join(absent)} in {MODELS_DIR} (Hugging Face)")
    return missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="only report missing pieces")
    parser.add_argument("--yes", action="store_true", help="confirm downloads without asking")
    parser.add_argument("--whisper", action="store_true", help="also install faster-whisper verification")
    args = parser.parse_args()
    missing = check(whisper=args.whisper)
    if not missing:
        print("voice-note-inbox setup: everything present. Presence is "
              "verified; transcription quality is not. Transcribe a short "
              "real sample with scripts/transcribe.py and check the "
              "result before declaring the skill ready.")
        return 0
    print("Missing external dependencies:")
    for item in missing:
        print(f"- {item}")
    if args.check:
        return 1
    if not args.yes:
        answer = input("Download and install these now? [y/N] ").strip().lower()
        if answer not in ("y", "yes"):
            print("Nothing downloaded.")
            return 1
    libraries = LIBRARIES + (WHISPER_LIBRARIES if args.whisper else [])
    subprocess.run([sys.executable, "-m", "pip", "install", *libraries], check=True)
    os.makedirs(MODELS_DIR, exist_ok=True)
    print(
        "Libraries installed. The model weights are not downloaded by this "
        "script: download the Parakeet model from its Hugging Face model "
        f"card into {MODELS_DIR}, checking its licence first, then rerun "
        "setup.py --check for presence and transcribe a short real sample "
        "to verify quality."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

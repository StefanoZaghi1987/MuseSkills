# External tools and models: voice-note-inbox

Declared dependencies, so a selective install of this skill alone
carries the full setup picture. Nothing downloads silently: origin,
licence and size are shown first, and installation asks before
downloading.

| Dependency | Origin | Licence | Purpose | Setup |
|---|---|---|---|---|
| Parakeet TDT 0.6B v3 int8 model | Hugging Face, NVIDIA Parakeet family via sherpa-onnx | Check the model card before download | Default local transcription | Manual download into the models folder, guided by `scripts/setup.py` |
| Whisper large-v3-turbo model (optional) | Hugging Face, OpenAI Whisper via faster-whisper | MIT for Whisper weights; check the card | Verification transcription | Manual download, guided by `scripts/setup.py --whisper` |
| Python libraries sherpa-onnx, numpy (faster-whisper optional) | PyPI | Apache-2.0 / BSD / MIT | Run the models locally | `scripts/setup.py` installs them after confirmation |
| ffmpeg | ffmpeg.org or the system package manager | LGPL/GPL depending on build | Decode audio to 16 kHz mono | System package; setup verifies presence |
| Python 3 | python.org or the system | PSF | Register, migration and setup scripts | System package |

## What setup does, honestly

`scripts/setup.py --check` verifies presence only: ffmpeg on the path,
the Python libraries importable, and the expected model files present
and non-empty. It does not prove transcription quality. After
installing, verification is a real short sample the user provides,
transcribed end to end, with the result shown before the skill is
declared ready. Model weights are not downloaded by the script: it
prints where to fetch them from the model card, licence first, because
the licence check is the user's. Removing the models folder removes
the models; configuration and inbox data stay separate.

Models run locally in the user's instance. Audio and transcripts do
not go to the model provider, and no paid service is used.

# External tools and models

Some items need tools or models outside Muse. Nothing is downloaded silently: every external dependency is declared here and in the item, with origin, licence and purpose, and installation asks before downloading.

| Item | External dependency | Origin | Licence | Setup |
|---|---|---|---|---|
| voice-note-inbox | Parakeet transcription model (default) | Hugging Face, NVIDIA Parakeet family via sherpa-onnx | Check the model card before download | `scripts/setup.py` in the skill |
| voice-note-inbox | Whisper model (verification, optional) | Hugging Face, OpenAI Whisper via faster-whisper | MIT for Whisper weights | `scripts/setup.py --whisper` |
| voice-note-inbox | ffmpeg | ffmpeg.org or your system package manager | LGPL/GPL depending on build | System package, verified by setup |
| voice-note-inbox | Python libraries sherpa-onnx, faster-whisper, numpy | PyPI | Apache-2.0 / MIT / BSD | `scripts/setup.py` installs into a local environment |
| driving-listening-queue | Spotify helper binary, bring your own: not provided by this package (optional, only for Spotify sources) | User-supplied; no origin or licence is claimed by this package | Depends on the helper the user supplies | Manual install by the user; discovery in order: declared `spotify_api_bin`, `SPOTIFY_API_BIN`, then `spotify-api` on PATH; absence is reported plainly and other sources still queue |
| parking-and-walking-route | Maps and Street View coverage | Google Maps | Google terms | No install; coverage checked per case |

## Simplified setup cycle

1. Declare: the item lists every external dependency before you choose it.
2. Ask: download size, origin and licence are shown; nothing downloads without your confirmation.
3. Install: the item's setup script downloads models into your local data folder, never into the repository, and records versions and checksums.
4. Verify: setup runs a small real test, for example transcribing a short sample, and reports pass or the exact failure.
5. Remove: deleting the local data folder removes models and libraries; configuration and data stay separate.

Models run locally in your instance. Audio and transcripts do not go to the model provider.

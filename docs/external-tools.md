# External tools and models

Some items need tools or models outside Muse. Nothing is downloaded silently: every external dependency is declared here and in the item, with origin, licence and purpose, and installation asks before downloading.

| Item | External dependency | Origin | Licence | Setup |
|---|---|---|---|---|
| voice-note-inbox | Parakeet transcription model (default) | Hugging Face, NVIDIA Parakeet family via sherpa-onnx | Check the model card before download | Manual download guided by `scripts/setup.py` in the skill; declared in `references/external-tools.md` inside the skill |
| voice-note-inbox | Whisper model (verification, optional) | Hugging Face, OpenAI Whisper via faster-whisper | MIT for Whisper weights; check the card | Manual download guided by `scripts/setup.py --whisper` |
| voice-note-inbox | ffmpeg | ffmpeg.org or your system package manager | LGPL/GPL depending on build | System package, verified by setup |
| voice-note-inbox | Python libraries sherpa-onnx, faster-whisper, numpy | PyPI | Apache-2.0 / MIT / BSD | `scripts/setup.py` installs into a local environment |
| driving-listening-queue | Spotify helper binary, bring your own: not provided by this package (optional, only for Spotify sources) | User-supplied; no origin or licence is claimed by this package | Depends on the helper the user supplies | Manual install by the user; discovery in order: declared `spotify_api_bin`, `SPOTIFY_API_BIN`, then `spotify-api` on PATH; absence is reported plainly and other sources still queue |
| parking-and-walking-route | Maps and Street View coverage | Google Maps | Google terms | No install; coverage checked per case |

## Simplified setup cycle

1. Declare: the item lists every external dependency before you choose it.
2. Ask: download size, origin and licence are shown; nothing downloads without your confirmation.
3. Install: the item's setup script installs what it can itself (for example Python libraries) and guides the rest (for example model weights from their model card, licence first) into your local data folder, never into the repository. What the script does not download itself, it says plainly.
4. Verify: setup checks presence (tools on the path, libraries importable, model files present and non-empty) and says that presence is all it proves. Quality is verified by a small real test the user can judge, for example transcribing a short sample and showing the result, before the item is declared ready.
5. Remove: deleting the local data folder removes models and libraries; configuration and data stay separate.

Models run locally in your instance. Audio and transcripts do not go to the model provider.

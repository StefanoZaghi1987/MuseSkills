#!/usr/bin/env python3
"""Free local voice-note transcription.

Default: Parakeet TDT 0.6B v3 int8 (sherpa-onnx). Verification: Whisper
large-v3-turbo (faster-whisper). No network: models live in the directory
named by VOICE_NOTE_MODELS_DIR (default ~/musesskills-data/models). One engine per
invocation. Language for Whisper from VOICE_NOTE_LANGUAGE (default: auto).

Usage: transcribe.py [--engine parakeet|turbo] file.ogg [...]
Output: JSON on stdout, one entry per file with [start, end, text] segments.
"""
import argparse, json, os, subprocess, sys, tempfile, time, wave

MODELS_DIR = os.environ.get(
    "VOICE_NOTE_MODELS_DIR", os.path.expanduser("~/musesskills-data/models")
)
LANGUAGE = os.environ.get("VOICE_NOTE_LANGUAGE") or None


def load_samples(path):
    """Decode any audio to 16 kHz mono float32 via ffmpeg."""
    import numpy as np
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav = tmp.name
    try:
        if "://" in path:
            raise ValueError(f"refusing non-local audio input: {path}")
        subprocess.run(["ffmpeg", "-v", "error", "-y",
                        "-protocol_whitelist", "file", "-i", path,
                        "-ar", "16000", "-ac", "1", wav], check=True)
        with wave.open(wav) as w:
            raw = w.readframes(w.getnframes())
        return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    finally:
        os.unlink(wav)


def transcribe_parakeet(files):
    import sherpa_onnx
    base = f"{MODELS_DIR}/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8"
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=f"{base}/encoder.int8.onnx", decoder=f"{base}/decoder.int8.onnx",
        joiner=f"{base}/joiner.int8.onnx", tokens=f"{base}/tokens.txt",
        num_threads=2, model_type="nemo_transducer")
    results = []
    for path in files:
        samples = load_samples(path)
        duration = len(samples) / 16000
        t0 = time.time()
        segments = []
        chunk = 60 * 16000
        for i in range(0, len(samples), chunk):
            part = samples[i:i + chunk]
            stream = rec.create_stream()
            stream.accept_waveform(16000, part)
            rec.decode_stream(stream)
            r = stream.result
            off = i / 16000
            if getattr(r, "timestamps", None) and getattr(r, "tokens", None):
                cur, cur_start = "", None
                for tok, ts in zip(r.tokens, r.timestamps):
                    if cur_start is None:
                        cur_start = ts
                    cur += tok
                    if ts - cur_start >= 15:
                        segments.append([round(off + cur_start, 2), round(off + ts, 2), cur.strip()])
                        cur, cur_start = "", None
                if cur.strip():
                    segments.append([round(off + (cur_start or 0), 2),
                                     round(off + len(part) / 16000, 2), cur.strip()])
            elif r.text.strip():
                segments.append([round(off, 2), round(off + len(part) / 16000, 2), r.text.strip()])
        results.append({"file": path, "engine": "parakeet-v3-int8",
                        "duration_s": round(duration, 1),
                        "transcribe_s": round(time.time() - t0, 1),
                        "segments": segments,
                        "text": " ".join(s[2] for s in segments)})
    return results


def transcribe_turbo(files):
    from faster_whisper import WhisperModel
    model = WhisperModel(f"{MODELS_DIR}/whisper-large-v3-turbo",
                         device="cpu", compute_type="int8", cpu_threads=2)
    results = []
    for path in files:
        samples = load_samples(path)
        duration = len(samples) / 16000
        t0 = time.time()
        segs, _info = model.transcribe(samples, language=LANGUAGE, beam_size=1,
                                       condition_on_previous_text=False)
        segments = [[round(s.start, 2), round(s.end, 2), s.text.strip()] for s in segs]
        results.append({"file": path, "engine": "whisper-large-v3-turbo",
                        "duration_s": round(duration, 1),
                        "transcribe_s": round(time.time() - t0, 1),
                        "segments": segments,
                        "text": " ".join(s[2] for s in segments)})
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", choices=["parakeet", "turbo"], default="parakeet")
    ap.add_argument("files", nargs="+")
    args = ap.parse_args()
    fn = transcribe_parakeet if args.engine == "parakeet" else transcribe_turbo
    json.dump(fn(args.files), sys.stdout, ensure_ascii=False)
    print()

#!/usr/bin/env python3
"""The part of OpenAI's `whisper` command line that claude-transcribe uses, on the local faster-whisper model.

  whisper_cli.py AUDIO [--model NAME] [--output_format txt|json|all] [--output_dir DIR] [--language en]

The installed model is always Whisper "small". Another --model name is accepted and reported, not downloaded.
json holds every word with start, end and probability.
"""
import argparse, json, os, subprocess, sys
from pathlib import Path

MODEL = Path(os.environ.get("CLIP_COACH_ASR_MODEL", Path.home() / ".cache/clip-coach/whisper-small-ct2"))


def load(path):
    """16 kHz mono samples through ffmpeg (works with any PyAV version)"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio", nargs="+"); ap.add_argument("--model", default="small.en")
    ap.add_argument("--output_format", default="txt", choices=["txt", "json", "all"])
    ap.add_argument("--output_dir", default="."); ap.add_argument("--language"); ap.add_argument("--verbose", default="False")
    a = ap.parse_args()
    if not (MODEL / "model.bin").exists():
        sys.exit(f"no model at {MODEL}: run tools/setup_asr.sh")
    if a.model not in ("small", "small.en"):
        print(f"[whisper] '{a.model}' is not installed here, using 'small'", file=sys.stderr)
    from faster_whisper import WhisperModel
    lang = a.language or ("en" if a.model.endswith(".en") else None)
    m = WhisperModel(str(MODEL), device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("WHISPER_THREADS", 4)))
    out = Path(a.output_dir); out.mkdir(parents=True, exist_ok=True)
    for f in a.audio:
        seg, _ = m.transcribe(load(f), language=lang, beam_size=5, word_timestamps=a.output_format != "txt", condition_on_previous_text=False)
        seg = list(seg); base = out / Path(f).stem
        if a.output_format in ("txt", "all"):
            Path(f"{base}.txt").write_text("\n".join(s.text.strip() for s in seg) + "\n", encoding="utf-8")
        if a.output_format in ("json", "all"):
            words = [dict(w=w.word.strip(), start=round(w.start, 3), end=round(w.end, 3), p=round(w.probability, 3)) for s in seg for w in s.words]
            Path(f"{base}.json").write_text(json.dumps(dict(text=" ".join(s.text.strip() for s in seg), words=words), indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()

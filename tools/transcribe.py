#!/usr/bin/env python3
"""Whisper word timestamps for a song (local, CPU, free). Output feeds tools/make_lrc.py.

    uv run --no-project --exclude-newer 2026-11-22T00:00:00Z --with faster-whisper==1.2.1 --with numpy==2.5.5 python tools/transcribe.py song.mp3 song.whisper.json
"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg","-v","error","-i",src,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout
audio = np.frombuffer(raw, np.float32)
# Pinned (kit standard v2): the exact model files this kit was tested with, so a later upload to the model page can't change what runs here.
MODEL, REVISION = "small.en", "d1d751a5f8271d482d14ca55d9e2deeebbae577f"      # Systran/faster-whisper-small.en, tested 2026-11-22
m = WhisperModel(MODEL, device="cpu", compute_type="int8", revision=REVISION)
segs, _ = m.transcribe(audio, word_timestamps=True, vad_filter=False, language="en")
res = []
for s in segs:
    res.append({"s": s.start, "e": s.end, "text": s.text.strip(),
                "words": [{"w": w.word.strip(), "s": w.start, "e": w.end} for w in s.words]})
    print(f"[{s.start:7.2f}] {s.text.strip()}", flush=True)
json.dump(res, open(out, "w"), indent=1)

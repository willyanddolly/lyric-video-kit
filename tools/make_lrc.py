#!/usr/bin/env python3
"""Turn plain lyrics + Whisper word times into a timed .lrc (one timestamp per lyric line).

    uv run --no-project --exclude-newer 2026-11-22T00:00:00Z --with faster-whisper==1.2.1 --with numpy==2.5.5 python tools/transcribe.py song.mp3 song.whisper.json
    python3 tools/make_lrc.py lyrics.txt song.whisper.json song.lrc
    python3 tools/make_lrc.py lyrics.txt song.whisper.json song.lrc --set 1=2.54 --set 2=5.12

lyrics.txt: one sung line per line. Blank lines and lines starting with "[" (Suno section tags
and directions) are skipped; a leading [label] like "[gang] No!" is stripped to "No!".

Whisper mishears sung words, so lines are matched word-by-word with difflib, and any line with
no matched word is placed between its neighbors (and reported). Check the reported lines by ear,
then pin them with --set N=seconds (N = line number in the .lrc, 1-based).
"""
import argparse, difflib, json, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("lyrics"); ap.add_argument("whisper"); ap.add_argument("out")
ap.add_argument("--set", action="append", default=[], help="N=seconds, pin lyric line N")
ap.add_argument("--title", default=""); ap.add_argument("--artist", default="")
args = ap.parse_args()

lines = []
for ln in open(args.lyrics, encoding="utf-8"):
    ln = ln.strip()
    if not ln:
        continue
    m = re.match(r"^\[[^\]]*\]\s*(.+)$", ln)
    if m:
        ln = m.group(1)
    elif ln.startswith("["):
        continue
    lines.append(ln)

words = [w for s in json.load(open(args.whisper)) for w in s["words"]]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
lw = [(k, norm(w)) for k, l in enumerate(lines) for w in l.split() if norm(w)]
t = [None] * len(lw)
sm = difflib.SequenceMatcher(None, [w for _, w in lw], [norm(w["w"]) for w in words], autojunk=False)
for m in sm.get_matching_blocks():
    for j in range(m.size):
        t[m.a + j] = words[m.b + j]["s"]
start = {}
for (k, _), s in zip(lw, t):
    if s is not None and k not in start:
        start[k] = s
for pin in args.set:
    n, s = pin.split("=")
    start[int(n) - 1] = float(s)

ks = sorted(start)
for k in range(len(lines)):
    if k in start:
        continue
    lo = max((x for x in ks if x < k), default=None)
    hi = min((x for x in ks if x > k), default=None)
    if lo is None:
        start[k] = max(0.0, start[hi] - 2.0 * (hi - k))
    elif hi is None:
        start[k] = start[lo] + 2.0 * (k - lo)
    else:
        start[k] = start[lo] + (start[hi] - start[lo]) * (k - lo) / (hi - lo)
    print(f"GUESSED line {k + 1}: {lines[k]!r} at {start[k]:.2f} s (check it by ear)", file=sys.stderr)
for k in range(1, len(lines)):
    if start[k] <= start[k - 1]:
        print(f"OUT OF ORDER line {k + 1}: {lines[k]!r}", file=sys.stderr)

with open(args.out, "w", encoding="utf-8") as f:
    if args.title:
        f.write(f"[ti:{args.title}]\n")
    if args.artist:
        f.write(f"[ar:{args.artist}]\n")
    for k, ln in enumerate(lines):
        s = start[k]
        f.write(f"[{int(s // 60):02d}:{s % 60:05.2f}]{ln}\n")
print(f"wrote {args.out}: {len(lines)} lines", file=sys.stderr)

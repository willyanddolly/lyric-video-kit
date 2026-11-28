#!/usr/bin/env python3
"""Captions (.vtt, for YouTube and other players) from a timeline: setup lines, every lyric line,
and any [[cue]] entries (sound cues for the parts with no lyrics).

    ./make-vtt.py timelines/example.toml out/example.vtt

Uses the same timing rules as render.py (lead, 7.5 s cap per line), so captions match the video.
"""
import sys, tomllib
from pathlib import Path

from render import ROOT, parse_time, read_lrc


def vtt_time(t):
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}"


def main():
    tl, out = Path(sys.argv[1]), Path(sys.argv[2])
    cfg = tomllib.loads(tl.read_text())
    lead = cfg["video"].get("lead", 0.0)
    lrc = [(s + lead, text) for s, text in read_lrc(ROOT / cfg["video"]["lyrics"])]
    cues = [(parse_time(x["start"], lrc), parse_time(x["end"], lrc), x["text"])
            for x in cfg.get("text", [])]
    extra = [(parse_time(c["start"], lrc), parse_time(c["end"], lrc), c["text"]) for c in cfg.get("cue", [])]
    for i, (s, text) in enumerate(lrc):
        nxt = lrc[i + 1][0] if i + 1 < len(lrc) else s + 6
        nxt = min([nxt] + [a for a, _, _ in extra if a > s])  # don't run into a cue
        cues.append((s, min(nxt - 0.05, s + 7.5), text))
    cues += extra
    body = "\n".join(f"{vtt_time(s)} --> {vtt_time(e)}\n{text}\n" for s, e, text in sorted(cues))
    out.write_text("WEBVTT\n\n" + body)
    print(out)


if __name__ == "__main__":
    main()

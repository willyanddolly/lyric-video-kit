---
name: captions-and-thumbnail
description: "Make .vtt captions and a thumbnail for a finished lyric video. Use when the video is approved and is about to be shared."
license: MIT
compatibility: Linux or macOS; Python 3.11+, ffmpeg (it makes the thumbnail too)
---

# Captions and thumbnail

- Captions: `./make-vtt.py timelines/x.toml out/x.vtt`. They use the same timing as the video. Add `[[cue]]` entries for instrumentals or sound cues.
- Thumbnail: `./make-thumbnail.sh pictures/<best>.png "SHORT TITLE" out/thumbnail.jpg`.
  - It has to read at phone size: one picture, 2–4 words, big.
  - Make two or three and let them pick. A thumbnail can matter more than the video for whether anyone clicks.
- Credits for the description are written to `out/credits.txt` on every render.

## Common failures
| What you see | What to do |
|---|---|
| Captions drift from the video | Rebuild them from the same timeline: `./make-vtt.py timelines/x.toml out/x.vtt` |
| The thumbnail can't be read on a phone | One picture, 2–4 words, big; make two or three and let them pick |

*Tested on: Arch Linux (Omarchy), Python 3.14, ffmpeg 9, in the recorded "Make One Tonight" session, 2026-11-20.*

---
name: timeline
description: "Write or edit timelines/<name>.toml from a storyboard — shots, cards, motions, lyric styles. Use when turning a plan into something render.py can draw, or changing what's on screen when — putting a picture in a verse or chorus, adding a title card, making a shot pan, zoom or hold."
license: MIT
compatibility: Linux or macOS; Python 3.11+, ffmpeg
---

# Timeline

Copy `timelines/example.toml` and change it. Every key is commented there. The essentials:

- `[video] audio`, `lyrics` (the .lrc), and optionally `lead` (seconds of silence before the song, for setup lines).
- `[[shot]]` with `start` (seconds, `"m:ss.xx"`, or `"L<n>"` for lyric line n, 0.4 s early) and `asset`:
  - a picture path (it must be in `credits.toml`), `card:SOME TEXT` for a title card, or `gen:nebula` / `gen:starfield` for a generated background
  - `motion`: `still`, `kenburns`, `kenburns-out`, `pan-left`, `pan-right`, `fit` (shows the whole picture), `fit-right`
  - optional: `transition` (any ffmpeg xfade name, e.g. `slideleft`), `size` for cards, `grade` (an ffmpeg filter), `lyrics = "top" | "ink" | "ink-top" | "ink-low"` for light pictures
- `[lyrics] spoken = [[from, to], ...]`: lines in that window use the italic spoken style.
- `[lyrics] mode = "typed"`: every line is typed into a box, top left, with key clicks over the `lead`. Setup lines go in `[[text]]`.
- `[[cue]]`: caption-only lines for the parts with no words (`make-vtt.py`).

A shot lasts until the next shot starts. Shots crossfade for 1 s.

- **A video clip has to cover its shot plus the 1 s crossfade.** Shorter, and it loops back to its first frame during the fade (render.py warns). Hold its last frame (`tpad=stop_mode=clone:stop_duration=1.5`) or start the next shot later.
- **Replacing a picture or clip at the same path is fine:** the cache checks the file's size and time.
- `[video] tail = 7`: seconds of silence after the song, for end cards. `[video] lufs = -14`: brings the whole soundtrack to a streaming loudness (two passes, no compression).
- In `typed` mode the box sits top left: keep a card's or picture's text clear of it.

## Common failures
| What you see | What to do |
|---|---|
| A clip jumps back to its start mid-crossfade | The clip is shorter than its shot + 1 s: hold its last frame or start the next shot later |
| render.py refuses a picture | It has no allowed license in credits.toml: see license-check |
| A card's text hides under the typed lyrics box | Keep text clear of the top-left box in typed mode |

*Tested on: Arch Linux (Omarchy), Python 3.14, ffmpeg 9, in the recorded "Make One Tonight" session, 2026-11-20.*

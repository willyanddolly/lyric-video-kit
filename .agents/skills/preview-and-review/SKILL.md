---
name: preview-and-review
description: "The render-watch-note-fix loop. Fast 540p previews of just the part being changed, the person's notes kept in their words, and checks before they watch. Use whenever a timeline changes, or when someone asks to see it or gives a note on a shot or a moment (\"too long\", \"fix 0:47\", \"move that later\")."
license: MIT
compatibility: Linux or macOS; Python 3.11+, ffmpeg
---

# Preview and review

1. Render just the part that changed: `./render.py timelines/x.toml --from 0:40 --to 1:05 --preview`. That takes seconds, and unchanged shots come from the `build/` cache.
2. **Check it before they watch it.** Pull a few stills with `ffmpeg -ss <t> -i out/x-preview.mp4 -frames:v 1 build/still.png` and look at them. Can you read the lyrics? Is any frame empty or black? Is the picture cropped badly? Fix what you can see.
3. Give them the path. Don't play it for them.
4. Take their notes **in their own words**, with times ("at 0:47 the card covers the laptop"). Change the timeline, re-render that range, and repeat.
5. When a look is right, write a comment in the timeline saying why, so it survives the next session.

## Checks that caught real mistakes
- **Every crossfade:** a clip that's too short loops back to its start during the fade. Read render.py's warnings, and step through each fade at 10 frames a second.
- **Every word on screen:** a title or card can sit under the typed lyrics box.
- **Nothing private:** account names, a Wi-Fi network's name, IP addresses, device names, other people's messages. Look at every frame of a screen recording, transitions too: panels can slide or morph between two looks.
- **A video playing inside the video:** a player may load the subtitles sitting next to the file. Turn them off (`mpv --sub-auto=no --sid=no`).
- **Old renders:** when two versions look the same, compare their sizes; if a change didn't show up, find out why before telling the person it's done.
- **The human says go:** give the path, ask before anything plays, and ask again when a render they asked for finishes later.
6. Do a full render (`./render.py timelines/x.toml`) only when they ask.

Note: the cache is keyed by each shot's settings and its picture's size and time, so a changed picture re-renders by itself. If something still looks stale, `rm build/shot-*.mp4`.

## Common failures
| What you see | What to do |
|---|---|
| A change doesn't show in the preview | Check you saved the file; if it's still stale, `rm build/shot-*.mp4` and re-render |
| Two versions look the same | Compare file sizes and times before saying it's done |
| Subtitles appear inside a video in the video | The player loaded the .vtt beside the file: `mpv --sub-auto=no --sid=no` |

*Tested on: Arch Linux (Omarchy), Python 3.14, ffmpeg 9, in the recorded "Make One Tonight" session, 2026-11-20.*

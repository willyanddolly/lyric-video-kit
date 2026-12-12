---
name: check-before-render
description: "The checks to run before any full render, from mistakes we really made: a sheet of stills first, nothing private, nothing cut off, no words under other words, every crossfade, and the timing by ear. Use before every full render, and whenever the person says \"it looks done\"."
license: MIT
compatibility: Linux or macOS; ffmpeg, ImageMagick (montage)
---

# Check before it renders

1. **A sheet of stills first:** one picture per shot (`ffmpeg -ss <t> -i out/x-preview.mp4 -frames:v 1 build/still.png` for each shot's start, tiled with ImageMagick `montage`). Give the person the path and let them look.
2. **Look at every picture with them:**
   - Anything private? Account names, a Wi-Fi network's name, IP addresses, device names, other people's messages. If a screen recording shows one, make your own copy of that panel with made-up names (see `real-screen-clips`).
   - Anything cut off? Cards, captions, the edges of a picture.
   - Any words under other words? A title under the typed lyrics box, a caption over a strip's balloon.
3. **Every crossfade:** a clip shorter than its shot plus the 1 s fade loops back to its start (render.py warns). Step through each fade at 10 frames a second.
4. **Listen to the timing** at the parts they care about most: the count-in, every repeat, the last line. A take can differ from the lyric sheet; only listening catches it.
5. Then, and only on their go, the full render. Give the path; don't play it for them.

These are the mistakes behind each step: our Wi-Fi name in a recorded panel, a clip a second too short that jumped back mid-fade, a song that counted in "one, two, three" while the lyrics said four. The full list of checks is in `preview-and-review`.

## Common failures
| What you see | What to do |
|---|---|
| Something private in a recorded panel (a Wi-Fi name, an account) | Make your own copy of the panel with made-up names (real-screen-clips) |
| The song counts "one, two, three" but the lyrics say four | Only listening catches it: check the count-in, every repeat, the last line |

*Tested on: Arch Linux (Omarchy), Python 3.14, ffmpeg 9, in the recorded "Make One Tonight" session, 2026-11-20.*

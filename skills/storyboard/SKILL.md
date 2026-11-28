---
name: storyboard
description: "Plan a lyric video as a table of song sections, lyric lines and the picture for each. Use before writing a timeline, or when someone has a song but no plan for the visuals."
license: MIT
compatibility: any; reads the .lrc and writes storyboard.md
---

# Storyboard

Write `storyboard.md` as a table: **time | section | lyric lines | picture | motion**.

- Read the `.lrc` and split it into sections (intro, verse, chorus, bridge...).
- Ask what pictures they have, or want to make, and what each section is *about*. Don't fill it in for them.
- **Block first, then add detail.** A first pass with one picture per section is enough to render and watch. Add more pictures only where it feels slow.
- Repeat a picture for repeated choruses. People like recognizing it again.
- Mark the parts with no words (instrumentals). They need a picture too, plus a caption cue.
- If it's a demo or a short cut, note where it ends (for example, "end of chorus 1, 0:56").

## Common failures
| What you see | What to do |
|---|---|
| The plan fills every second with a new picture | Block first: one picture per section, then add only where it feels slow |
| An instrumental has no picture | Mark the parts with no words; they need a picture and a caption cue |

*Tested on: Arch Linux (Omarchy), Python 3.14, ffmpeg 9, in the recorded "Make One Tonight" session, 2026-11-20.*

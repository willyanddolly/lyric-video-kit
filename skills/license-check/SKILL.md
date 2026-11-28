---
name: license-check
description: "Make sure every picture and the song may be used and are credited. Use when adding pictures, before a full render, and before sharing."
license: MIT
compatibility: any; reads credits.toml
---

# License check

- Every picture or clip a timeline uses needs a `credits.toml` entry with a `license` from: `public-domain, cc0, mit, cc-by, own-ai, own`. `render.py` refuses to render otherwise. That's on purpose.
- `own`: they made it. `own-ai`: they generated it with a tool whose terms give them the rights. Ask which tool and check its terms. `cc-by`: needs an `attribution` line.
- **Ask, don't guess,** where a picture came from. "I found it online" means it can't be used until we find its license.
- The song: ask whether they can share it where they're posting. For songs made with a music tool, the plan they were on can matter.
- `out/credits.txt` (written on each render) goes into the video description.

## Common failures
| What you see | What to do |
|---|---|
| "I found it online" | It can't be used until its license is known: ask, don't guess |
| A cc-by picture has no credit line | Add its `attribution` in credits.toml; it goes into out/credits.txt |

*Tested on: Arch Linux (Omarchy), Python 3.14, ffmpeg 9, in the recorded "Make One Tonight" session, 2026-11-20.*

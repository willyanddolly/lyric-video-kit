# Intent: lyric-video-kit

*What this kit is for, what it must never become, and how people and agents use it. Read this first.*

*Last approved: 2026-11-27, first written 2026-11-10.*

## Purpose
Anyone who makes something (a song, a drawing, a watercolor, a poem) can turn a song plus pictures into a lyric video on the laptop they already have, for free, with an agent helping. It's the open kit behind the Willy and Dolly flagship "how it was made" video. It shows the work: every step is a small file you can read and change.

## Non-goals
- No paid services in the default path. Anything paid is clearly marked optional.
- No GPU, no cloud render, no npm. Python stdlib + ffmpeg (+ optional local Whisper).
- Not a video editor app. It's a timeline in a text file plus a render script.
- It won't change anyone's art. Pictures are arranged, timed, panned and framed, never redrawn.
- No Willy and Dolly characters or strips in the kit (they live in their own repos).

## Invariants
1. `render.py` refuses any picture without an allowed license in `credits.toml`.
2. Your files stay yours. Nothing is uploaded or published by the kit or its agent instructions.
3. The example renders from a clean clone with only Python 3.11+ and ffmpeg.
4. Agents ask before assuming: what's the song, whose pictures, what feel.
5. The song is yours to choose. The example song is not under the MIT license.

## Sources of truth
- `timelines/*.toml`: what the video is.
- `credits.toml`: what may be used, and how it's credited.
- `docs/how-it-works.md`: why it's built this way.

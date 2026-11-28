# How it works (and why it's built this way)

**The whole idea:** a lyric video is a song, a list of when each line is sung, and a list of which picture is on screen when. All three are small text files. A short Python script hands them to ffmpeg, and ffmpeg draws every frame.

```
song.mp3 ──► tools/transcribe.py ──► song.whisper.json ──► tools/make_lrc.py ──► song.lrc
                    (local Whisper, word times)        (match to your lyrics)        │
pictures/*.png + credits.toml ───────────────────────────────────────────────────────┤
timelines/x.toml (shots: when, what, how it moves) ──────────────────────────────────┤
                                                                                     ▼
                                                    render.py ──► ffmpeg ──► out/x.mp4
```

## Why text files
- **Agents are great with text.** "Make the lobster shot start a line later" is a one-line change an agent can make, show you, and undo.
- **You can read it.** The timeline *is* the edit, so nothing is hidden inside a project file.
- **Git can track it.** Every version of your video is a commit, and you can share, fork or remix it like code.

## Why `L<n>` times
Counting frames is how you get lost. `start = "L11"` means "just before lyric line 11", so pictures follow the song. If the song changes, retime the .lrc and every shot moves with it.

## Why it's fast enough to iterate
- **Shot cache:** each shot is rendered once to `build/`, keyed by its settings. Change one shot and only that shot is redrawn.
- **Previews:** `--preview` renders at 540p with a fast encoder, and `--from/--to` renders just one section. The 56 s demo renders in about 5 s on an ordinary laptop.
- More iterations matter more than fancier tools. The pictures are simple on purpose.

## Why the license gate
`render.py` won't use a picture that isn't in `credits.toml` with an allowed license. It's annoying for a minute and saves you from a takedown later, and it writes your credits for you.

## Why no Remotion / GPU / cloud
Those are great, and you can grow into them. The kit starts with the smallest thing that works on any laptop for free: Python's standard library and ffmpeg. That keeps the bar to get started low, and you can go as far as you like from there.

## What the agent does, and what you do
You decide what it's about, which pictures, what feels right, and when it's done. The agent writes and changes the files, renders previews, checks frames, and remembers why things were decided. See `AGENTS.md`.

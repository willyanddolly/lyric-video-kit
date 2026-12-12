---
name: time-lyrics
description: "Turn a song and its lyrics into a timed .lrc file (one timestamp per lyric line) using local Whisper. Use when someone has a song and lyrics and needs them timed for a lyric video, or says the words are out of sync, early, late, or don't line up with the singing."
license: MIT
compatibility: Linux or macOS; Python 3.11+, ffmpeg, uv (downloads faster-whisper 1.2.1 and the small.en model once)
---

# Time the lyrics

**Goal:** `song.lrc`, where every line looks like `[01:04.44]Grokbots, Meta Muse and dots...`.

1. Put the lyrics in a text file, one sung line per line. Lines in `[brackets]` are skipped, so Suno lyric sheets work as they are.
2. Get Whisper's word timings. This runs locally and free on the CPU, about 20 s for a 3-minute song:
   `uv run --no-project --exclude-newer 2026-11-22T00:00:00Z --with faster-whisper==1.2.1 --with numpy==2.5.5 python tools/transcribe.py song.mp3 song.whisper.json`
3. Match them up:
   `python3 tools/make_lrc.py lyrics.txt song.whisper.json song.lrc --title "..." --artist "..."`
4. **Read what it reports.** `GUESSED` lines had no word Whisper understood (spoken bits, shouts, made-up words), so they were placed between their neighbors. `OUT OF ORDER` means a wrong match.
5. Ask the person to listen at the reported times. Whisper's `.json` lists every word it heard with its time, so you can suggest times from that. Pin each fixed line with `--set N=seconds` and rerun.

Spoken intros are often skipped. **Don't hand Whisper the lyrics as a hint** (`initial_prompt`): it tends to paste them back instead of listening, so the times look sure and aren't. Time a skipped intro by ear, or run Whisper again on just that stretch with no hint, and have the person confirm it by ear.

The example's own timing was made exactly this way: `--set 1=2.54 --set 2=5.12 --set 20=64.44 --set 26=84.40 --set 55=158.12 --set 56=161.56 --set 57=165.22`.

**Repeated choruses fool the matcher.** When two choruses are word for word the same, it can put chorus 1's lines on chorus 2's times. If a whole block lands late, or many lines bunch up within a second, place each line yourself from the word times in the `.json` (`--set N=seconds` for each).

**The take isn't always the lyric sheet.** A singer (or a music tool) can drop a word, add a crowd echo, or count to three instead of four. Ask the person to listen at the start, at every repeat, and anywhere Whisper heard something odd, then ask which the screen should show: the lyric as written, or what was sung. It's their call; write the line that way, and note the change next to the lyrics.

## Common failures
| What you see | What to do |
|---|---|
| A line is GUESSED or OUT OF ORDER | Have them listen at that time; pin it with `--set N=seconds` |
| Chorus 2's lines land on chorus 1's times | Repeated choruses fool the matcher: place each line from the word times in the .json |
| Whisper hears the wrong word (a name, a made-up word) | Keep the lyric sheet's word; only the time comes from Whisper |
| The first run takes minutes and goes online | It's the one-time model and package download; later runs are local |

*Tested on: Arch Linux (Omarchy), Python 3.14, ffmpeg 9, in the recorded "Make One Tonight" session, 2026-11-20.*

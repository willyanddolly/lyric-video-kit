# lyric-video-kit

Turn a song and some pictures into a lyric video, **on the computer you already have, for free**, with an AI agent (OpenCode, Pi, or any other) doing the fiddly parts.

Made for anyone who makes things: the artist who draws, the musician who shreds, the watercolor painter, the writer, the organizer, the listener. Bring your song, your pictures and your words; the kit arranges, times and frames them. It never changes your art.

## What this kit can touch
> It reads your song and pictures and never changes them. Your song, lyrics and pictures go inside this folder; it writes in `out/`, `build/` and `timelines/` (and wherever you point `--out`).
> It runs Python, ffmpeg and (for timing) Whisper on your computer.
> It goes online once: the first time you time lyrics, `uv` downloads the Whisper model (about 500 MB) and its Python packages, pinned to the versions and date this kit was tested with. They're kept in your cache folder (`~/.cache/huggingface` and `~/.cache/uv`), outside this folder; delete them there any time.
> A timeline file is read like a program: only render timelines you wrote or trust. The kit checks them (colors, transitions, a short list of picture adjustments, files inside this folder), as one more layer of care.
> It needs no accounts or keys, and it never uploads or posts anything. Recording your screen (an optional step) happens only when you ask, every time.
> You're in charge of your computer: check what you paste, run only what you trust, keep your system updated. This is care, not a guarantee.

## Start with your song
Two ways in. Both work the same from here on.

- **Got a song?** Sing it, play it, record it on your phone, or use one you have the rights to share. That's all the kit needs, and it's free.
- **Got words but no tune?** An AI music tool can turn your lyrics into a song. Some are free and some are paid. Check that your plan lets you share what it makes, and say you used one. (The example song was made that way.)

## Make it count
*Rough is fine. Careless isn't.*

- Make a lot. It's how you learn. Post the one you'd stand behind.
- Watch yours all the way through before you post it.
- Fix one thing you noticed.
- Add something only you could: your words, your voice, your pictures, your story.
- Say what you used. Every render writes `out/credits.txt`; paste it into your description.

## Try the example (2 minutes)
You need **Python 3.11+** and **ffmpeg** (and [uv](https://docs.astral.sh/uv/) later, for timing lyrics).

```
git clone https://github.com/willyanddolly/lyric-video-kit && cd lyric-video-kit
./render.py timelines/example.toml --to 0:56 --preview
```
Open `out/example-preview.mp4`. That's the first 56 seconds of "Make, Not Molt", drawn from 5 pictures, one timeline file and a timed lyric file.

## Make your own
Open the folder in your agent and say: **"Help me make a lyric video for my song."**
It will read `AGENTS.md`, ask you about your song, pictures and feel, then go step by step:

1. **Time the lyrics:** song + lyrics → `.lrc` (local Whisper, free)
2. **Storyboard:** which picture for which part
3. **Timeline:** `timelines/yours.toml`
4. **Preview and review:** fast previews, your notes, fixes
5. **Captions and thumbnail**

Any helper that reads files works. Free and open-source ones include OpenCode, Pi, Goose and Aider. The class *Make One Tonight* shows a real session recorded with OpenCode and a free model, and compares it with the same session in Claude Code, our everyday helper; the kit works the same in any helper.

## Where things land
Open the kit's folder while your helper works, and watch. That's the best way to learn what it's doing.

- `out/`: what you'll watch: previews, the sheet of stills, the finished video, `credits.txt`
- `timelines/`: the plan for your video; your helper's edits show up here
- `build/`: pieces it saves so the next render is faster (safe to delete)
- `example/` and `pictures/`: the song, lyrics and pictures it reads (never changed)

The kit's own script, `render.py`, writes the steps and hands the work to ffmpeg, a free video tool. Others can do the same job too: GStreamer, or MLT's `melt`.

## Check your download (optional)
You don't need this to use the kit. It's a one-minute way to be sure the zip arrived exactly as we made it.

**The fingerprint (the checksum).** A long code made from every byte of the file: if anything in the zip changed, even one letter, the code changes. Put the zip and `SHA256SUMS` in one folder, then:
- Linux: `sha256sum -c SHA256SUMS`
- Mac: `shasum -a 256 -c SHA256SUMS`
- Windows (PowerShell): `Get-FileHash lyric-video-kit-1.0.2.zip`, then compare the code it prints with the one in `SHA256SUMS` (capital or small letters, it's the same code)

`OK` (or the same code) means it arrived whole. The fingerprint comes from the same place as the zip, so it catches a broken download; the seal below shows it's ours.

**The seal (the signature).** Shows the zip came from us: only we can make it, and anyone can check it. You need [minisign](https://jedisct1.github.io/minisign/) (free, for Linux, Mac and Windows) and our public key from a second place, not from inside the zip: the About page at https://makenotmolt.com/about/#key, or this repo's `minisign.pub` on GitHub. Put the zip and its `.minisig` file in one folder and run:
```
minisign -Vm lyric-video-kit-1.0.2.zip -P RWTNyI5hQHua/+/adma7SEFhczD4c0Fg1IKRJY6QsP1uiH8p4VpAAO5M
```
`Signature and comment signature verified` means it's the file we signed.

**If something doesn't match,** don't worry: download it again. Still different? Don't use that copy, and tell us.

**Or ask your helper:** "Check this download for me: compare its SHA-256 with the one in SHA256SUMS, then check its minisign signature with the key on makenotmolt.com/about. Explain each step before you run it."

That's care, not a guarantee: you're in charge of your own computer, so check what you paste, only run files you trust, and keep your system updated.
What changed in each version is in `CHANGELOG.md`.

## What's inside
| File | What it is |
|---|---|
| `render.py` | the whole renderer: Python stdlib + ffmpeg, ~450 lines |
| `timelines/example.toml` | the example video, every option commented |
| `credits.toml` | every picture's license; rendering stops if one is missing |
| `tools/` | `transcribe.py` (Whisper word times) and `make_lrc.py` (→ .lrc) |
| `skills/` | one short guide per step, for your agent. Helpers find them by themselves: the same files are copied to `.agents/skills` (Codex, Gemini CLI, OpenCode, Copilot, Cursor, Pi) and `.claude/skills` (Claude Code). Change a skill here, then run `python3 tools/sync-skills.py` |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | the agent's instructions; the last two just point to `AGENTS.md` |
| `docs/how-it-works.md` | why it's built this way |
| `example/` | the example song and its timed lyrics (not MIT; see its README) |

## Go deeper
Want to know how each part works? There's a short free class for each one, about eight minutes each.

| The part | The class | What it teaches |
|---|---|---|
| the pictures | **Shapes That Remember** | pictures written as directions (SVG) |
| the song | **Sound Is Numbers Too** | how sound is stored, made and mixed |
| the frames | **Make It Move** | how pages of pictures become a video |
| a voice of your own | **Give Your Short a Voice** | giving a character a voice on your own computer |

The classes are in progress. Each one goes up at [makenotmolt.com](https://makenotmolt.com) when it's out.

Code, docs and example pictures: MIT. The example song: see `example/README.md`.

# Changelog

What changed in each release, newest first. Dates are when it was released.

## 1.0.2 (2026-12-11)
- **Checking your download, in plain words:** the README's check is marked optional, explains the fingerprint (checksum) and the seal (signature), adds Mac and Windows commands, says what to do if something doesn't match, and gives a line to ask your helper.

## 1.0.1 (2026-12-11)
- **Helpers find the skills by themselves, on Windows too:** `.agents/skills` and `.claude/skills` are now real copies of `skills/`, not links (links often arrive on Windows as plain text files). Change a skill in `skills/`, then run `python3 tools/sync-skills.py`; `tools/release.sh` stops if the copies differ.
- **time-lyrics:** never hand Whisper the lyrics as a hint; you decide whether the lyric or the sung word goes on screen.
- **real-screen-clips:** turn the player's subtitles off for the recording (a mistake we made).
- **More checks before a release** (`tools/release.sh`): a secret scanner (Gitleaks, or Betterleaks if you have it) on the files and on the history you publish; pictures checked for a location or your words (exiftool); every name and email in that history listed, and stopped on a word from your list. Each step says so when its tool isn't installed. One more layer of care, not a guarantee.
- **README:** Make One Tonight now also shows OpenCode with a free model.

## 1.0.0 (2026-11-28)
- **What this kit can touch:** a plain box at the top of the README (files, commands, network, keys).
- **Pinned downloads:** the timing step uses faster-whisper 1.2.1, numpy 2.5.5 and the `small.en` model at a fixed revision, so your copy runs what we tested.
- **Every skill:** a "Common failures" table, a "Tested on" line, a license and what it needs (`compatibility`).
- **Screen recording** runs only when you ask for it.
- **Helpers find the skills by themselves:** `.agents/skills` and `.claude/skills` point to `skills/`; `GEMINI.md` points to `AGENTS.md`.
- **Releases:** a zip with a `SHA256SUMS` file you can check (`tools/release.sh`).

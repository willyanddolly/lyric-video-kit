# Changelog

What changed in each release, newest first. Dates are when it was released.

## Unreleased
- **What this kit can touch:** a plain box at the top of the README (files, commands, network, keys).
- **Pinned downloads:** the timing step uses faster-whisper 1.2.1, numpy 2.5.5 and the `small.en` model at a fixed revision, so your copy runs what we tested.
- **Every skill:** a "Common failures" table, a "Tested on" line, a license and what it needs (`compatibility`).
- **Screen recording** runs only when you ask for it.
- **Helpers find the skills by themselves:** `.agents/skills` and `.claude/skills` are real copies of `skills/` (links arrive on Windows as plain text files); `tools/sync-skills.py` copies them after a change, and `tools/release.sh` stops if they differ. `GEMINI.md` points to `AGENTS.md`.
- **Releases:** a zip with a `SHA256SUMS` file you can check (`tools/release.sh`).
- **More checks before a release** (`tools/release.sh`): a secret scanner (Gitleaks, or Betterleaks if you have it) on the files and on the history you publish; pictures checked for a location or your words (exiftool); every name and email in that history listed, and stopped on a word from your list. Each step says so when its tool isn't installed. One more layer of care, not a guarantee.

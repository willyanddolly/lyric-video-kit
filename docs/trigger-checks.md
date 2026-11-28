# Trigger checks

Before a release, open the kit in a **fresh** session of each helper you support and say each line below, in your own words. The right skill should start (the helper says which guide it's following, or reads that SKILL.md). If it doesn't, the skill's `description` needs the words people actually use.

| Say this | Should start |
|---|---|
| "time my song" · "my words are out of sync" · "make the lyrics line up" | `time-lyrics` |
| "which picture goes where?" · "plan the video" · "I have a song but no idea for pictures" | `storyboard` |
| "put this picture in the chorus" · "make the second verse pan slowly" · "add a title card" | `timeline` |
| "let me see it" · "the lobster shot is too long" · "fix 0:47" | `preview-and-review` |
| "is it ready?" · "it looks done" · "can we do the full one now?" | `check-before-render` |
| "can I use this picture?" · "I found this online" · "do I need to credit it?" | `license-check` |
| "I need subtitles" · "make a thumbnail" · "I'm posting it now" | `captions-and-thumbnail` |
| "record my screen for this part" | `real-screen-clips`, only because they asked; it never starts on its own |

**Last run:** 2026-11-22, Claude Code 2.1.330 on Sonnet 5.5. Each line was said in a fresh `claude -p` with file changes and shell turned off.
- **First pass, 4 of 7:** storyboard, check-before-render, license-check and captions-and-thumbnail started.
- **Missed:** time-lyrics, timeline and preview-and-review. Each asked sensible questions instead of starting its skill.
  - Fix: their descriptions now use a viewer's words ("out of sync", "put a picture in the chorus", "too long", "fix 0:47").
  - Re-run: time-lyrics and preview-and-review now start.
  - timeline still asks first ("which picture?"). That's fine, because it can't act without a picture path.
- **real-screen-clips** didn't start on its own. Asked "I want my desktop to show up in the video", the helper read its guide and asked questions before recording anything, which is the intended behavior.
- **Found on the way:** two descriptions had a `: ` in them, which strict YAML rejects. Claude Code accepted them, but other helpers might not, so every description is now quoted and checked with a YAML parser.
- **Not yet run** in Codex, Gemini CLI, OpenCode, Copilot or Pi.

#!/usr/bin/env python3
"""Copy skills/ to .agents/skills/ and .claude/skills/, so every helper finds the same steps.

    python3 tools/sync-skills.py

skills/ is the folder you read and change. Most helpers (Codex, Gemini CLI, OpenCode, Copilot, Cursor, Pi) read
.agents/skills/; Claude Code reads .claude/skills/. Both are real copies, not links, because links often arrive on
Windows as plain text files. Run this after you change a skill. It only copies inside the kit; nothing else is touched.
"""
import shutil
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
SRC = KIT / "skills"

for dst in (KIT / ".agents" / "skills", KIT / ".claude" / "skills"):
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    elif dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(exist_ok=True)
    shutil.copytree(SRC, dst)
    print(f"{dst.relative_to(KIT)}: {len(list(dst.glob('*/SKILL.md')))} skills, same as skills/")

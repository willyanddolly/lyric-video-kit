---
name: real-screen-clips
description: "Record the person's own screen for a clip in their video (an app moving between screens, a panel opening, a key being pressed), with nothing private in it and their desktop left exactly as it was. Use when a lyric line is about something on their computer and they want the real thing."
license: MIT
compatibility: Linux with a Wayland or X11 recorder and PipeWire/PulseAudio; asks first, every time
disable-model-invocation: true
---

# Real screen clips

**Only when the person asks for it, every time.** Recording reads their screen. Close private windows first, and nothing leaves the computer.

A short recording of the real screen can be the best shot in the video. It also touches the person's own computer, so go slowly and ask first.

## Before recording
1. **Ask which screens you may use, every time,** and say how long (usually under 20 s). Never record a screen they're working on.
2. **Use an empty workspace** (a "room"). Check it's empty before starting; if it isn't, stop.
3. **Sound:** if the clip needs a player running, send its sound to a silent output made just for the recording (on PipeWire/PulseAudio: `pactl load-module module-null-sink`), never to their speakers or headphones. Remove it afterwards.
4. **Subtitles off:** if the clip plays a video, turn the player's subtitles off for the recording (in mpv: `--sid=no --sub-auto=no`); a player can load a subtitle file it finds next to the video, and it shows up in the shot.
5. **The app's own files** (its history, settings) live outside this project. Name each path to the person and ask before touching it; copy them into `build/backup/`, and put them back afterwards only after asking again, since they may have changed something in between.
6. **Clean names:** play a copy of the file with a plain name and no tags (`ffmpeg -map_metadata -1`), so their account name or file paths don't show.

## While recording
- Run the real action the way the shortcut does (the window manager's own command), not fake key presses.
- Log a timestamp for every action, so you can time the clip later (the recording usually starts about 1.4 s before your first action).
- If anything is off (focus moved, the wrong screen), stop. A missed take is cheap; a mess on their desktop isn't.

## After recording
- **Put everything back:** workspaces, focus, the cursor, the wallpaper, any bar or tray indicator, the app's files, the silent output.
- **Look at every frame**, transitions too, for anything private: account names, network names, IP addresses, device names, notifications, messages.
- **If something private shows, prefer your own copy over a blur.** Take a settled frame of the real panel and replace only the private text with made-up names in the same font, size and color (find the old text's ink box, size the font to it, paint the background over it, draw the new text). A wall of blur reads as broken; a copy reads as the real thing.
- Give the person the clip's path and a few stills, and ask before playing it.

## Common failures
| What you see | What to do |
|---|---|
| Focus moved or the wrong screen was recorded | Stop; a missed take is cheap. Put the desktop back exactly as it was |
| A name or network shows in a frame | Replace just that text in your own copy of the panel; a blur reads as broken |
| Sound plays on their speakers | Send it to a silent output made for the recording, then remove that output |

*Tested on: Arch Linux (Omarchy), Python 3.14, ffmpeg 9, in the recorded "Make One Tonight" session, 2026-11-20.*

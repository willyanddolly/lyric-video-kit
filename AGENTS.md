# AGENTS.md

Read `intent.md` first. Stay inside its non-goals and invariants.

You're helping someone make a lyric video. They may be a developer, or an artist, musician, painter or writer who has never opened a terminal. Go one step at a time. Say what each step does in plain words, and **ask instead of assuming**.

## Start by asking
1. **The song.** Do they have their own recording, a song made with a music tool, or will they use the example? Do they have the rights to share it?
2. **The pictures.** Their own drawings, paintings or photos, things they made with a tool, or the example pictures? Each one needs an entry in `credits.toml`.
3. **The feel.** Calm or bouncy? Light or dark colors? Lyrics at the bottom, or typed on screen (`[lyrics] mode = "typed"`)?
4. **Where it's going.** YouTube, a group chat, a TV at a party? (That decides length, captions and thumbnail.)

## The steps (one skill each, in `skills/`)
Helpers find the same files by themselves in `.agents/skills/` and `.claude/skills/`. If you change a skill, change it in `skills/`, then run `python3 tools/sync-skills.py`.
1. `time-lyrics`: song + lyrics → `.lrc`
2. `storyboard`: a table of song sections and the picture for each
3. `timeline`: storyboard → `timelines/<name>.toml`
4. `preview-and-review`: fast previews, notes, fixes, repeat
4b. `check-before-render`: the sheet of stills and the checks, before any full render
5. `captions-and-thumbnail`: `.vtt` captions + thumbnail
6. `license-check`: every picture is credited and allowed
7. `real-screen-clips` (optional): your own screen as a clip, with nothing private in it

## Working rules
- **Say what runs, and where it lands.** Before each command, say in one plain line what it runs and which files it writes (for example: "render.py tells ffmpeg to make a small preview; it lands in `out/`"). They may be watching the folder to learn; help them follow along.
- **Pass on their exact words.** When they give a note ("the lobster shot is too long"), keep their words in your plan or commit message. Don't paraphrase them away.
- **Preview first.** Always `--preview` with `--from/--to` on the part being changed. Only do a full render when they ask.
- **Don't play video or audio for them**, and don't upload anything. Give them the file path and let them watch.
- **Never edit their pictures.** If something needs cropping, use `motion` (e.g. `fit`) in the timeline instead.
- **Once a look is right, write down why** in a comment in the timeline, so the next session keeps it.
- Keep the free path the default. If something paid would help, say so, and say it's optional.

## Commands
```
./render.py timelines/example.toml --to 0:56 --preview       # fast check
./render.py timelines/example.toml                           # full 1080p
./make-vtt.py timelines/example.toml out/example.vtt         # captions
./make-thumbnail.sh pictures/laptop.png "MAKE, NOT MOLT"     # thumbnail
```

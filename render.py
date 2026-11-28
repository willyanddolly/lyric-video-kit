#!/usr/bin/env python3
"""Render a lyric video from a timeline file (song + timed lyrics + pictures).

    ./render.py timelines/example.toml                       # full 1080p render
    ./render.py timelines/example.toml --preview             # 540p, fast
    ./render.py timelines/example.toml --to 0:56 --preview   # just the first 56 s
    ./render.py timelines/example.toml --from 1:00 --to 1:30 --fade 1.5 --out out/x.mp4

Stdlib + ffmpeg only. Each shot is rendered to build/ once and cached by its
parameters, so editing one shot only re-renders that shot.
"""
import argparse, hashlib, json, random, re, subprocess, sys, tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
ALLOWED = {"public-domain", "cc0", "mit", "cc-by", "own-ai", "own"}
T = 1.0  # crossfade length, seconds


def parse_time(v, lrc):
    """Seconds from a float, 'm:ss.xx', or 'L<n>' (lrc line n, 1-based, 0.4 s early)."""
    if isinstance(v, (int, float)):
        return float(v)
    if v.startswith("L"):
        return max(0.0, lrc[int(v[1:]) - 1][0] - 0.4)
    if ":" not in v:
        return float(v)
    m, s = v.split(":")
    return int(m) * 60 + float(s)


def read_lrc(path):
    out = []
    for line in Path(path).read_text().splitlines():
        for stamp in re.findall(r"\[(\d+):(\d+\.\d+)\]", line):
            out.append((int(stamp[0]) * 60 + float(stamp[1]), re.sub(r"\[[^\]]*\]", "", line).strip()))
    return sorted(out)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(r.stdout)


def typing_time(s, e, n):
    """How long the typist takes to type n characters into a line shown from s to e."""
    return max(0.6, min(0.75 * (e - s), 0.07 * n + 0.3, 5.0))


def tail_audio(audio, tail):
    """The soundtrack with `tail` seconds of silence after the song, so end cards can play past it (2026-11-19)."""
    out = BUILD / f"tail-{tail:g}-{Path(audio).stem}.flac"
    if not out.exists() or out.stat().st_mtime < Path(audio).stat().st_mtime:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-af", f"apad=pad_dur={tail}", str(out)], check=True)
    return out


def loud_audio(audio, target):
    """Two-pass loudnorm to `target` LUFS, linear (no compression), true peak at most -1.5 dBTP (2026-11-19)."""
    out = BUILD / f"lufs{target:g}-{Path(audio).stem}.flac"
    if out.exists() and out.stat().st_mtime >= Path(audio).stat().st_mtime:
        return out
    probe = subprocess.run(["ffmpeg", "-v", "info", "-i", str(audio), "-af", f"loudnorm=I={target}:TP=-1.5:LRA=20:print_format=json",
                            "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    m = json.loads(probe[probe.rindex("{"):probe.rindex("}") + 1])
    af = (f"loudnorm=I={target}:TP=-1.5:LRA=20:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-af", af, str(out)], check=True)
    return out


def tick_wav(times, gain, total, path, rate=48000):
    """Typing sound: one short dry key click per character, made from noise (no samples)."""
    import array, math, wave
    rng = random.Random(7)
    out = array.array("h", bytes(2 * int(total * rate)))
    for t in times:
        g = gain * rng.uniform(0.75, 1.0)
        for i in range(int(0.014 * rate)):
            k = int(t * rate) + i
            if k < len(out):
                out[k] = int(32000 * g * rng.uniform(-1, 1) * 0.5 * math.exp(-i / (rate * 0.0018)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(out.tobytes())


def lead_audio(audio, lead, ticks=(), gain=0.35):
    """The song with `lead` seconds of silence in front (room for setup lines), with key ticks over it."""
    # the song's size and time are in the key, so a new take never reuses the old cached file
    st = Path(audio).stat()
    key = hashlib.sha1(json.dumps([round(t, 4) for t in ticks] + [gain, st.st_size, st.st_mtime_ns]).encode()).hexdigest()[:8]
    out = BUILD / f"lead-{lead:g}-{key}-{audio.stem}.flac"
    if not out.exists():
        ms = int(lead * 1000)
        if not ticks:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-af", f"adelay={ms}:all=1",
                            str(out)], check=True)
            return out
        wav = BUILD / f"ticks-{key}.wav"
        tick_wav(ticks, gain, max(ticks) + 1, wav)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-i", str(wav), "-filter_complex",
                        f"[0:a]adelay={ms}:all=1[s];[1:a]aformat=channel_layouts=stereo[t];"
                        "[s][t]amix=inputs=2:duration=first:normalize=0", str(out)], check=True)
    return out


def typing_ticks(cfg, lrc):
    """Key times for the typed setup lines (the [[text]] setup before the song), skipping spaces."""
    times = []
    for x in cfg.get("text", []):
        s, e = parse_time(x["start"], lrc), parse_time(x["end"], lrc) - 0.05
        flat = " ".join(x["text"].split())
        typing = typing_time(s, e, len(flat))
        times += [s + typing * k / len(flat) for k, c in enumerate(flat) if c != " "]
    return times


# A timeline is read like a program: its values go into ffmpeg's filters. These checks keep a shared
# timeline to colors, transition names, a short list of picture adjustments and files inside this folder,
# so it can't make ffmpeg read or write other files (security review, 2026-11-27).
HEX = re.compile(r"^#?[0-9A-Fa-f]{6}$")
GRADE_OK = {"eq", "curves", "colorbalance", "hue", "vignette", "gblur", "boxblur", "noise", "colorchannelmixer",
            "colortemperature", "vibrance", "unsharp", "hflip", "vflip", "negate", "format", "fade"}
GRADE_BAD = re.compile(r"file|movie|result|sendcmd|zmq|[;\[\]]", re.I)


def inside(rel, what):
    """a path from the timeline, kept inside this folder"""
    p = (ROOT / rel).resolve()
    if not p.is_relative_to(ROOT):
        sys.exit(f"{what} must be a file inside this folder (copy it in): {rel}")
    return p


def check_timeline(cfg):
    st = cfg.get("style", {})
    for k in ("fg", "accent", "bg", "ink", "paper"):
        if k in st and not HEX.match(str(st[k])):
            sys.exit(f"style.{k} must be a color like #F7F2E8, not {st[k]!r}")
    if st.get("fontfile") and not re.match(r"^[\w./~ -]+$", st["fontfile"]):
        sys.exit("style.fontfile may use only letters, digits, spaces and . / ~ - _")
    for sh in cfg.get("shot", []):
        if not re.match(r"^[a-z0-9]+$", str(sh.get("transition", "fade"))):
            sys.exit(f"transition must be an ffmpeg xfade name like slideleft, not {sh.get('transition')!r}")
        g = str(sh.get("grade", ""))
        if g:
            names = [part.split("=", 1)[0].strip() for part in g.split(",")]
            if GRADE_BAD.search(g) or not all(n in GRADE_OK for n in names):
                sys.exit(f"grade may use only these filters: {', '.join(sorted(GRADE_OK))} (got {g!r})")
        a = str(sh.get("asset", ""))
        if not a.startswith(("card:", "gen:")):
            inside(a, "a shot's asset")


def font_file(st):
    """The bold font file for title cards: style.fontfile if set, else whatever fontconfig picks."""
    if st.get("fontfile"):
        return str(Path(st["fontfile"]).expanduser())
    r = subprocess.run(["fc-match", "-f", "%{file}", f"{st.get('font', 'monospace')}:bold"],
                       capture_output=True, text=True)
    return r.stdout.strip() or "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf"


def ass_color(hex_rgb, alpha="00"):
    h = hex_rgb.lstrip("#")
    return f"&H{alpha}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def ass_time(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def typed_events(cfg, lrc, extra):
    """Someone types every line into a box, top left, a letter at a time, cursor and all."""
    st = cfg["style"]
    ink = ass_color(st.get("ink", "#1E1B18"))
    fs, adv, lh = 48, 48 * 18.02 / 40, 60           # JetBrains Mono, measured in libass
    x0, y0, padx, pady, maxc = 56, 46, 24, 16, 32
    lines = [(s, (lrc[i + 1][0] if i + 1 < len(lrc) else s + 6), text, 7.5) for i, (s, text) in enumerate(lrc)]
    lines += [(parse_time(x["start"], lrc), parse_time(x["end"], lrc), x["text"], 99) for x in extra]
    ev = []
    for s, nxt, text, cap in sorted(lines):  # lyric lines hold at most 7.5 s; setup lines their full time
        e = min(nxt - 0.05, s + cap)
        rows, cur = [], ""
        for w in text.split():
            if cur and len(cur) + 1 + len(w) > maxc:
                rows.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        rows.append(cur)
        bw = (max(len(r) for r in rows) + 1) * adv + 2 * padx
        bh = len(rows) * lh + 2 * pady
        box = f"{{\\an7\\pos({x0},{y0})\\bord4\\shad0\\1c&HFFFFFF&\\3c{ink}&\\p1}}m 0 0 l {bw:.0f} 0 {bw:.0f} {bh:.0f} 0 {bh:.0f}{{\\p0}}"
        ev.append((0, s, e, "Typed", box))
        flat = "\n".join(rows)
        n = len(flat)
        typing = typing_time(s, e, n)
        def shown(k, cursor=True):
            return flat[:k].replace("\n", "\\N") + ("\u2502" if cursor else "")
        for k in range(1, n + 1):
            a, b = s + typing * (k - 1) / n, s + typing * k / n
            ev.append((1, a, b, "Typed", f"{{\\an7\\pos({x0 + padx},{y0 + pady})}}{shown(k)}"))
        t, on = s + typing, True
        while t < e:  # blink the cursor once the line is typed
            ev.append((1, t, min(t + 0.5, e), "Typed", f"{{\\an7\\pos({x0 + padx},{y0 + pady})}}{shown(n, on)}"))
            t, on = t + 0.5, not on
    return ev


def write_ass(cfg, lrc, t0, t1, path, windows=()):
    st = cfg["style"]
    fg, ac, bg = ass_color(st["fg"]), ass_color(st["accent"]), ass_color(st["bg"], "40")
    ink, paper = ass_color(st.get("ink", "#1E1B18")), ass_color(st.get("paper", "#F7F2E8"))
    font = st.get("font", "monospace")
    margin = cfg.get("visualizer", {}).get("height", 0) + 80
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
YCbCr Matrix: None

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sung,{font},58,{fg},{fg},{bg},{bg},1,0,0,0,100,100,0,0,1,3,2,2,120,120,{margin},1
Style: Spoken,{font},54,{ac},{ac},{bg},{bg},0,1,0,0,100,100,0,0,1,3,2,2,120,120,{margin},1
Style: Typed,{font},48,{ink},{ink},{ink},{ink},0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: SungTop,{font},58,{fg},{fg},{bg},{bg},1,0,0,0,100,100,0,0,1,3,2,8,120,120,70,1
Style: SungInk,{font},58,{ink},{ink},{paper},{paper},1,0,0,0,100,100,0,0,1,4,0,2,120,120,{margin},1
Style: SungInkLow,{font},52,{ink},{ink},{paper},{paper},1,0,0,0,100,100,0,0,1,4,0,2,120,120,24,1
Style: SungInkTop,{font},58,{ink},{ink},{paper},{paper},1,0,0,0,100,100,0,0,1,4,0,8,120,120,70,1
Style: Title,{font},96,{ac},{ac},{bg},{bg},1,0,0,0,100,100,2,0,1,4,3,5,120,120,0,1
Style: Sub,{font},44,{fg},{fg},{bg},{bg},0,0,0,0,100,100,2,0,1,3,2,5,120,120,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    spoken = [(parse_time(a, lrc), parse_time(b, lrc)) for a, b in cfg.get("lyrics", {}).get("spoken", [])]
    events = []
    for i, (s, text) in enumerate(lrc):
        nxt = lrc[i + 1][0] if i + 1 < len(lrc) else s + 6
        e = min(nxt - 0.05, s + 7.5)
        style = "Spoken" if any(a <= s < b for a, b in spoken) else "Sung"
        for a, b, mode in windows:  # per-shot override for light art, e.g. lyrics = "ink-top"
            if a <= s < b:
                style = {"top": "SungTop", "ink": "SungInk", "ink-top": "SungInkTop", "ink-low": "SungInkLow"}.get(mode, style)
        events.append((s, e, style, text))
    for tx in cfg.get("text", []):
        events.append((parse_time(tx["start"], lrc), parse_time(tx["end"], lrc), tx.get("style", "Title"), tx["text"]))
    if cfg.get("lyrics", {}).get("mode") == "typed":
        events = typed_events(cfg, lrc, cfg.get("text", []))
        lines = []
        for layer, s, e, style, text in events:
            if e <= t0 or s >= t1:
                continue
            lines.append(f"Dialogue: {layer},{ass_time(s - t0)},{ass_time(min(e, t1) - t0)},{style},,0,0,0,,{text}")
        path.write_text(head + "\n".join(lines) + "\n")
        return
    lines = []
    for s, e, style, text in events:
        if e <= t0 or s >= t1:
            continue
        text = text.replace("\n", "\\N")
        lines.append(f"Dialogue: 0,{ass_time(s - t0)},{ass_time(min(e, t1) - t0)},{style},,0,0,0,,{{\\fad(350,350)}}{text}")
    path.write_text(head + "\n".join(lines) + "\n")


def check_credits(shots):
    credits = tomllib.loads((ROOT / "credits.toml").read_text()) if (ROOT / "credits.toml").exists() else {}
    bad = []
    for sh in shots:
        a = sh["asset"]
        if a.startswith(("gen:", "card:")):
            continue
        c = credits.get(a)
        if not c or c.get("license") not in ALLOWED:
            bad.append(f"{a}: {'no credits.toml entry' if not c else 'license ' + repr(c.get('license'))}")
        elif not (ROOT / a).exists():
            bad.append(f"{a}: file missing")
    if bad:
        sys.exit("Refusing to render, asset problems:\n  " + "\n  ".join(bad))
    used = sorted({sh["asset"] for sh in shots if sh["asset"] in credits})
    out = ["Visual credits:"]
    for a in used:
        c = credits[a]
        if c.get("attribution"):
            known = ("CC", "MIT", "own")
            lic = "" if any(k in c["attribution"] for k in known) or c["license"] == "public-domain" \
                else f" ({c['license'].upper()})"
            line = f"- {c['attribution']}{lic} {c.get('source', '')}".rstrip()
            if line not in out:
                out.append(line)
    out.append("Images cropped, scaled, panned and overlaid with text; changes made from the originals.")
    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "out" / "credits.txt").write_text("\n".join(out) + "\n")


def gen_source(name, w, h, st):
    """Generated stand-in stills, so a timeline renders before any assets exist."""
    p = BUILD / f"gen-{name}-{w}x{h}.png"
    if p.exists():
        return p
    bg = st["bg"].lstrip("#")
    if name == "starfield":
        rng, W, H = random.Random(42), w * 2, h * 2
        px = bytearray(W * H)
        for _ in range(W * H // 900):
            x, y = rng.randrange(W - 1), rng.randrange(H - 1)
            v = int(255 * rng.random() ** 2.5)
            px[y * W + x] = max(px[y * W + x], v)
            if v > 200:  # bright stars get a 2x2 core
                for d in (1, W, W + 1):
                    px[y * W + x + d] = v
        pgm = BUILD / f"gen-starfield-{w}x{h}.pgm"
        pgm.write_bytes(f"P5 {W} {H} 255\n".encode() + bytes(px))
        src = ["-i", str(pgm)]
        vf = ("format=rgb24,split[a][b];[b]gblur=sigma=4,curves=all='0/0 0.1/0.7 1/1'[g];"
              "[a][g]blend=all_mode=screen,colorbalance=bs=0.08:rs=-0.02")
    elif name == "nebula":
        ac = st["accent"].lstrip("#")
        src = ["-f", "lavfi", "-i", f"gradients=s={w * 2}x{h * 2}:c0=0x{bg}:c1=0x{ac}:c2=0x2a1040:c3=0x{bg}:"
               f"nb_colors=4:x0={w // 3}:y0={h}:x1={w * 2}:y1={h // 2}:seed=7"]
        vf = "gblur=sigma=60,eq=saturation=1.2:brightness=-0.05,noise=alls=6:allf=t"
    else:
        sys.exit(f"unknown generator gen:{name}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-vf", vf,
                    "-frames:v", "1", str(p)], check=True)
    return p


def motion_filter(motion, frames, w, h, paper="F7F2E8"):
    W, H = w * 3, h * 3
    if motion in ("fit", "fit-right"):
        n = max(frames - 1, 1)
        if motion == "fit":  # whole strip, centered with a margin
            base = f"scale={W * 0.94:.0f}:{H * 0.94:.0f}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x{paper}"
        else:  # one panel on the right; the left column of paper stays clear for typed lines
            base = f"scale=-2:{H * 0.94:.0f},pad={W}:{H}:ow-iw-{W * 0.03:.0f}:(oh-ih)/2:color=0x{paper}"
        return (f"{base},setsar=1,zoompan=z='1+0.04*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"
                f":d={frames}:s={w}x{h}:fps=30")
    cover = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
    n = max(frames - 1, 1)
    z = {"kenburns": f"1+0.12*on/{n}", "kenburns-out": f"1.12-0.12*on/{n}"}.get(motion, "1.12")
    x = {"pan-left": f"(iw-iw/zoom)*(1-on/{n})", "pan-right": f"(iw-iw/zoom)*on/{n}"}.get(motion, "iw/2-iw/zoom/2")
    if motion == "still":
        z, x = "1", "0"
    return f"{cover},zoompan=z='{z}':x='{x}':y='ih/2-ih/zoom/2':d={frames}:s={w}x{h}:fps=30"


def render_shot(sh, length, w, h, cfg, enc):
    a, motion = sh["asset"], sh.get("motion", "kenburns")
    frames = round(length * 30)
    # the asset file's size and time are in the key, so a rebuilt asset at the same path is never served from the old cache (2026-11-19)
    src = ROOT / a
    stamp = [src.stat().st_size, src.stat().st_mtime_ns] if not a.startswith(("card:", "gen:")) and src.exists() else []
    key = hashlib.sha1(json.dumps([sh, round(length, 3), w, h, cfg["style"], enc, stamp]).encode()).hexdigest()[:12]
    out = BUILD / f"shot-{key}.mp4"
    if out.exists():
        return out
    st = cfg["style"]
    grade = sh.get("grade", "")
    post = f",{grade}" if grade else ""
    if a.startswith("card:"):
        text = a[5:].replace("\\", "\\\\").replace(":", r"\:").replace("'", "’")
        fs = int(h * sh.get("size", 0.11))
        src = ["-f", "lavfi", "-i", f"color=c=0x{st['bg'].lstrip('#')}:s={w}x{h}:r=30"]
        vf = (f"drawtext=fontfile='{font_file(st)}':expansion=none:text='{text}':"
              f"fontcolor=0x{st['accent'].lstrip('#')}:fontsize={fs}:x=(w-tw)/2:y=(h-th)/2{post}")
    elif a.startswith("gen:") or Path(a).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        img = gen_source(a[4:], w, h, st) if a.startswith("gen:") else ROOT / a
        src = ["-loop", "1", "-framerate", "30", "-i", str(img)]
        vf = motion_filter(motion, frames, w, h) + post
    else:
        speed = sh.get("speed", 1.0)
        src = ["-stream_loop", "-1", "-i", str(ROOT / a)]
        vf = (f"setpts=PTS/{speed},fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,"
              f"crop={w}:{h},setsar=1{post}")
    cmd = ["ffmpeg", "-v", "error", "-y", *src, "-vf", vf + ",format=yuv420p", "-frames:v", str(frames),
           "-an", *enc, "-f", "mp4", str(out) + ".part"]
    subprocess.run(cmd, check=True)
    Path(str(out) + ".part").rename(out)  # atomic: an interrupted render never leaves a bad cache entry
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("--preview", action="store_true", help="960x540, fast encode")
    ap.add_argument("--from", dest="t0", default="0:00")
    ap.add_argument("--to", dest="t1")
    ap.add_argument("--fade", type=float, default=0.0, help="fade video+audio in/out, seconds")
    ap.add_argument("--out")
    args = ap.parse_args()

    tl = Path(args.timeline).resolve()
    cfg = tomllib.loads(tl.read_text())
    check_timeline(cfg)
    audio = inside(cfg["video"]["audio"], "video.audio")
    lrc = read_lrc(inside(cfg["video"]["lyrics"], "video.lyrics"))
    if cfg.get("lyrics", {}).get("typed"):  # the typist's own spelling of each line; timing stays the song's
        typed = read_lrc(inside(cfg["lyrics"]["typed"], "lyrics.typed"))
        if [round(s, 2) for s, _ in typed] != [round(s, 2) for s, _ in lrc]:
            sys.exit("lyrics.typed must have the same timestamps as video.lyrics")
        lrc = [(s, t) for (s, _), (_, t) in zip(lrc, typed)]
    BUILD.mkdir(exist_ok=True)
    lead = cfg["video"].get("lead", 0.0)  # timeline times are video times; the .lrc shifts by lead
    if lead:
        BUILD.mkdir(exist_ok=True)
        ticks = typing_ticks(cfg, lrc) if cfg.get("lyrics", {}).get("mode") == "typed" else ()
        audio = lead_audio(audio, lead, ticks, cfg["video"].get("ticks", 0.35))
        lrc = [(s + lead, text) for s, text in lrc]
    # tail: seconds of silence after the song, e.g. for end cards
    if cfg["video"].get("tail"):
        BUILD.mkdir(exist_ok=True)
        audio = tail_audio(audio, cfg["video"]["tail"])
    # lufs: e.g. -14, a two-pass loudnorm of the whole soundtrack
    if cfg["video"].get("lufs") is not None:
        BUILD.mkdir(exist_ok=True)
        audio = loud_audio(audio, cfg["video"]["lufs"])
    total = duration(audio)
    t0 = parse_time(args.t0, lrc)
    t1 = min(parse_time(args.t1, lrc), total) if args.t1 else total
    w, h = (960, 540) if args.preview else (1920, 1080)
    enc = (["-c:v", "libx264", "-preset", "ultrafast", "-crf", "23"] if args.preview
           else ["-c:v", "libx264", "-preset", "medium", "-crf", "16"])

    shots = sorted(cfg["shot"], key=lambda s: parse_time(s["start"], lrc))
    check_credits(shots)
    starts = [parse_time(s["start"], lrc) for s in shots] + [total]
    # Shots overlapping the window, clipped to it, in window-relative time.
    seg = []
    for sh, s, e in zip(shots, starts, starts[1:]):
        s, e = max(s, t0), min(e, t1)
        if e > s:
            seg.append((sh, s - t0, e - t0))
    span = t1 - t0
    lengths = [e - s + (T if i < len(seg) - 1 else 0) for i, (_, s, e) in enumerate(seg)]
    # a video clip shorter than its shot (plus the crossfade) loops back to its start: say so (a title card bled back in one of our videos, 2026-11-19)
    for (sh, s, e), n in zip(seg, lengths):
        a = sh["asset"]
        if not a.startswith(("card:", "gen:")) and Path(a).suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            d = duration(ROOT / a)
            if d < n - 0.02:
                print(f"  WARNING: {a} is {d:.2f} s but its shot needs {n:.2f} s with the crossfade: it will loop")
    with ThreadPoolExecutor(max_workers=4) as ex:
        clips = list(ex.map(lambda p: render_shot(p[0][0], p[1], w, h, cfg, enc), zip(seg, lengths)))

    ass = BUILD / f"{tl.stem}-{int(t0)}-{int(t1)}.ass"
    windows = [(s, e, sh["lyrics"]) for sh, s, e in zip(shots, starts, starts[1:]) if "lyrics" in sh]
    write_ass(cfg, lrc, t0, t1, ass, windows)

    inputs = []
    for c in clips:
        inputs += ["-i", str(c)]
    inputs += ["-ss", f"{t0:.3f}", "-t", f"{span:.3f}", "-i", str(audio)]
    ai = len(clips)
    fg = []
    prev = "[0:v]"
    for i in range(1, len(clips)):
        sh = seg[i][0]
        fg.append(f"{prev}[{i}:v]xfade=transition={sh.get('transition', 'fade')}:duration={T}:offset={seg[i][1]:.3f}[x{i}]")
        prev = f"[x{i}]"

    viz = cfg.get("visualizer", {})
    ac = cfg["style"]["accent"].lstrip("#")
    fg.append(f"[{ai}:a]asplit=3[va][vb][vc0]")
    if viz.get("height"):
        vh = int(viz["height"] * h / 1080)
        fg.append(f"[va]aformat=channel_layouts=mono,showfreqs=s={w}x{vh}:mode=bar:ascale=cbrt:fscale=log:"
                  f"win_size=2048:colors=0x{ac}:averaging=3,fps=30,"
                  f"format=rgba,colorkey=black:0.12:0.05[bars]")
        fg.append(f"{prev}[bars]overlay=0:H-h[vz]")
        prev = "[vz]"
    else:
        fg.append("[va]anullsink")
    full = [(parse_time(a, lrc) - t0, parse_time(b, lrc) - t0) for a, b in viz.get("full", [])]
    full = [(a, b) for a, b in full if b > 0 and a < span]
    if full:
        en = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in full)
        fg.append(f"[vb]showcqt=s={w}x{h}:fps=30:sono_h=0:axis_h=0:bar_g=3:cscheme=1|0.62|0.04|1|0.45|0.1,"
                  f"format=rgba,colorkey=black:0.12:0.05[cqt]")
        fg.append(f"{prev}[cqt]overlay=0:0:enable='{en}'[vc]")
        prev = "[vc]"
    else:
        fg.append("[vb]anullsink")
    subs = str(ass).replace(":", r"\:").replace("'", r"\'")
    last = f"{prev}format=rgb24,subtitles='{subs}':fontsdir='{Path(font_file(cfg['style'])).parent}'"  # RGB: whites stay white
    afilt = "anull"
    if args.fade:
        f = args.fade
        last += f",fade=t=in:d={f},fade=t=out:st={span - f:.3f}:d={f}"
        afilt = f"afade=t=in:d={f},afade=t=out:st={span - f:.3f}:d={f}"
    fg.append(last + ",format=yuv420p[vout]")
    fg.append(f"[vc0]{afilt}[aout]")

    (ROOT / "out").mkdir(exist_ok=True)
    out = Path(args.out) if args.out else ROOT / "out" / f"{tl.stem}{'-preview' if args.preview else ''}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-stats", "-y", *inputs, "-filter_complex", ";".join(fg),
           "-map", "[vout]", "-map", "[aout]", *enc, "-r", "30",
           "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-t", f"{span:.3f}", str(out)]
    subprocess.run(cmd, check=True)
    print(out)


if __name__ == "__main__":
    main()

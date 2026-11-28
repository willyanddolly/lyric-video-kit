# What it costs

**To run the kit:** nothing beyond what you already have. Python 3.11+, ffmpeg, and (for timing) a local Whisper model of about 500 MB, downloaded once. No GPU, cloud or subscription.

**Tested versions (2026-11-22):** Python 3.14, ffmpeg 9, faster-whisper 1.2.1, numpy 2.5.5, Whisper model `small.en` at revision `d1d751a`. The timing command pins these, so your copy runs the same ones.

**Measured on our laptop (2026-11-10):**
- Timing a 2:47 song with Whisper `small.en` on the CPU: ~17 s
- Rendering the 56 s demo as a 540p preview: ~5 s

**The song:** your own recording costs nothing. The example song was made with a paid Suno plan.

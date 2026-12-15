# AI IT NEWS (`/it-roast-news`)

An Antigravity AI skill that turns **real, live IT & AI sector news** into **30-second 4:3 (`1440x1080` @ 60fps) Fireship-style roast reels** with:

- **Live Multi-Source Tech Data:** Fetches real stories from Hacker News, Lobsters, Reddit (`r/programming`, `r/technology`), Ars Technica, and TechCrunch (`scripts/it_roast.py fetch`).
- **Local Fireship Voice Clone:** Synthesizes narration using `mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16` on Apple Silicon MLX (`scripts/it_roast.py tts`).
- **macOS 26.2 Liquid Glass Broadcast Chyron:** Native SwiftUI `ImageRenderer` (`scripts/ChyronRenderer.swift`) with transparent Valrend branding, `Capsule()` pills, `0.20s` alpha fade transitions, and `VOICE: FIRESHIP` credit.
- **Whisper + Syllable-Synced Captions:** `Open Sans` Golden Ratio 1–3 word editorial captions (capitalized first letter) synced to Whisper + `silencedetect` speech boundaries (`scripts/build_hrl_reel.py`).
- **Autonomous Daily Instagram & LinkedIn Publishing + Cleanup:** Publishes/schedules across the 4 global viral slots (`14:00 UTC`, `17:00 UTC`, `21:00 UTC`, `03:30 UTC`) on `@valrendglobal` (Instagram Reels `Original` aspect ratio) and the Valrend LinkedIn Company Page (`143684970/admin/dashboard` via Safari + `osascript`), then discards local `.mp4`/`.wav`/B-roll files via `scripts/it_roast.py cleanup` to keep disk space clear.

## Install as an Antigravity Skill

```bash
git clone https://github.com/hrlpavan/it-roast-news.git ~/.gemini/config/skills/it-roast-news
```

Then invoke `/it-roast-news` in any conversation.

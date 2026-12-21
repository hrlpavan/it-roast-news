# AI IT NEWS (`/it-roast-news`)

An Antigravity AI skill that turns **real, live IT & AI sector news** into **30-second 4:3 (`1440x1080` @ 60fps) Fireship-style roast reels** with:

- **Live Multi-Source Tech Data:** Fetches real stories from Hacker News, Lobsters, Reddit (`r/programming`, `r/technology`), Ars Technica, and TechCrunch (`scripts/it_roast.py fetch`).
- **Local Fireship Voice Clone:** Synthesizes narration using `mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16` on Apple Silicon MLX (`scripts/it_roast.py tts`).
- **macOS 26.2 Liquid Glass Broadcast Chyron:** Native SwiftUI `ImageRenderer` (`scripts/ChyronRenderer.swift`) with transparent Valrend branding, `Capsule()` pills, `0.20s` alpha fade transitions, and `VOICE: FIRESHIP` credit.
- **Whisper + Syllable-Synced Captions:** `Open Sans` Golden Ratio 1–3 word editorial captions (capitalized first letter) synced to Whisper + `silencedetect` speech boundaries (`scripts/build_hrl_reel.py`).
- **7-Slot Daily All-Platform Publishing + Verify-Before-Discard:** Publishes/schedules **Poster first, then Reel** across 7 daily IST slots (`06:30`, `07:30`, `08:30`, `13:00`, `19:00`, `20:30`, `22:00 IST`) on Instagram (`@valrendglobal`), LinkedIn Company Page (`143684970`), and Threads (`@hrl_pavan07`) via Safari, plus X (`@ValrendGlobal`) via Built-in Browser, cross-verifying every upload before discarding `.mp4`/`.wav`/B-roll files. See [EFFICIENCY_RUNBOOK.md](./EFFICIENCY_RUNBOOK.md) for fast automation rules.

## Network Wire

```mermaid
flowchart LR
    SRC["it_roast.py fetch --limit 12\nAll IT Domains · Primary URLs"] --> WAVES["7 Daily Slots (IST)\n3 Morning · 1 Lunch · 3 Evening"]
    WAVES --> ORD["1st: 4:5 Poster -> 2nd: 4:3 Reel"]
    ORD --> SAF["Safari: IG · LinkedIn Co · Threads"]
    ORD --> BIB["Built-in Browser: X"]
    SAF & BIB --> VER["Cross-Verify Live / Scheduled URLs"]
    VER --> LED["Update posts_ledger.json (localhost:8787)"]
    LED --> CLN["Discard .mp4 / .wav / B-roll"]
    CLN --> GIT["Push daily_logs to GitHub"]
```

## Install as an Antigravity Skill

```bash
git clone https://github.com/hrlpavan/it-roast-news.git ~/.gemini/config/skills/it-roast-news
```

Then invoke `/it-roast-news` in any conversation.

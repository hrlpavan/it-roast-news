---
name: it-roast-news
description: Daily 30-second AI IT NEWS roast channel powered by real multi-source tech data (Hacker News, Lobsters, Reddit, Ars Technica, TechCrunch), a local Fireship MLX voice clone, SwiftUI macOS 26.2 Liquid Glass chyrons, and Instagram Reels publishing. Trigger with /it-roast-news or when asked to make a daily AI IT NEWS video.
command: /it-roast-news
---

# AI IT NEWS (`/it-roast-news`)

Turn **real, verified global IT & AI news** into punchy **30-second 4:3 (`1440x1080` @ 60fps) roast reels** narrated by your local Fireship voice clone (`mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16`) with a native SwiftUI macOS 26.2 Liquid Glass broadcast chyron.

## Environment & Assets
- **Skill dir:** `/Users/pavankumars/.gemini/config/skills/it-roast-news`
- **Pipeline script:** `/Users/pavankumars/.gemini/config/skills/it-roast-news/scripts/it_roast.py`
- **SwiftUI Chyron Renderer:** `/Users/pavankumars/.gemini/config/skills/it-roast-news/scripts/ChyronRenderer.swift`
- **4:3 Reel Compositor:** `/Users/pavankumars/.gemini/config/skills/it-roast-news/scripts/build_hrl_reel.py`
- **Fireship reference audio:** `/Users/pavankumars/.gemini/config/skills/it-roast-news/assets/fireship_ref.wav`
- **Transparent Valrend logo:** `/Users/pavankumars/.gemini/config/skills/it-roast-news/assets/valrend_logo_clean.png`
- **Python venv (MLX + Qwen3-TTS + Whisper):** `/Users/pavankumars/.gemini/antigravity/scratch/voicebox/backend/venv/bin/python`
- **Output directory (default):** `/Users/pavankumars/.gemini/antigravity/scratch/it-roast-news/output`

## Accuracy, Design & Editing Rules (MANDATORY)
1. **Zero Hallucinated Data:** Every company name, version number, outage stat, valuation, or benchmark in the script MUST come from the live `fetch` output or a verified source URL read in the current session.
2. **30-Second Pacing (`75–85` words):**
   - **0–4s (Hook):** Deadpan or sarcastic cold open naming the real event/company.
   - **4–22s (Verified Facts + Roast):** 2–3 crisp sentences with exact numbers/details from the fetched story + dry developer humor.
   - **22–30s (Punchline):** Short, memorable closer.
3. **4:3 Broadcast Visuals (Zero Green Screen, Zero Repeats):**
   - Render at **`1440x1080` @ 60fps** (`4:3`).
   - Use **8–10 unique, non-repeating movie/keynote/tech B-roll slices** downloaded via `yt-dlp --download-sections "*start-end"` (never green-screen templates, never AI slop).
   - Keep background cuts crisp (no `zoomin` warping on the HUD).
4. **macOS 26.2 Liquid Glass SwiftUI Chyron:**
   - Render overlays with `ChyronRenderer.swift` (`swiftc -O -parse-as-library`):
     - **Top-right `Capsule()` pill:** `AI IT NEWS  •  LIVE DATA  •  VOICE: FIRESHIP` (ultra-translucent glass).
     - **Lower-third Apple HIG stack:** Flush-aligned `Capsule()` topic tab (`BREAKING NEWS`, `GITHUB DROP`, etc., zero status dot) + frosted pearl-glass `.continuous` bar with bold SF Pro headline and transparent Valrend logo (`valrend_logo_clean.png`).
   - Cross-dissolve chyron topic changes with a `0.20s` alpha fade (`fade=t=in/out:alpha=1`).
5. **Whisper-Anchored 1–3 Word Captions:**
   - Anchor sentence boundaries via `mlx_audio.stt` (`openai/whisper-base`) + `ffmpeg silencedetect`.
   - Use **1–3 word info-driven chunks** in `Open Sans` (`Spacing=-1.2`, zero outline/glow, `#FFFFFF` bold focal words, `#BCB8B2` lead-ins, **first letter always capitalized**), weighted by spoken syllable count.
6. **7-Slot Daily Viral Global Schedule & All-Platform Publishing (`Poster` First, Then `Reel`):**
   - **Order per slot:** Publish/schedule the **`4:5` Liquid Glass Poster** first, then the **`4:3` (`1440x1080` @ 60fps) Reel** (`Original` framing on Instagram Reels).
   - Write a **viral, relatable, trend-aligned caption** matched to the exact story angle and current dev/AI trend, with **zero em-dashes (`—`) or en-dashes (`–`)**, a comment-driving hook, and `Voice credit: Fireship` on Reels.
   - **7 Daily Viral Windows (`Asia/Kolkata`, fresh daily primary-source news across AI, Security, Cloud & Infra, Systems & OS, Languages & Frameworks, Hardware & Chips):**
     1. **Early Morning 1:** `06:30 AM IST` (`01:00 UTC`)
     2. **Early Morning 2:** `07:30 AM IST` (`02:00 UTC`)
     3. **Early Morning 3:** `08:30 AM IST` (`03:00 UTC`)
     4. **Lunch Break:** `01:00 PM IST` (`07:30 UTC`)
     5. **Evening 1:** `07:00 PM IST` (`13:30 UTC`)
     6. **Evening 2:** `08:30 PM IST` (`15:00 UTC`)
     7. **Evening 3:** `10:00 PM IST` (`16:30 UTC`)
   - **Active Platforms & Browser Routing:** Instagram (`@valrendglobal`), LinkedIn Company Page (`143684970`), and Threads (`@hrl_pavan07`) via **Safari**; X (`@ValrendGlobal`) via **Built-in Browser**. (Bluesky removed from active publishing. See [EFFICIENCY_RUNBOOK.md](./EFFICIENCY_RUNBOOK.md) for fast Safari automation, React handler rules, and B-roll checks.)
7. **Mandatory Cross-Verify-Before-Discard Disk Cleanup:**
   - **Never discard before cross-verifying:** Confirm the live or scheduled URL on every target platform first, then immediately **discard all rendered `.mp4`, `.wav`, `.ass`, and downloaded B-roll video files from disk** (`$PYTHON $SCRIPT cleanup --dir <work_dir>`) so local Mac storage stays clean.
8. **Immediate LinkedIn Company Page Cross-Post (`Safari` + `osascript`):**
   - **As soon as each Reel is uploaded to Instagram (`@valrendglobal`)**, immediately upload the **exact same `1440x1080` @ 60fps video and zero-em-dash info** to the **Valrend Global LinkedIn Company Page** admin dashboard: `https://www.linkedin.com/company/143684970/admin/dashboard/` (never on the personal profile).
   - Operate **Safari** via `osascript` (`do JavaScript` + macOS file chooser `Cmd+Shift+G` for the `.mp4` video upload) or the browser agent, and verify it appears on the Company Page before running `cleanup`.
9. **Daily GitHub Auto-Update (`hrlpavan/it-roast-news`):**
   - After verifying all Instagram & LinkedIn uploads for the day, write today's verified story links + Instagram Reel & LinkedIn Company Page URLs to `daily_logs/$(date +%F).md` inside `/Users/pavankumars/.gemini/config/skills/it-roast-news/`, then commit and push to `https://github.com/hrlpavan/it-roast-news` (`main`).

## Quick Execution
```bash
PYTHON=/Users/pavankumars/.gemini/antigravity/scratch/voicebox/backend/venv/bin/python
SCRIPT=/Users/pavankumars/.gemini/config/skills/it-roast-news/scripts/it_roast.py

# 1. Fetch live global IT & AI news
$PYTHON $SCRIPT fetch --limit 12 --out /tmp/it_news_digest.json

# 2. Generate Fireship voiceover
$PYTHON $SCRIPT tts --text "<75-85 WORD VERIFIED ROAST SCRIPT>" --out ./roast_voice.wav

# 3. Render SwiftUI chyrons (supports optional <chyron_jobs.json>) + 4:3 60fps reel
swiftc -O -parse-as-library /Users/pavankumars/.gemini/config/skills/it-roast-news/scripts/ChyronRenderer.swift -o /tmp/ChyronRenderer && /tmp/ChyronRenderer ./chyron_jobs.json
$PYTHON /Users/pavankumars/.gemini/config/skills/it-roast-news/scripts/build_hrl_reel.py

# 4. After Instagram upload/scheduling is verified, discard local videos to free space
$PYTHON $SCRIPT cleanup --dir /Users/pavankumars/.gemini/antigravity/scratch/it-roast-news/output
```

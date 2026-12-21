# IT Roast News — Efficiency & Reliability Runbook

Practical self-improvement rules learned from the 2026-12-21 Evening Wave run. Read this alongside `SKILL.md` before executing any wave so future runs stay fast, reliable, and retry-free.

## 1. Active Platform List (Bluesky Removed)
- **Safari (`do JavaScript`, lock-screen safe, `no_system_events: true`):**
  - Instagram (`@valrendglobal`)
  - LinkedIn Company Page (`143684970`)
  - Threads (`@hrl_pavan07`)
- **Built-in Browser (`webview_browser`):**
  - X (`@ValrendGlobal`) — note: unavailable when running headless/background without an open Hub window; mark as blocked and move on immediately instead of retrying.
- **Removed:** Bluesky (`@valrend.com`) is removed from active publishing. Do **not** open, post to, or retry Bluesky.

## 2. Fast Media Pipeline Rules
- **Separate TTS from `ffmpeg` encoding:** Generate all slot voiceovers (`roast_voice.wav`) in a single Python process that loads `Qwen3-TTS` once, *before* running `libx264` 1440×1080 @ 60fps encodes. Do not contend MLX with multi-threaded `ffmpeg`.
- **Validate B-roll clips immediately after `yt-dlp`:**
  - Any clip `< 50 KB` (e.g., `261B` failed `--download-sections` outputs) must be replaced right away before rendering starts.
  - Extract 4 candidate frames per slot and visually inspect them for watermarks (`www.Bandicam.com`, `MOVIECLIPS`, etc.) *before* building posters or reels.
- **Never skip primary source verification, fail fast on 403/405:**
  - `patreon.com`, `arstechnica.com`, and Reddit JSON endpoints frequently return `403`/`405` to `urllib`. Switch immediately to `search_web` when a primary URL blocks direct HTTP reads instead of retrying.

## 3. Safari Automation Rules (Zero Freezes, Zero Wasted Retries)
- **Always find Safari tabs dynamically by URL, never by index:** Tab indices shift after restarts or new tabs.
  ```applescript
  repeat with t in tabs of window 1
    set u to URL of t
    if u contains "instagram.com" and u does not contain "direct" then set igTab to t
    if u contains "threads" then set thTab to t
    if u contains "linkedin.com/company/143684970" then set liTab to t
  end repeat
  ```
- **Always activate the tab before decoding video blobs:** Safari throttles `URL.createObjectURL(file)` video metadata in background tabs. Run `set current tab of window 1 to targetTab` before injecting `.mp4` files.
- **Put all JS inside `.js` files and load via `read POSIX file ... as «class utf8»`:** Avoid inline escaping bugs (`\s`, `\"`) in AppleScript strings, and never name an AppleScript variable `st` (reserved conflict).
- **Avoid Safari `AppleEvent timed out (-1712)` freezes:**
  - **Never** call `set URL` on a Threads tab immediately after clicking `Post` on a video. That triggers Threads' `beforeunload` ("Leave page?") sheet, which freezes Safari's entire AppleEvent queue until `killall Safari`.
  - After clicking `Post` on a Threads video, wait **16–18 seconds** on the same page before navigating away or opening/reloading to read the live `/post/...` URL.

## 4. Verified Platform-Specific Upload Rules

### Instagram (`@valrendglobal`)
- **Always target `[role="dialog"] input[type="file"]`**, never `document.querySelector('input[type="file"]')`.
  - Profile pages already have a hidden `input[type="file"]` (`idx: 0`, `accept="image/jpeg"`) for profile photos. Using it turns videos into static JPEGs and hides `Schedule content`.
  - The Create modal input (`idx: 1`) accepts `video/mp4` and unlocks both `Original` framing and `Schedule content`.
- **Trigger React's fiber handler directly:** Find `__reactFiber*` on the dialog file input, walk `.return` until `memoizedProps.onFileChange`, and call `onFileChange(inp.files)`.
- **Framing:** Always open `Select Crop` and click `Original` (or `4:5` for posters) before `Next` -> `Next`.
- **Schedule time spinners (`Hours`, `Minutes`):** Standard `.value` setters are ignored. Toggle `input[aria-label="Schedule content"]`, then drive `onKeyDown` via `__reactProps*` (`keyCode: 38` UP / `40` DOWN) with a `40–50ms` `async` wait between ticks until `aria-valuenow` matches the target time.
- **Verification URL:** Check `https://www.instagram.com/scheduled_content/` to confirm scheduled times.

### LinkedIn Company Page (`143684970`)
- Open `Create` -> `Start a post` -> `Add media`, inject the file via `DataTransfer` + `change` event.
- **Poll for `Next` to become enabled** (up to ~18s) instead of using a fixed `delay 4` — 10–17 MB `.mp4` previews take longer to initialize.
- For scheduling: click `Schedule`, set `#share-post__scheduled-time` (e.g. `8:35 PM`) with `input`/`change`/`blur` events, click `Next`, then click `Schedule`.
- **Verification:** Check `Create` -> `Start a post` -> `Schedule` -> `View all scheduled posts` (or `admin/page-posts/published/` for live URNs). Always dismiss the modal afterward.

### Threads (`@hrl_pavan07`)
- Open `New thread` (fallback: `svg[aria-label="Create"]`), inject file via `DataTransfer`, and **invoke `inp[reactPropsKey].onChange()` directly**.
- Keep captions **≤ 490 characters** (Threads enforces a 500-char limit).
- After clicking `Post`, wait **16–18s** for background video upload completion *before* reloading `@hrl_pavan07` to capture the live `/post/...` URL.

## 5. Pre-Flight Checklist for Every Wave
1. Run `battery_guard.py --enforce` first (exit immediately if code `2`).
2. Fetch fresh news (`it_roast.py fetch --limit 12`), read primary sources (or `search_web` on `403`/`405`).
3. Generate all TTS `.wav` files in one batched model load before encoding `.mp4` reels.
4. Download B-roll clips, verify sizes (`> 50 KB`) and frames (zero watermarks) before rendering.
5. Publish/schedule **4:5 Poster first, then 4:3 60fps Reel** on Instagram, LinkedIn Company, Threads (Safari), and X (Built-in Browser, only if a Hub window is open).
6. Cross-verify every live/scheduled URL before running `it_roast.py cleanup`.
7. Update `posts_ledger.json` and `daily_logs/<date>.md`, then commit & push `hrlpavan/it-roast-news` (`main`).

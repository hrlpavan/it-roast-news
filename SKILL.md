---
name: it-roast-news
description: Daily 30-second IT & AI news roast channel powered by real multi-source tech data (Hacker News, Lobsters, Reddit, Ars Technica, TechCrunch) and a local Fireship MLX voice clone. Trigger with /it-roast-news or when asked to make a daily IT roast news video.
command: /it-roast-news
---

# IT Roast News (`/it-roast-news`)

Turn **real, verified daily IT & AI news** into punchy **30-second vertical roast videos** (`1080x1920`, `-16 LUFS`) narrated by your local Fireship voice clone (`mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16`).

## Environment & Assets
- **Skill dir:** `/Users/pavankumars/.gemini/config/skills/it-roast-news`
- **Pipeline script:** `/Users/pavankumars/.gemini/config/skills/it-roast-news/scripts/it_roast.py`
- **Fireship reference audio:** `/Users/pavankumars/.gemini/config/skills/it-roast-news/assets/fireship_ref.wav`
- **Python venv (MLX + Qwen3-TTS):** `/Users/pavankumars/.gemini/antigravity/scratch/voicebox/backend/venv/bin/python`
- **Output directory (default):** `/Users/pavankumars/.gemini/antigravity/scratch/it-roast-news/output`

## Accuracy & Script Rules (MANDATORY)
1. **Zero Hallucinated Data:** Every company name, version number, outage stat, valuation, or benchmark in the script MUST come from the live `fetch` output or a verified source URL read in the current session.
2. **30-Second Pacing (`75–85` words):**
   - **0–4s (Hook):** Deadpan or sarcastic cold open naming the real event/company.
   - **4–22s (Verified Facts + Roast):** 2–3 crisp sentences with exact numbers/details from the fetched story + dry developer humor.
   - **22–30s (Punchline):** Short, memorable closer that loops cleanly back to the hook.
3. **Pronunciation for TTS:** Write acronyms/numbers the way they're spoken when needed (e.g., `"GPT 5.2"`, `"1.2 billion dollars"`, `"Kubernetes"`). Avoid markdown, emojis, or URLs in the spoken script.

## Step-by-Step Execution

### 1. Fetch Live IT News
```bash
PYTHON=/Users/pavankumars/.gemini/antigravity/scratch/voicebox/backend/venv/bin/python
SCRIPT=/Users/pavankumars/.gemini/config/skills/it-roast-news/scripts/it_roast.py

$PYTHON $SCRIPT fetch --limit 6 --out /tmp/it_news_digest.json
```
Review the top stories across Hacker News, Lobsters, `r/programming`, `r/technology`, Ars Technica, and TechCrunch. Pick the juiciest, most verifiable story (or top 2–3 quick hits) and, if needed, fetch the article URL or use `search_web` to verify exact numbers before writing the script.

### 2. Generate the Fireship Voiceover
```bash
$PYTHON $SCRIPT tts \
  --text "<75-85 WORD VERIFIED ROAST SCRIPT>" \
  --out "$HOME/.gemini/antigravity/scratch/it-roast-news/output/roast_$(date +%F).wav"
```
Confirm the printed duration is **26–33 seconds**. If it's too long or short, tighten the script and re-run `tts`.

### 3. Render the 1080x1920 Video
```bash
$PYTHON $SCRIPT render \
  --audio "$HOME/.gemini/antigravity/scratch/it-roast-news/output/roast_$(date +%F).wav" \
  --headline "<SHORT 3-6 WORD HEADLINE>" \
  --text "<SAME SPOKEN SCRIPT>" \
  --out "$HOME/.gemini/antigravity/scratch/it-roast-news/output/roast_$(date +%F).mp4"
```
Optional: pass `--bg /path/to/background.mp4` (screen recording, terminal b-roll, or stock loop) to replace the default dark tech grid background.

### 4. Verify Before Delivering
Run `ffprobe` on the final `.mp4` to confirm non-zero video + audio streams and `26–33s` duration, then share the file link and the exact source URLs used for fact-checking.

#!/usr/bin/env python3
"""Daily 30-second IT Roast News pipeline (live data -> Fireship voice clone -> MP4)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
REF_AUDIO = SKILL_DIR / "assets" / "fireship_ref.wav"
REF_TEXT = (
    "Last week, it looked like it was so over for OpenAI after the disappointing "
    "release of GPT 6.2, followed by Google's banger of Gemini Neon and "
    "Anthropic's trillion dollar IPO."
)
FFMPEG = "/Users/pavankumars/.gemini/antigravity/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"
USER_AGENT = "it-roast-news/1.0 (local news aggregator)"


def _get_json(url: str, timeout: int = 10):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _get_xml(url: str, timeout: int = 10) -> ET.Element:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return ET.fromstring(resp.read())


def fetch_hacker_news(limit: int = 8) -> list[dict]:
    ids = _get_json("https://hacker-news.firebaseio.com/v0/topstories.json")[:limit]
    items = []
    for sid in ids:
        d = _get_json(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json")
        if d and d.get("title"):
            items.append({
                "source": "Hacker News",
                "title": d["title"],
                "score": d.get("score", 0),
                "comments": d.get("descendants", 0),
                "url": d.get("url", f"https://news.ycombinator.com/item?id={sid}"),
            })
    return items


def fetch_lobsters(limit: int = 6) -> list[dict]:
    data = _get_json("https://lobste.rs/hottest.json")[:limit]
    return [
        {
            "source": "Lobsters",
            "title": d["title"],
            "score": d.get("score", 0),
            "comments": d.get("comment_count", 0),
            "url": d.get("url") or d.get("short_id_url", ""),
        }
        for d in data
    ]


def fetch_reddit(subreddit: str, limit: int = 5) -> list[dict]:
    data = _get_json(f"https://www.reddit.com/r/{subreddit}/hot.json?limit={limit}")
    items = []
    for child in data.get("data", {}).get("children", []):
        d = child.get("data", {})
        if d.get("stickied"):
            continue
        items.append({
            "source": f"r/{subreddit}",
            "title": d.get("title", ""),
            "score": d.get("score", 0),
            "comments": d.get("num_comments", 0),
            "url": d.get("url", ""),
        })
    return items[:limit]


def fetch_rss(name: str, url: str, limit: int = 5) -> list[dict]:
    root = _get_xml(url)
    items = []
    for item in root.findall(".//item")[:limit]:
        title = item.findtext("title", "").strip()
        link = item.findtext("link", "").strip()
        pub = item.findtext("pubDate", "").strip()
        if title:
            items.append({
                "source": name,
                "title": title,
                "published": pub,
                "url": link,
            })
    return items


def cmd_fetch(args: argparse.Namespace) -> None:
    digest = {
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {},
        "errors": [],
    }
    fetchers = [
        ("hacker_news", lambda: fetch_hacker_news(args.limit)),
        ("lobsters", lambda: fetch_lobsters(args.limit)),
        ("reddit_programming", lambda: fetch_reddit("programming", args.limit)),
        ("reddit_technology", lambda: fetch_reddit("technology", args.limit)),
        ("ars_technica", lambda: fetch_rss("Ars Technica", "https://feeds.arstechnica.com/arstechnica/technology-lab", args.limit)),
        ("techcrunch", lambda: fetch_rss("TechCrunch", "https://techcrunch.com/feed/", args.limit)),
    ]
    for key, fn in fetchers:
        try:
            digest["sources"][key] = fn()
        except Exception as exc:
            digest["errors"].append(f"{key}: {exc}")

    out = json.dumps(digest, indent=2)
    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        print(f"Saved digest to {args.out}")
    else:
        print(out)


def cmd_tts(args: argparse.Namespace) -> None:
    import numpy as np
    import soundfile as sf
    from mlx_audio.tts.utils import load_model

    text = Path(args.script_file).read_text(encoding="utf-8").strip() if args.script_file else args.text.strip()
    if not text:
        sys.exit("Error: empty script text")

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path = out_path.with_suffix(".raw.wav")

    model = load_model("mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16")
    chunks = []
    sr = 24000
    for res in model.generate(text, ref_audio=str(REF_AUDIO), ref_text=REF_TEXT, lang_code="en"):
        chunks.append(np.array(res.audio))
        sr = res.sample_rate
    audio = np.concatenate(chunks, axis=0)
    sf.write(str(raw_path), audio, sr)

    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(raw_path),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=7",
            "-ar", "48000", "-ac", "1", str(out_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    raw_path.unlink(missing_ok=True)
    dur = _probe_duration(out_path)
    print(f"Generated {out_path} ({dur:.2f}s)")


def _probe_duration(media: Path) -> float:
    out = subprocess.check_output(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(media)],
        text=True,
    ).strip()
    return float(out)


def _fmt_ass_time(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _build_ass(text: str, headline: str, duration: float, out_ass: Path) -> None:
    words = text.split()
    chunks = []
    buf = []
    for w in words:
        buf.append(w)
        if len(buf) >= 3 or w.endswith((",", ".", "!", "?")):
            chunks.append(" ".join(buf))
            buf = []
    if buf:
        chunks.append(" ".join(buf))
    chunks = chunks or [headline]
    step = duration / len(chunks)
    safe_headline = headline.replace("{", "").replace("}", "").upper()
    gy_low = int(round(1920 * 0.68))

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Brand,Open Sans,40,&H0000D4FF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,-1.0,0,1,0,1,8,60,60,160,1",
        "Style: Headline,Open Sans,56,&H00FFFFFF,&H000000FF,&H00000000,&HC0101018,-1,0,0,0,100,100,-1.2,0,3,18,0,8,60,60,250,1",
        "Style: Editorial,Open Sans,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H40000000,0,0,0,0,100,100,-1.2,0,1,0,1,2,60,60,60,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 1,0:00:00.00,{_fmt_ass_time(duration)},Brand,,0,0,0,,AI IT NEWS // LIVE DATA",
        f"Dialogue: 1,0:00:00.00,{_fmt_ass_time(duration)},Headline,,0,0,0,,{safe_headline}",
    ]
    for idx, chunk in enumerate(chunks):
        t0 = _fmt_ass_time(idx * step)
        t1 = _fmt_ass_time(min(duration, (idx + 1) * step))
        safe = chunk.replace("{", "").replace("}", "")
        if safe:
            safe = safe[0].upper() + safe[1:]
        is_key = len(safe.split()) == 1
        col = "&H00FFFFFF&" if is_key else "&H00BCB8B2&"
        b_tag = "\\b1" if is_key else "\\b0"
        fs = 72 if is_key else 58
        lines.append(
            f"Dialogue: 2,{t0},{t1},Editorial,,0,0,0,,"
            f"{{\\fnOpen Sans\\fs{fs}{b_tag}\\c{col}\\an2\\pos(540,{gy_low})\\fad(70,45)}}{safe}"
        )
    out_ass.write_text("\n".join(lines), encoding="utf-8")


def cmd_render(args: argparse.Namespace) -> None:
    audio = Path(args.audio).resolve()
    out_mp4 = Path(args.out).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    dur = _probe_duration(audio)

    ass_path = out_mp4.with_suffix(".ass")
    text = Path(args.script_file).read_text(encoding="utf-8").strip() if args.script_file else args.text.strip()
    _build_ass(text, args.headline, dur, ass_path)

    esc_ass = str(ass_path).replace(":", "\\:")
    fonts_dir = "/Users/pavankumars/Library/Fonts"
    if args.bg:
        bg_path = Path(args.bg).resolve()
        cmd = [
            FFMPEG, "-y", "-stream_loop", "-1", "-i", str(bg_path), "-i", str(audio),
            "-t", f"{dur:.3f}",
            "-vf", f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=brightness=-0.12:contrast=1.08,ass='{esc_ass}':fontsdir='{fonts_dir}'",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4),
        ]
    else:
        cmd = [
            FFMPEG, "-y",
            "-f", "lavfi", "-i", f"color=c=#0b0f17:s=1080x1920:r=30:d={dur:.3f}",
            "-i", str(audio),
            "-vf", f"drawgrid=w=90:h=90:t=1:c=0x162235@0.5,ass='{esc_ass}':fontsdir='{fonts_dir}'",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4),
        ]

    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ass_path.unlink(missing_ok=True)
    print(f"Rendered {out_mp4} ({dur:.2f}s, 1080x1920)")


def cmd_cleanup(args: argparse.Namespace) -> None:
    """Discard generated MP4/WAV/ASS and downloaded B-roll video files to free disk space."""
    import shutil

    target = Path(args.dir).resolve()
    if not target.exists():
        print(f"Nothing to clean: {target} does not exist")
        return

    removed_files = 0
    removed_dirs = 0
    reclaimed_bytes = 0

    for dir_name in ("broll", "movies"):
        for d in target.rglob(dir_name):
            if d.is_dir():
                reclaimed_bytes += sum(f.stat().st_size for f in d.rglob("*") if f.is_file())
                if not args.dry_run:
                    shutil.rmtree(d, ignore_errors=True)
                removed_dirs += 1

    patterns = ("*.mp4", "*.wav", "*.raw.wav", "*.ass", "clean_bg_*", "clean_bg_concat.txt")
    for pat in patterns:
        for f in target.rglob(pat):
            if f.is_file():
                reclaimed_bytes += f.stat().st_size
                if not args.dry_run:
                    f.unlink(missing_ok=True)
                removed_files += 1

    mb = reclaimed_bytes / (1024 * 1024)
    prefix = "[DRY RUN] " if args.dry_run else ""
    print(f"{prefix}Cleaned {target}: {removed_files} files, {removed_dirs} dirs ({mb:.2f} MB freed)")


def main() -> None:
    p = argparse.ArgumentParser(description="IT Roast News daily 30s pipeline")
    sub = p.add_subparsers(dest="cmd", required=True)

    pf = sub.add_parser("fetch", help="Fetch live IT news from multiple sources")
    pf.add_argument("--limit", type=int, default=6)
    pf.add_argument("--out", help="Optional JSON output path")
    pf.set_defaults(func=cmd_fetch)

    pt = sub.add_parser("tts", help="Generate Fireship-cloned voiceover")
    pt.add_argument("--text", default="")
    pt.add_argument("--script-file", default="")
    pt.add_argument("--out", required=True)
    pt.set_defaults(func=cmd_tts)

    pr = sub.add_parser("render", help="Render 1080x1920 MP4 with synced captions")
    pr.add_argument("--audio", required=True)
    pr.add_argument("--headline", required=True)
    pr.add_argument("--text", default="")
    pr.add_argument("--script-file", default="")
    pr.add_argument("--bg", default="", help="Optional background video/image")
    pr.add_argument("--out", required=True)
    pr.set_defaults(func=cmd_render)

    pc = sub.add_parser("cleanup", help="Discard rendered MP4/WAV/ASS and B-roll videos after upload")
    pc.add_argument("--dir", default="/Users/pavankumars/.gemini/antigravity/scratch/it-roast-news/output", help="Target output directory to clean")
    pc.add_argument("--dry-run", action="store_true", help="Report space to be freed without deleting")
    pc.set_defaults(func=cmd_cleanup)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

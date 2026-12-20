#!/usr/bin/env python3
"""Hysteresis battery guard: pause & discard pending media at <=60%, resume at >=95%."""

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

STATE_FILE = Path("/Users/pavankumars/.gemini/antigravity/scratch/valrend-social-dashboard/battery_guard_state.json")
CLEANUP_DIRS = [
    Path("/Users/pavankumars/.gemini/antigravity/scratch/it-roast-news/output"),
    Path("/Users/pavankumars/.gemini/antigravity/scratch/it-meme-ragebait/tmp_clips"),
    Path("/Users/pavankumars/.gemini/antigravity/scratch/it-meme-ragebait/memes"),
]


def read_battery() -> tuple[int, str]:
    out = subprocess.check_output(["pmset", "-g", "batt"], text=True)
    m = re.search(r"(\d+)%", out)
    pct = int(m.group(1)) if m else 100
    source = "AC Power" if "AC Power" in out else "Battery Power"
    return pct, source


def evaluate_hysteresis(pct: int, prev_paused: bool, pause_at: int = 60, resume_at: int = 95) -> bool:
    if pct <= pause_at:
        return True
    if prev_paused and pct < resume_at:
        return True
    return False


def discard_pending_media() -> dict:
    removed_files = 0
    removed_dirs = 0
    patterns = ("*.mp4", "*.wav", "*.raw.wav", "*.ass", "clean_bg_*", "clean_bg_concat.txt")
    for base in CLEANUP_DIRS:
        if not base.exists():
            continue
        if base.name in ("tmp_clips", "memes"):
            shutil.rmtree(base, ignore_errors=True)
            removed_dirs += 1
            continue
        for sub in ("broll", "movies"):
            for d in base.rglob(sub):
                if d.is_dir():
                    shutil.rmtree(d, ignore_errors=True)
                    removed_dirs += 1
        for pat in patterns:
            for f in base.rglob(pat):
                if f.is_file():
                    f.unlink(missing_ok=True)
                    removed_files += 1
    return {"removed_files": removed_files, "removed_dirs": removed_dirs}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pause-at", type=int, default=60)
    ap.add_argument("--resume-at", type=int, default=95)
    ap.add_argument("--enforce", action="store_true", help="Exit 2 when paused")
    ap.add_argument("--self-test", action="store_true", help="Run hysteresis logic self-test")
    args = ap.parse_args()

    if args.self_test:
        assert evaluate_hysteresis(100, False) is False
        assert evaluate_hysteresis(61, False) is False
        assert evaluate_hysteresis(60, False) is True   # hit <=60% -> pause
        assert evaluate_hysteresis(75, True) is True    # charging 75% -> stay paused
        assert evaluate_hysteresis(94, True) is True    # 94% -> stay paused
        assert evaluate_hysteresis(95, True) is False   # >=95% -> resume!
        print("SELF_TEST_OK")
        return 0

    prev_paused = False
    if STATE_FILE.exists():
        try:
            prev_paused = bool(json.loads(STATE_FILE.read_text()).get("paused", False))
        except Exception:
            prev_paused = False

    pct, source = read_battery()
    paused = evaluate_hysteresis(pct, prev_paused, args.pause_at, args.resume_at)

    cleanup_summary = None
    if paused:
        cleanup_summary = discard_pending_media()

    state = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "battery_pct": pct,
        "power_source": source,
        "paused": paused,
        "allowed": not paused,
        "pause_threshold_pct": args.pause_at,
        "resume_threshold_pct": args.resume_at,
        "cleanup": cleanup_summary,
    }
    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n")
    print(json.dumps(state))
    if args.enforce and paused:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

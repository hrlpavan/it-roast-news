#!/usr/bin/env python3
"""Composite 10 unique 4:3 movie clips (clean cuts, no zoomout) under static SwiftUI broadcast chyron + Open Sans captions."""

from __future__ import annotations

import subprocess
from pathlib import Path

W, H = 1440, 1080
OUT_DIR = Path("/Users/pavankumars/.gemini/antigravity/scratch/it-roast-news/output")
MOVIES_DIR = OUT_DIR / "movies"
ASSETS_DIR = OUT_DIR / "assets"
VOICE_WAV = OUT_DIR / "hotd0g_voice.wav"
FINAL_MP4 = OUT_DIR / "hotd0g_hrl_4x3.mp4"
FFMPEG = "/Users/pavankumars/.gemini/antigravity/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"
FONTS_DIR = "/Users/pavankumars/Library/Fonts"

SCRIPT_TEXT = (
    "Apple just got roasted with a brand new iOS zero-day called hotd0g, "
    "and the researcher literally dropped it on GitHub because Apple ghosted their bug report. "
    "It is a sandbox escape affecting iOS 15 all the way to 27.3 release candidate. "
    "By chaining Siri actions with PhotosFileProvider, any app can read and write your mobile containers, "
    "media, and library files. Apple claims your iPhone is a fortress, until Siri hands over the keys for a hotdog."
)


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


def _syllables(text: str) -> int:
    import re
    words = re.findall(r"[A-Za-z0-9]+", text)
    total = 0
    for w in words:
        if w.isdigit():
            total += max(1, len(w))
        else:
            groups = re.findall(r"[aeiouyAEIOUY]+", w)
            total += max(1, len(groups))
    return max(1, total)


def _build_editorial_ass(duration: float, out_ass: Path) -> None:
    # Exact Whisper + silencedetect anchored segments, split into 1 / 2 / 3-word info-driven beats
    segments = [
        (0.05, 3.88, [
            ("Apple", True), ("just got", False), ("roasted", True),
            ("with a", False), ("brand new", False), ("iOS", True),
            ("zero-day", True), ("called", False), ("hotd0g,", True),
        ]),
        (4.01, 8.48, [
            ("and the researcher", False), ("literally", True), ("dropped it", False),
            ("on GitHub", True), ("because Apple", False), ("ghosted", True),
            ("their bug report.", False),
        ]),
        (8.48, 13.97, [
            ("It is a", False), ("sandbox escape", True), ("affecting", False),
            ("iOS 15", True), ("all the way", False), ("to 27.3", True),
            ("release candidate.", False),
        ]),
        (14.10, 16.62, [
            ("By chaining", False), ("Siri actions", True), ("with", False),
            ("PhotosFileProvider,", True),
        ]),
        (16.79, 20.55, [
            ("any app", False), ("can read", False), ("and write", False),
            ("your mobile", False), ("containers,", True), ("media,", True),
            ("and library files.", True),
        ]),
        (20.55, min(duration, 24.45), [
            ("Apple claims", False), ("your iPhone", False), ("is a", False),
            ("fortress,", True), ("until Siri", False), ("hands over", False),
            ("the keys", True), ("for a", False), ("hotdog.", True),
        ]),
    ]

    gy_above_bar = 815  # Cleanly above the SwiftUI lower-third bar
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {W}",
        f"PlayResY: {H}",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Editorial,Open Sans,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H60000000,0,0,0,0,100,100,-1.2,0,1,0,2,2,60,60,60,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for seg_start, seg_end, chunks in segments:
        weights = [_syllables(txt) + (1.4 if txt.endswith((",", ".")) else 0.0) for txt, _ in chunks]
        total_w = sum(weights)
        cur = seg_start
        seg_span = seg_end - seg_start

        for (txt, is_key), w in zip(chunks, weights):
            dt = seg_span * (w / total_w)
            t0 = _fmt_ass_time(cur)
            t1 = _fmt_ass_time(cur + dt)
            cur += dt
            col = "&H00FFFFFF&" if is_key else "&H00BCB8B2&"
            b_tag = "\\b1" if is_key else "\\b0"
            fs = 64 if (is_key and len(txt.split()) == 1) else (58 if is_key else 50)
            cap_txt = txt[0].upper() + txt[1:] if txt else txt
            lines.append(
                f"Dialogue: 0,{t0},{t1},Editorial,,0,0,0,,"
                f"{{\\fnOpen Sans\\fs{fs}{b_tag}\\c{col}\\an2\\pos({W // 2},{gy_above_bar})\\fad(35,25)}}{cap_txt}"
            )
    out_ass.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    clips = [
        MOVIES_DIR / "c01_jobs.mp4",
        MOVIES_DIR / "c02_mrrobot1.mp4",
        MOVIES_DIR / "c03_socnet1.mp4",
        MOVIES_DIR / "c04_silval.mp4",
        MOVIES_DIR / "c05_mrrobot2.mp4",
        MOVIES_DIR / "c06_blackberry.mp4",
        MOVIES_DIR / "c07_jarvis.mp4",
        MOVIES_DIR / "c08_socnet2.mp4",
        MOVIES_DIR / "c09_mrrobot3.mp4",
        MOVIES_DIR / "c10_ironman.mp4",
    ]
    chyrons = [ASSETS_DIR / f"swift_chyron_{i}.png" for i in range(1, 7)]

    dur = _probe_duration(VOICE_WAV)
    n = len(clips)
    seg_dur = dur / n

    ass_path = OUT_DIR / "hotd0g_hrl_4x3.ass"
    _build_editorial_ass(dur, ass_path)

    # 1. Normalize each unique movie clip cleanly (no HUD baked in, no zoomout)
    bg_segs = []
    for idx, clip in enumerate(clips, start=1):
        seg = ASSETS_DIR / f"clean_bg_{idx:02d}.mp4"
        subprocess.run(
            [
                FFMPEG, "-y",
                "-stream_loop", "-1", "-i", str(clip),
                "-t", f"{seg_dur:.4f}",
                "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=60,eq=contrast=1.10:brightness=-0.04:saturation=1.10,format=yuv420p",
                "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                str(seg),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        bg_segs.append(seg)

    concat_list = ASSETS_DIR / "clean_bg_concat.txt"
    concat_list.write_text("\n".join(f"file '{p}'" for p in bg_segs), encoding="utf-8")

    # 2. Composite static SwiftUI chyron layers with neat 0.20s alpha fade-in/fade-out at beat changes
    inputs = ["-f", "concat", "-safe", "0", "-i", str(concat_list)]
    for ch in chyrons:
        inputs.extend(["-loop", "1", "-i", str(ch)])
    inputs.extend(["-i", str(VOICE_WAV)])
    inputs.extend(["-f", "lavfi", "-i", f"aevalsrc=0.05*sin(2*PI*55*t)*(0.5+0.5*sin(2*PI*2*t)):s=48000:d={dur:.4f}"])

    # 6 chyron beats synced to exact Whisper + silencedetect speech boundaries
    beat_ranges = [
        (0.0, 4.01),
        (4.01, 8.48),
        (8.48, 14.10),
        (14.10, 16.79),
        (16.79, 20.55),
        (20.55, dur + 0.1),
    ]
    fade_d = 0.20
    v_filters = []
    prev = "[0:v]"
    for i, (t0, t1) in enumerate(beat_ranges, start=1):
        span = (t1 - t0) + (fade_d if i < len(beat_ranges) else 0.0)
        fade_in = f",fade=t=in:st=0:d={fade_d}:alpha=1" if i > 1 else ""
        fade_out = f",fade=t=out:st={max(0.0, span - fade_d):.3f}:d={fade_d}:alpha=1" if i < len(beat_ranges) else ""
        v_filters.append(
            f"[{i}:v]trim=0:{span:.3f},fps=60,format=rgba{fade_in}{fade_out},setpts=PTS+{t0:.3f}/TB[ch{i}]"
        )
        out_lbl = f"[ov{i}]" if i < len(beat_ranges) else "[v_hud]"
        v_filters.append(f"{prev}[ch{i}]overlay=0:0:eof_action=pass:enable='between(t,{t0:.3f},{(t0 + span):.3f})'{out_lbl}")
        prev = out_lbl

    esc_ass = str(ass_path).replace(":", "\\:")
    v_filters.append(f"[v_hud]ass='{esc_ass}':fontsdir='{FONTS_DIR}',format=yuv420p[vout]")

    v_idx = len(chyrons) + 1
    b_idx = len(chyrons) + 2
    a_filters = [
        f"[{v_idx}:a]asplit=2[dlg_mix][dlg_sc]",
        f"[{b_idx}:a]lowpass=f=180,volume=0.45[mus_pre]",
        "[mus_pre][dlg_sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350:makeup=1[mus_ducked]",
        "[dlg_mix][mus_ducked]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95[aout]",
    ]

    fc = ";".join(v_filters + a_filters)
    subprocess.run(
        [
            FFMPEG, "-y", *inputs,
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.4f}", "-movflags", "+faststart",
            str(FINAL_MP4),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    print(f"Rendered {FINAL_MP4} ({dur:.2f}s, {W}x{H} @ 60fps)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render a 1080p @ 30fps animated pilot MP4 for one novena block.

Supports hot-swapping AI-generated video clips from assets/storyboard_video/sN/<ID>.mp4
and animates any remaining 1080p keyframes with oversampled ffmpeg zoompan, subtle
candlelight flicker, xfade transitions, TV-safe Pillow RGBA overlays, and ambient audio.

Usage:
  .venv/bin/python scripts/render_block_pilot.py --block 1 --day 2
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONT_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Georgia.ttf"
TRANSITION_S = 0.8
FPS = 30
CANDLE_SHOTS = {"S1-02", "S1-05", "S1-06", "S1-07", "S1-10", "S1-11"}


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=nk=1:nw=1", str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def has_book_caption(shot: dict) -> bool:
    return any(c.get("kind") == "libro" for c in shot.get("captions", []))


def source_image_for(block: int, shot: dict) -> Path:
    sid = shot["id"]
    if has_book_caption(shot):
        text_hd = ROOT / "assets" / "storyboard_text_hd" / f"s{block}" / f"{sid}.png"
        if text_hd.is_file():
            return text_hd
    stem = shot.get("img", sid)
    hd = ROOT / "assets" / "storyboard_hd" / f"s{block}" / f"{stem}.png"
    if hd.is_file():
        return hd
    return ROOT / "assets" / "storyboard" / f"s{block}" / f"{stem}.png"


def zoompan_filter(motion: str, frames: int) -> str:
    n = max(frames - 1, 1)
    if motion == "pan_right":
        z = "1.08"
        x = f"(iw-iw/zoom)*on/{n}"
        y = "(ih-ih/zoom)/2"
    elif motion == "zoom_in_down":
        z = "1.08"
        x = "(iw-iw/zoom)/2"
        y = f"(ih-ih/zoom)*on/{n}"
    elif motion == "zoom_in_up":
        z = "1.08"
        x = "(iw-iw/zoom)/2"
        y = f"(ih-ih/zoom)*(1-on/{n})"
    elif motion == "slow_drift":
        z = f"1.0+0.04*on/{n}"
        x = f"(iw-iw/zoom)*(0.45+0.10*on/{n})"
        y = "(ih-ih/zoom)/2"
    else:  # zoom_in default
        z = f"1.0+0.08*on/{n}"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    return (
        f"scale=3840:2160:flags=lanczos,"
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s=1920x1080:fps={FPS},"
        f"setsar=1"
    )


def render_ai_clip(src_mp4: Path, dst_mp4: Path, target_dur: float) -> None:
    """Fit an external AI video clip cleanly to target_dur at 1080p30."""
    src_dur = ffprobe_duration(src_mp4)
    ratio = target_dur / max(src_dur, 0.1)
    base_scale = (
        f"fps={FPS},scale=1920:1080:force_original_aspect_ratio=increase,"
        f"crop=1920:1080,setsar=1,format=yuv420p"
    )
    if 0.70 <= ratio <= 1.40:
        vf = f"setpts={ratio:.6f}*PTS,{base_scale},trim=duration={target_dur:.3f}"
        cmd = [
            "ffmpeg", "-y", "-i", str(src_mp4), "-an", "-vf", vf,
            "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-video_track_timescale", "30000", str(dst_mp4),
        ]
    else:
        # Smooth ping-pong extension when AI clip is much shorter than shot
        slow_factor = 1.25
        fc = (
            f"[0:v]setpts={slow_factor}*PTS,{base_scale},split=2[f][r];"
            f"[r]reverse[rev];[f][rev]concat=n=2:v=1:a=0,"
            f"loop=-1:size=32767:start=0,trim=duration={target_dur:.3f},setpts=PTS-STARTPTS[v]"
        )
        cmd = [
            "ffmpeg", "-y", "-i", str(src_mp4), "-an", "-filter_complex", fc,
            "-map", "[v]", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-video_track_timescale", "30000", str(dst_mp4),
        ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def render_image_clip(img_path: Path, dst_mp4: Path, motion: str, target_dur: float, candle: bool) -> None:
    """Animate a static 1080p still with oversampled zoompan and optional candlelight breathing."""
    frames = max(int(round(target_dur * FPS)), 1)
    vf = zoompan_filter(motion, frames)
    if candle:
        vf += ",eq=brightness='0.012*sin(2*PI*t/3.2)+0.006*sin(2*PI*t/1.7)':eval=frame"
    vf += ",format=yuv420p"
    cmd = [
        "ffmpeg", "-y", "-i", str(img_path), "-an", "-vf", vf,
        "-t", f"{target_dur:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "16",
        "-video_track_timescale", "30000", str(dst_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        if not para.strip():
            lines.append("")
            continue
        words = para.split()
        cur = ""
        for w in words:
            trial = f"{cur} {w}".strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def make_overlays(work_dir: Path, day: int, total_s: float) -> list[tuple[Path, float, float]]:
    """Create TV-safe transparent 1920x1080 RGBA PNG overlays with Georgia typography."""
    f_hud = ImageFont.truetype(FONT_BOLD, 28)
    f_title = ImageFont.truetype(FONT_BOLD, 66)
    f_card_h = ImageFont.truetype(FONT_BOLD, 40)
    f_card_b = ImageFont.truetype(FONT_REG, 29)
    f_eye = ImageFont.truetype(FONT_BOLD, 24)
    f_cap = ImageFont.truetype(FONT_BOLD, 36)

    # 1. HUD pill: top-left (x=140, y=72), active 20.0 -> total_s
    hud_path = work_dir / "ov_hud.png"
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    label = f"DÍA {day} • BIENVENIDA"
    tw = dr.textlength(label, font=f_hud)
    pad_x, pad_y = 24, 14
    x0, y0 = 140, 72
    dr.rounded_rectangle(
        (x0, y0, x0 + tw + 2 * pad_x, y0 + 30 + 2 * pad_y),
        radius=16, fill=(28, 20, 14, 185), outline=(218, 178, 108, 165), width=2,
    )
    dr.text((x0 + pad_x, y0 + pad_y - 2), label, font=f_hud, fill=(252, 242, 222, 255))
    im.save(hud_path)

    # 2. S1-01 title overlay: upper-center safe area so church doorway remains clear
    title_path = work_dir / "ov_title_s1_01.png"
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    title = "Novena de Aguinaldos"
    tw = dr.textlength(title, font=f_title)
    tx = (1920 - tw) / 2
    ty = 132
    dr.rounded_rectangle(
        (tx - 44, ty - 20, tx + tw + 44, ty + 84),
        radius=24, fill=(22, 16, 12, 165), outline=(228, 188, 114, 150), width=2,
    )
    dr.text((tx + 2, ty + 2), title, font=f_title, fill=(10, 6, 4, 180))
    dr.text((tx, ty), title, font=f_title, fill=(255, 244, 214, 255))
    im.save(title_path)

    # 3. S1-10 reflection card: framed on dark upper-left area of S1-14 (clear of HUD & candle)
    reflect_path = work_dir / "ov_reflect_s1_10.png"
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx0, cy0, cw = 140, 200, 500
    body_text = "¿A quién o a qué le dedicas la novena de hoy?\n\nTen presente tu intención de hoy, con fe."
    lines = wrap_lines(dr, body_text, f_card_b, cw - 68)
    line_h = 38
    card_h = 36 + 50 + 18 + len(lines) * line_h + 32
    dr.rounded_rectangle(
        (cx0, cy0, cx0 + cw, cy0 + card_h),
        radius=24, fill=(24, 17, 13, 205), outline=(222, 182, 108, 185), width=2,
    )
    dr.text((cx0 + 34, cy0 + 32), "Intención del día", font=f_card_h, fill=(250, 218, 148, 255))
    dr.line((cx0 + 34, cy0 + 88, cx0 + 210, cy0 + 88), fill=(222, 182, 108, 175), width=2)
    yy = cy0 + 104
    for ln in lines:
        if ln:
            dr.text((cx0 + 34, yy), ln, font=f_card_b, fill=(250, 242, 228, 255))
        yy += line_h
    im.save(reflect_path)

    # 4. S1-11 candle optional caption: bottom-center TV safe pill
    vela_path = work_dir / "ov_vela_s1_11.png"
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    eye = "(Opcional)"
    cap = "Encendamos una vela en familia"
    ew = dr.textlength(eye, font=f_eye)
    cw_txt = dr.textlength(cap, font=f_cap)
    bw = max(ew, cw_txt) + 84
    bx0 = (1920 - bw) / 2
    by0 = 816
    bh = 114
    dr.rounded_rectangle(
        (bx0, by0, bx0 + bw, by0 + bh),
        radius=22, fill=(22, 16, 12, 195), outline=(222, 182, 108, 170), width=2,
    )
    dr.text(((1920 - ew) / 2, by0 + 18), eye, font=f_eye, fill=(242, 206, 134, 255))
    dr.text(((1920 - cw_txt) / 2, by0 + 50), cap, font=f_cap, fill=(255, 246, 232, 255))
    im.save(vela_path)

    return [
        (hud_path, 20.0, total_s),
        (title_path, 1.0, 6.8),
        (reflect_path, 45.0, 58.8),
        (vela_path, 60.0, 68.8),
    ]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--block", type=int, default=1)
    parser.add_argument("--day", type=int, default=2)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    out_path = args.out or (ROOT / "output" / f"piloto_bloque{args.block}_dia{args.day}.mp4")
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)

    story_path = ROOT / "assets" / "storyboard" / f"s{args.block}" / "story.json"
    story = json.loads(story_path.read_text(encoding="utf-8"))
    shots = story["shots"]
    total_s = float(story["total_s"])

    work_dir = ROOT / "output" / f".work_piloto_b{args.block}"
    work_dir.mkdir(parents=True, exist_ok=True)

    clip_paths: list[Path] = []
    sources_used: list[str] = []
    n = len(shots)

    for idx, shot in enumerate(shots):
        sid = shot["id"]
        shot_dur = float(shot["end_s"]) - float(shot["start_s"])
        clip_dur = shot_dur + (TRANSITION_S if idx < n - 1 else 0.0)
        clip_out = work_dir / f"shot_{idx + 1:02d}_{sid}.mp4"

        ai_clip = ROOT / "assets" / "storyboard_video" / f"s{args.block}" / f"{sid}.mp4"
        if ai_clip.is_file():
            print(f"[{idx + 1}/{n}] {sid}: AI clip -> {ai_clip.name} ({clip_dur:.1f}s)", flush=True)
            render_ai_clip(ai_clip, clip_out, clip_dur)
            sources_used.append(f"{sid}:ai")
        else:
            src_img = source_image_for(args.block, shot)
            candle = sid in CANDLE_SHOTS
            print(
                f"[{idx + 1}/{n}] {sid}: ffmpeg {shot.get('motion', 'zoom_in')} "
                f"({'candle ' if candle else ''}{src_img.parent.parent.name}/{src_img.name}, {clip_dur:.1f}s)",
                flush=True,
            )
            render_image_clip(src_img, clip_out, shot.get("motion", "zoom_in"), clip_dur, candle)
            sources_used.append(f"{sid}:ffmpeg")
        clip_paths.append(clip_out)

    overlays = make_overlays(work_dir, args.day, total_s)
    bed_path = ROOT / "assets" / "common" / "bed_recogimiento.mp3"
    if not bed_path.is_file():
        print(f"Missing ambient bed: {bed_path}", file=sys.stderr)
        return 1

    inputs: list[str] = []
    for cp in clip_paths:
        inputs += ["-i", str(cp)]
    for ov_path, _, _ in overlays:
        inputs += ["-i", str(ov_path)]
    audio_idx = len(clip_paths) + len(overlays)
    inputs += ["-stream_loop", "-1", "-i", str(bed_path)]

    fg_parts: list[str] = []
    for i in range(n):
        fg_parts.append(f"[{i}:v]settb=AVTB,fps={FPS},format=yuv420p[s{i}]")

    cur_label = "s0"
    cum_offset = 0.0
    for i in range(n - 1):
        cum_offset += float(shots[i]["end_s"]) - float(shots[i]["start_s"])
        next_sid = shots[i + 1]["id"]
        trans = "fade" if next_sid in {"S1-06", "S1-10"} else "dissolve"
        out_label = f"xf{i}"
        fg_parts.append(
            f"[{cur_label}][s{i + 1}]xfade=transition={trans}:duration={TRANSITION_S:.2f}:offset={cum_offset:.3f}[{out_label}]"
        )
        cur_label = out_label

    fade_out_st = max(total_s - 1.2, 0.0)
    fg_parts.append(f"[{cur_label}]fade=t=in:st=0:d=1.0,fade=t=out:st={fade_out_st:.2f}:d=1.2[vf0]")
    v_label = "vf0"

    for j, (_, st, en) in enumerate(overlays):
        ov_input = n + j
        next_v = f"vf{j + 1}"
        fg_parts.append(
            f"[{v_label}][{ov_input}:v]overlay=0:0:enable='between(t,{st:.2f},{en:.2f})'[{next_v}]"
        )
        v_label = next_v

    audio_fade_out = max(total_s - 2.5, 0.0)
    fg_parts.append(
        f"[{audio_idx}:a]atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS,"
        f"volume=-14dB,afade=t=in:st=0:d=1.5,afade=t=out:st={audio_fade_out:.2f}:d=2.5[aout]"
    )

    filter_complex = ";".join(fg_parts)
    cmd = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", filter_complex,
        "-map", f"[{v_label}]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", f"{total_s:.3f}", str(out_path),
    ]
    print("Compositing transitions, overlays and ambient audio...", flush=True)
    subprocess.run(cmd, check=True)
    print(f"Done: {out_path} ({', '.join(sources_used)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

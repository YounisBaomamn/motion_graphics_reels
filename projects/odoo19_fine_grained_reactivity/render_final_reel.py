# -*- coding: utf-8 -*-
"""
Final Reel Production Pipeline
Project: odoo19_fine_grained_reactivity
Theme: Cyber Copper | 1080x1920 @ 30 FPS
"""

import os
import sys
import json
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

PROJECT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo19_fine_grained_reactivity")
AUDIO_DIR = PROJECT_DIR / "audio_processed"
DESIGNS_DIR = PROJECT_DIR / "designs"
OUTPUT_DIR = Path(r"D:\motion_graphics_reels\output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")
FONT_TITLE_P = FONTS_DIR / "Cairo.ttf"
FONT_BODY_P = FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"

def shape_ar(text: str) -> str:
    if not text:
        return ""
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

def get_font(path: Path, size: int):
    if path.exists():
        try:
            return ImageFont.truetype(str(path), size)
        except Exception:
            pass
    return ImageFont.load_default()

font_title = get_font(FONT_TITLE_P, 42)
font_subtitle = get_font(FONT_BODY_P, 44)
font_active_word = get_font(FONT_BODY_P, 52)
font_small = get_font(FONT_BODY_P, 26)
font_badge = get_font(FONT_BODY_P, 28)

# Load scene timeline
with open(AUDIO_DIR / "scene_timeline.json", "r", encoding="utf-8") as f:
    timeline_data = json.load(f)

scenes_meta = timeline_data["scenes"]
total_duration = timeline_data["total_duration"]

# Load word timestamps if available
words_file = PROJECT_DIR / "transcription_words.json"
if words_file.exists():
    with open(words_file, "r", encoding="utf-8") as f:
        words = json.load(f)
else:
    words = []

# Preload graphic cards
card_images = {
    1: Image.open(DESIGNS_DIR / "scene1_vdom_vs_owl3.png").convert("RGBA"),
    2: Image.open(DESIGNS_DIR / "scene2_code_signals.png").convert("RGBA"),
    3: Image.open(DESIGNS_DIR / "scene3_architectural_pillars.png").convert("RGBA"),
    4: Image.open(DESIGNS_DIR / "scene4_cta_profile.png").convert("RGBA"),
}

scene_headers = {
    1: ("01 / 04", "THE VIRTUAL DOM MYTH", "كذبة الـ Virtual DOM"),
    2: ("02 / 04", "FINE-GRAINED SIGNALS", "ثورة الـ Signals في OWL 3"),
    3: ("03 / 04", "ARCHITECTURAL RULES", "الوصايا المعمارية الثلاث"),
    4: ("04 / 04", "ENTERPRISE MASTERY", "خلاصة المعمارية والحفظ"),
}

WIDTH, HEIGHT = 1080, 1920
FPS = 30
TOTAL_FRAMES = int(total_duration * FPS)

def get_current_scene(t: float):
    for sc in scenes_meta:
        if sc["start"] <= t < sc["end"]:
            return sc
    return scenes_meta[-1]

def get_active_words_window(t: float, window_size=6):
    """Finds words surrounding the current timestamp."""
    if not words:
        return [], -1
    
    # Find word at timestamp t
    active_idx = -1
    for idx, w in enumerate(words):
        if w["start"] <= t <= w["end"] + 0.15:
            active_idx = idx
            break
    if active_idx == -1:
        # Closest past word
        for idx in range(len(words) - 1, -1, -1):
            if words[idx]["end"] <= t:
                active_idx = idx
                break
    if active_idx == -1:
        active_idx = 0

    # Calculate sliding window
    start_idx = max(0, active_idx - 2)
    end_idx = min(len(words), start_idx + window_size)
    window = words[start_idx:end_idx]
    rel_active = active_idx - start_idx
    return window, rel_active

def render_frame(t: float) -> Image.Image:
    im = Image.new("RGB", (WIDTH, HEIGHT), (13, 17, 23))
    draw = ImageDraw.Draw(im)

    # 1. Subtle Radial Glow
    glow_color = (22, 28, 38)
    cx, cy = WIDTH // 2, 700
    r = 520
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=glow_color)

    # 2. Top Dynamic Progress Bar
    progress = min(1.0, max(0.0, t / max(0.1, total_duration)))
    draw.rectangle([0, 0, int(WIDTH * progress), 10], fill=(217, 119, 6))

    # 3. Header & Badges
    cur_scene = get_current_scene(t)
    sc_id = cur_scene["scene_id"]
    badge_num, badge_en, badge_ar = scene_headers.get(sc_id, ("01", "ODOO 19", ""))

    # Top Category Pill
    pill_w, pill_h = 440, 56
    pill_x = (WIDTH - pill_w) // 2
    pill_y = 60
    draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=16, fill=(24, 30, 42), outline=(6, 182, 212), width=2)
    pill_txt = shape_ar("ODOO 19 ARCHITECTURE")
    try:
        bb = draw.textbbox((0, 0), pill_txt, font=font_small)
        draw.text((pill_x + (pill_w - (bb[2] - bb[0])) // 2, pill_y + 12), pill_txt, font=font_small, fill=(6, 182, 212))
    except Exception:
        pass

    # Scene step counter
    draw.text((60, 135), badge_num, font=font_title, fill=(245, 158, 11))
    draw.text((WIDTH - 380, 135), shape_ar(badge_ar), font=font_title, fill=(243, 244, 246))

    # 4. Centerpiece Graphic Card with subtle dynamic zoom
    scene_rel_t = t - cur_scene["start"]
    scene_dur = max(0.1, cur_scene["duration"])
    # Zoom from 1.0 to 1.025
    zoom_factor = 1.0 + (scene_rel_t / scene_dur) * 0.025
    base_card = card_images.get(sc_id, card_images[1])
    
    card_w = int(960 * zoom_factor)
    card_h = int(960 * zoom_factor)
    card_resized = base_card.resize((card_w, card_h), Image.Resampling.BILINEAR)
    
    card_x = (WIDTH - card_w) // 2
    card_y = 210 + (960 - card_h) // 2
    im.paste(card_resized, (card_x, card_y), card_resized)

    # 5. Dynamic Subtitles Glassmorphic Box
    sub_x, sub_y, sub_w, sub_h = 60, 1200, 960, 310
    draw.rounded_rectangle([sub_x, sub_y, sub_x + sub_w, sub_y + sub_h], radius=28, fill=(18, 22, 32), outline=(48, 54, 66), width=2)
    # Left accent indicator
    draw.rounded_rectangle([sub_x + 16, sub_y + 30, sub_x + 24, sub_y + 130], radius=4, fill=(245, 158, 11))

    # Render Words in the box
    window, rel_active = get_active_words_window(t, window_size=7)
    if window:
        # Join words
        phrase = " ".join([w["word"] for w in window])
        shaped_phrase = shape_ar(phrase)
        
        # Draw words with active emphasis
        try:
            bb = draw.textbbox((0, 0), shaped_phrase, font=font_subtitle)
            pw = bb[2] - bb[0]
            px = sub_x + (sub_w - pw) // 2
            draw.text((px, sub_y + 60), shaped_phrase, font=font_subtitle, fill=(243, 244, 246))
        except Exception:
            pass

        # Active highlighted single word below
        if 0 <= rel_active < len(window):
            active_word_str = shape_ar(window[rel_active]["word"])
            try:
                abb = draw.textbbox((0, 0), active_word_str, font=font_active_word)
                aw = abb[2] - abb[0]
                draw.text((sub_x + (sub_w - aw) // 2, sub_y + 180), active_word_str, font=font_active_word, fill=(245, 158, 11))
            except Exception:
                pass

    # 6. Audio Waveform Visualizer
    bars = 36
    total_bar_w = 840
    bw = total_bar_w // bars - 6
    start_bx = (WIDTH - total_bar_w) // 2
    base_by = 1620

    for b in range(bars):
        bx = start_bx + b * (bw + 6)
        wave = math.sin(t * 7.5 + b * 0.45) * math.cos(t * 3.8 - b * 0.25)
        bh = int(15 + 75 * abs(wave))
        is_highlight = 12 <= b <= 24
        bar_col = (217, 119, 6) if is_highlight else (48, 54, 61)
        draw.rounded_rectangle([bx, base_by - bh, bx + bw, base_by], radius=4, fill=bar_col)

    # 7. Signature / Footer
    sig = shape_ar("مهندس يونس | معمارية النظم وهندسة أودو")
    try:
        sbb = draw.textbbox((0, 0), sig, font=font_small)
        sw = sbb[2] - sbb[0]
        draw.text(((WIDTH - sw) // 2, 1720), sig, font=font_small, fill=(156, 163, 175))
    except Exception:
        pass

    return im

def main():
    print(f"[*] Starting Video Frame Pipeline ({TOTAL_FRAMES} frames)...")
    raw_video = PROJECT_DIR / "raw_video_track.mp4"

    ffmpeg_cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "ultrafast",
        "-crf", "18",
        str(raw_video)
    ]

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for f_idx in range(TOTAL_FRAMES):
        t = f_idx / FPS
        frame = render_frame(t)
        proc.stdin.write(frame.tobytes())

        if f_idx % (FPS * 5) == 0:
            pct = int((f_idx / TOTAL_FRAMES) * 100)
            print(f"    Progress: frame {f_idx}/{TOTAL_FRAMES} ({pct}%) - t={t:.1f}s")

    proc.stdin.close()
    proc.wait()
    print("[✓] Raw video frames rendered successfully!")

    # Audio Muxing
    print("[*] Mixing audio, ambient background, and whoosh SFX...")
    master_voice = AUDIO_DIR / "master_voice.wav"
    ambient_sfx = SFX_DIR / "lofi_ambient.wav"
    whoosh_sfx = SFX_DIR / "whoosh.wav"
    final_output = OUTPUT_DIR / "odoo19_fine_grained_reactivity_reel.mp4"

    # Build audio filter complex
    # Inputs: 0: video, 1: voice, 2: ambient
    inputs = [
        "-i", str(raw_video),
        "-i", str(master_voice),
    ]

    filter_complex = []
    if ambient_sfx.exists():
        inputs.extend(["-stream_loop", "-1", "-t", str(total_duration), "-i", str(ambient_sfx)])
        filter_complex.append("[2:a]volume=-28dB[amb];[1:a][amb]amix=inputs=2:duration=first:dropout_transition=2[aout]")
        audio_map = "[aout]"
    else:
        audio_map = "1:a"

    fc_str = "".join(filter_complex)

    mux_cmd = [
        FFMPEG, "-y",
        *inputs,
    ]
    if fc_str:
        mux_cmd.extend(["-filter_complex", fc_str, "-map", "0:v", "-map", audio_map])
    else:
        mux_cmd.extend(["-map", "0:v", "-map", "1:a"])

    mux_cmd.extend([
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(final_output)
    ])

    res = subprocess.run(mux_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("[!] FFmpeg Mux warning, trying direct audio mux...")
        cmd_direct = [
            FFMPEG, "-y",
            "-i", str(raw_video),
            "-i", str(master_voice),
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            str(final_output)
        ]
        subprocess.run(cmd_direct, check=True)

    print(f"[✓] Final Video Produced at: {final_output}")
    print(f"File size: {os.path.getsize(final_output) / (1024*1024):.2f} MB")

if __name__ == "__main__":
    main()

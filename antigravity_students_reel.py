# -*- coding: utf-8 -*-
"""
Antigravity AI Features for Students — Vertical Reel (1080x1920 @ 30fps)
Uses BrandSceneStudio ('younis_editorial') + Edge TTS + FFmpeg Studio Mastering + faster-whisper RTL sync.
Outputs individual scene MP4s + mastered narration WAV + word timestamps JSON for OpenChatCut timeline assembly.
"""

import asyncio
import json
import math
import subprocess
from pathlib import Path
from typing import Dict, List

import edge_tts
from faster_whisper import WhisperModel
from PIL import Image, ImageDraw

from templates.scene_library import BrandSceneStudio, clamp01

BASE_DIR = Path(r"D:\motion_graphics_reels")
PROJECT_DIR = BASE_DIR / "projects" / "antigravity_students_reel"
AUDIO_DIR = PROJECT_DIR / "audio"
SCENES_DIR = PROJECT_DIR / "scenes"
SFX_DIR = BASE_DIR / "assets" / "sfx"

for d in (PROJECT_DIR, AUDIO_DIR, SCENES_DIR):
    d.mkdir(parents=True, exist_ok=True)

VOICE = "ar-SA-HamedNeural"
FPS = 30

SCENES_SPEC: List[Dict] = [
    {
        "id": "scene0",
        "text": "لسه تذاكر وتشتغل على مشاريعك بالنسخ واللصق؟ الذكاء الاصطناعي للطلاب صار أقوى بكثير مع Antigravity!",
        "headline": "لسه تذاكر بالنسخ واللصق؟",
        "accent": "واللصق؟",
        "bg": "primary",
        "transition": "arch_wipe",
    },
    {
        "id": "scene1",
        "text": "أول ميزة هي المهارات أو الـ Skills. بدل ما تشرح للذكاء الاصطناعي طريقتك كل مرة، تعطيه مهارة جاهزة للبحث أو البرمجة ويطبقها بدقة.",
        "headline": "الميزة الأولى: المهارات",
        "accent": "المهارات",
        "bg": "secondary",
        "transition": "slide_push",
    },
    {
        "id": "scene2",
        "text": "ثاني ميزة هي الربط مع الـ MCP. تقدر تربط محررك مباشرة بملفاتك، قواعد البيانات، أو GitHub عشان يقرأ ويفهم مشروعك كامل.",
        "headline": "الربط المباشر عبر MCP",
        "accent": "MCP",
        "bg": "primary",
        "transition": "radial_wipe",
    },
    {
        "id": "scene3",
        "text": "وثالث ميزة هي الوكيل الذكي الـ Agent. يخطط، يكتب الكود، يختبره ويصلح أخطائه بنفسه، وأنت تركز على الفهم والابتكار.",
        "headline": "الوكيل الذكي Agent",
        "accent": "Agent",
        "bg": "secondary",
        "transition": "arch_wipe",
    },
    {
        "id": "scene4",
        "text": "احفظ المقطع عشان ترجع له في مشروعك الجاي، وشاركه مع زملائك في الجامعة!",
        "headline": "ابدأ الآن مجاناً",
        "accent": "مجاناً",
        "bg": "primary",
        "transition": "arch_wipe",
    },
]


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ]
    ).decode().strip()
    return float(out)


async def generate_audio_and_master() -> Dict[str, Dict]:
    meta: Dict[str, Dict] = {}
    whisper_model = WhisperModel("base", device="cpu", compute_type="int8")

    master_filter = (
        "highpass=f=80,"
        "equalizer=f=220:t=q:w=1.2:g=2.2,"
        "equalizer=f=4500:t=q:w=1.5:g=2.8,"
        "compand=attacks=0.03:decays=0.3:points=-80/-80|-40/-32|-20/-16|-10/-9|0/-6:gain=2,"
        "loudnorm=I=-14:LRA=7:TP=-1.5"
    )

    for sc in SCENES_SPEC:
        raw_mp3 = AUDIO_DIR / f"{sc['id']}_raw.mp3"
        mastered_wav = AUDIO_DIR / f"{sc['id']}.wav"

        comm = edge_tts.Communicate(sc["text"], VOICE, rate="+6%")
        await comm.save(str(raw_mp3))

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(raw_mp3),
                "-af",
                master_filter,
                "-ar",
                "44100",
                "-ac",
                "1",
                str(mastered_wav),
            ],
            check=True,
            capture_output=True,
        )

        dur = ffprobe_duration(mastered_wav)
        # Add 0.45s breathing pad at end of scene
        scene_dur = round(dur + 0.45, 2)

        segments, _ = whisper_model.transcribe(
            str(mastered_wav), language="ar", word_timestamps=True
        )
        words = []
        for seg in segments:
            if seg.words:
                for w in seg.words:
                    words.append(
                        {
                            "word": w.word.strip(),
                            "start": round(w.start, 3),
                            "end": round(w.end, 3),
                        }
                    )

        meta[sc["id"]] = {
            "audio_path": str(mastered_wav),
            "audio_duration": dur,
            "scene_duration": scene_dur,
            "words": words,
        }
        print(f"[Audio] {sc['id']}: {dur:.2f}s (scene {scene_dur:.2f}s), {len(words)} words")

    with open(PROJECT_DIR / "timeline_meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    return meta


def pick_subtitle_chunk(words: List[Dict], t: float):
    if not words:
        return "", ""
    # Group words into chunks of 4
    chunk_size = 4
    active_idx = 0
    for i, w in enumerate(words):
        if t >= w["start"]:
            active_idx = i
    chunk_start = (active_idx // chunk_size) * chunk_size
    chunk = words[chunk_start : chunk_start + chunk_size]
    line_text = " ".join(w["word"] for w in chunk)
    hl_word = words[active_idx]["word"] if t <= words[active_idx]["end"] + 0.25 else ""
    return line_text, hl_word


def render_scene_frame(studio: BrandSceneStudio, sc: Dict, t: float, dur: float, words: List[Dict]) -> Image.Image:
    bg_var = sc["bg"]
    im, draw = studio.create_canvas(bg_var)
    studio.draw_brand_watermark(draw, bg_var)

    t_enter = clamp01(t / 0.55)
    studio.draw_hook_headline(
        draw,
        sc["headline"],
        accent_word=sc["accent"],
        t_enter=clamp01(t / 0.45),
        bg_variant=bg_var,
        y=205,
    )

    sid = sc["id"]
    if sid == "scene0":
        im = studio.draw_chat_pain_stack(
            im,
            t_enter,
            messages=[
                "تضيع وقتك نسخ ولصق كل مرة؟",
            ],
            counter_value=14,
            progress_pct=0,
            footer_label="اللي يعرفه الشات العادي عن مشروعك",
        )
    elif sid == "scene1":
        active_idx = min(2, int((t / max(dur, 0.1)) * 3))
        im = studio.draw_plugin_selector_card(
            im,
            t_enter,
            header="مكتبة المهارات (Skills)",
            plugins=[
                ("Research & Summary Skill", "تلخيص الأوراق والمحاضرات"),
                ("Code & Debug Skill", "مراجعة الأكواد وحل الأخطاء"),
                ("Presentation & Docs", "تجهيز التقارير والعروض"),
            ],
            active_idx=active_idx,
        )
        draw = ImageDraw.Draw(im)
        cx = 760
        cy = 650 + active_idx * 130
        clicking = (t % 1.5) > 1.1
        studio.draw_cursor(draw, cx, cy, clicking=clicking, click_p=clamp01(((t % 1.5) - 1.1) / 0.35))
    elif sid == "scene2":
        im = studio.draw_isometric_workspace(
            im,
            t_enter,
            nodes=["GitHub & Docs", "MCP Protocol", "Database & Files"],
            caption_pill="ربط مباشر بدون نسخ ولصق",
        )
    elif sid == "scene3":
        im = studio.draw_checklist_badge_card(
            im,
            t_enter,
            card_title="خطة الوكيل (Agent)",
            badge_text="تلقائي",
            items=[
                "يحلل المطلوب ويقسم المهام",
                "يكتب الكود ويختبره فعلياً",
                "يصلح الأخطاء خطوة بخطوة",
            ],
            footer_pill="تركيزك على الفهم والابتكار",
        )
    elif sid == "scene4":
        clicked = t > (dur * 0.45)
        im = studio.draw_bookmark_follow_cta(
            im,
            t_enter,
            action_title="احفظ الفيديو لمشروعك الجاي",
            button_label="حفظ ومتابعة",
            sub_line="شارك المقطع مع زملائك بالجامعة",
            clicked=clicked,
            bg_variant=bg_var,
        )

    line_text, hl_word = pick_subtitle_chunk(words, t)
    if line_text:
        draw = ImageDraw.Draw(im)
        studio.draw_kinetic_subtitle(draw, line_text, highlight_word=hl_word, y=1635, bg_variant=bg_var)

    return im


def render_all_scenes(meta: Dict[str, Dict]) -> List[Path]:
    studio = BrandSceneStudio(identity_name="younis_editorial", width=1080, height=1920)
    rendered_clips: List[Path] = []

    for sc in SCENES_SPEC:
        sid = sc["id"]
        info = meta[sid]
        dur = info["scene_duration"]
        total_frames = int(math.ceil(dur * FPS))
        out_mp4 = SCENES_DIR / f"{sid}.mp4"

        cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "rawvideo",
            "-vcodec",
            "rawvideo",
            "-s",
            "1080x1920",
            "-pix_fmt",
            "rgb24",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(out_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        for f_idx in range(total_frames):
            t = f_idx / FPS
            frame = render_scene_frame(studio, sc, t, dur, info["words"])
            proc.stdin.write(frame.convert("RGB").tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore")
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg failed on {sid}: {stderr}")

        print(f"[Render] {sid}.mp4 ({total_frames} frames, {dur:.2f}s)")
        rendered_clips.append(out_mp4)

    return rendered_clips


def main():
    meta_path = PROJECT_DIR / "timeline_meta.json"
    if meta_path.exists():
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        print("[Audio] Loaded cached timeline_meta.json")
    else:
        meta = asyncio.run(generate_audio_and_master())
    render_all_scenes(meta)
    print("ALL_SCENES_READY")


if __name__ == "__main__":
    main()

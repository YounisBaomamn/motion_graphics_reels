# -*- coding: utf-8 -*-
"""
Odoo 20 Sales Features Motion Graphics Reel (مميزات Odoo 20 في المبيعات)
Locked Brand Identity: odoo_enterprise
6 diverse motion graphic scenes + transitions + studio voiceover + micro-foley SFX.
"""

import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw

BASE_DIR = Path(r"D:\motion_graphics_reels")
sys.path.append(str(BASE_DIR / "scripts"))
sys.path.append(str(BASE_DIR / "templates"))

from audio_engine import AudioProductionEngine, AudioSegmenter, SFXCue, probe_duration
from scene_library import BrandSceneStudio

PROJ_DIR = BASE_DIR / "projects" / "odoo20_sales_features"
AUDIO_DIR = PROJ_DIR / "audio"
SCENES_DIR = PROJ_DIR / "scenes"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
SCENES_DIR.mkdir(parents=True, exist_ok=True)

SFX_DIR = BASE_DIR / "assets" / "sfx"
FPS = 30

SCRIPT_PARAGRAPHS = [
    "هل ما زلت تضيع وقتك في عروض الأسعار والتسعير اليدوي؟ أودو عشرين غيّر قواعد المبيعات بالكامل.",
    "أول ميزة: شاشة المبيعات الجديدة تعطيك ملخص لحظي للطلبات، وتقدر تفلتر الفواتير والتسليم بضغطة واحدة.",
    "ثاني ميزة رهيبة: تقدر تضيف بنود وصف وسعر مباشرة في عرض السعر، بدون ما تحتاج تنشئ منتج جديد في النظام.",
    "ثالثاً: قوائم الأسعار صارت تدعم التقويم الزمني، يعني تحدد خصومات المواسم والعروض بتاريخ بداية ونهاية تلقائياً.",
    "وكمان تقدر تبدّل بين شامل أو غير شامل الضريبة وتختار وحدة القياس من الكتالوج مباشرة، وتقفل الطلب كمفوتر بالكامل.",
    "احفظ الريل وتابعني، واكتب مبيعات في التعليقات لو حاب تفاصيل أكثر عن أودو عشرين.",
]

SUBTITLE_LINES = [
    ("أودو عشرين غيّر قواعد المبيعات", "عشرين"),
    ("ملخص لحظي وفلترة بضغطة واحدة", "لحظي"),
    ("بنود مرنة بدون إنشاء منتج", "مرنة"),
    ("تسعير تلقائي بتقويم المواسم", "المواسم"),
    ("ضريبة ووحدة قياس وإغلاق فوري", "فوري"),
    ("احفظ الريل واكتب مبيعات", "مبيعات"),
]


def generate_and_master_audio():
    api_key = "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc"
    engine = AudioProductionEngine(api_key=api_key)
    sections = [{"id": f"p_{i+1}", "text": t} for i, t in enumerate(SCRIPT_PARAGRAPHS)]
    existing_segs = sorted(AUDIO_DIR.glob("p_*.wav"))
    if len(existing_segs) == len(SCRIPT_PARAGRAPHS):
        seg_paths = existing_segs
        _, timeline = AudioSegmenter.merge_segments(seg_paths, AUDIO_DIR / "_tmp_merge.wav", default_pause_s=0.65)
    else:
        print("[TTS] Synthesizing 6 paragraphs with continuity...")
        tts_res = engine.generator.synthesize_paragraphs(
            sections=sections,
            output_dir=AUDIO_DIR,
            pause_s=0.65,
        )
        seg_paths = tts_res["segment_paths"] if "segment_paths" in tts_res else sorted(AUDIO_DIR.glob("p_*.wav"))
        timeline = tts_res["timeline"]

    # Build micro-foley SFX cues aligned to scene starts
    sfx_cues = []
    for idx, item in enumerate(timeline):
        start_ms = int(item["start_s"] * 1000)
        if idx > 0 and (SFX_DIR / "whoosh.wav").exists():
            sfx_cues.append(SFXCue(path=SFX_DIR / "whoosh.wav", delay_ms=max(0, start_ms - 120), volume=0.35))
        pop_path = SFX_DIR / ("code_success_chime.wav" if idx == 4 else "pop.wav")
        if pop_path.exists():
            sfx_cues.append(SFXCue(path=pop_path, delay_ms=start_ms + 180, volume=0.30))

    bgm = SFX_DIR / "lofi_ambient.wav"
    master_res = engine.process_and_mix(
        voice_segments=seg_paths,
        output_dir=AUDIO_DIR,
        output_name="odoo20_sales_master",
        pause_s=0.65,
        bgm_path=bgm if bgm.exists() else None,
        sfx_cues=sfx_cues[:8],
        voice_volume=1.0,
        bgm_volume=0.07,
        enable_ducking=True,
        export_mp3=True,
    )

    meta = {
        "timeline": timeline,
        "total_duration_s": probe_duration(master_res["master_wav"]),
        "master_wav": str(master_res["master_wav"]),
        "voice_wav": str(master_res["processed_voice_wav"]),
    }
    (PROJ_DIR / "audio_timeline.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[AUDIO] Mastered: {meta['master_wav']} ({meta['total_duration_s']:.2f}s)")
    return meta


def render_scene_frame(studio: BrandSceneStudio, scene_idx: int, rel_p: float) -> Image.Image:
    t_enter = min(1.0, rel_p * 3.0)
    sub_text, sub_hl = SUBTITLE_LINES[scene_idx]
    bg_var = ["primary", "secondary", "dark", "primary", "secondary", "dark"][scene_idx]

    if scene_idx == 0:
        im, dr = studio.create_canvas("primary")
        studio.draw_brand_watermark(dr, "primary")
        studio.draw_hook_headline(dr, "ليش تتعب في عروض الأسعار؟", "الأسعار؟", t_enter, "primary")
        im = studio.draw_chat_typing_hook(
            im,
            t_enter,
            sender_name="فريق المبيعات",
            status_text="متصل الآن",
            message_text="العميل يطلب عرض سعر مخصص مع خصم موسمي!",
            hook_question="الحل في أودو 20 جاهز",
            is_typing=(rel_p < 0.35),
        )
    elif scene_idx == 1:
        im, dr = studio.create_canvas("secondary")
        studio.draw_brand_watermark(dr, "secondary")
        studio.draw_hook_headline(dr, "لوحة المبيعات اللحظية", "اللحظية", t_enter, "secondary")
        im = studio.draw_phone_mockup_interactive(
            im,
            t_enter,
            app_title="Odoo 20 Sales",
            hero_stat="124 طلب مؤكد",
            slider_pct=0.25 + 0.55 * min(1.0, rel_p * 1.4),
            callouts=["للتأكيد: 18", "للتسليم: 32", "للفوترة: 14"],
        )
    elif scene_idx == 2:
        im, dr = studio.create_canvas("dark")
        studio.draw_brand_watermark(dr, "dark")
        studio.draw_hook_headline(dr, "بنود مرنة بدون منتج", "مرنة", t_enter, "dark")
        im = studio.draw_doc_pipeline_drop(
            im,
            rel_p,
            doc_label="بند خدمة مخصص",
            target_title="عرض سعر Odoo 20",
            pills=["وصف حر", "سعر فوري"],
        )
    elif scene_idx == 3:
        im, dr = studio.create_canvas("primary")
        studio.draw_brand_watermark(dr, "primary")
        studio.draw_hook_headline(dr, "تسعير بتقويم المواسم", "المواسم", t_enter, "primary")
        active_idx = 0 if rel_p < 0.5 else 1
        im = studio.draw_plugin_selector_card(
            im,
            t_enter,
            header="Pricelist Calendar",
            plugins=[
                ("Season Promo", "20% Off Auto"),
                ("Black Friday", "Start - End Date"),
                ("B2B Pricing", "Scheduled Rules"),
            ],
            active_idx=active_idx,
        )
    elif scene_idx == 4:
        im, dr = studio.create_canvas("secondary")
        studio.draw_brand_watermark(dr, "secondary")
        studio.draw_hook_headline(dr, "تحكم كامل في الطلب", "كامل", t_enter, "secondary")
        im = studio.draw_checklist_badge_card(
            im,
            t_enter,
            card_title="مزايا الفوترة والكتالوج",
            badge_text="V20",
            items=[
                "تبديل شامل / غير شامل الضريبة",
                "اختيار وحدة القياس من الكتالوج",
                "إغلاق الطلب كمفوتر بالكامل",
            ],
            footer_pill="أتمتة بلا تعقيد",
        )
    else:
        im, dr = studio.create_canvas("dark")
        studio.draw_brand_watermark(dr, "dark")
        im = studio.draw_bookmark_follow_cta(
            im,
            t_enter,
            action_title="احفظ الريل لفريق المبيعات",
            button_label="متابعة + حفظ",
            sub_line="اكتب «مبيعات» في التعليقات للتفاصيل",
            clicked=(rel_p > 0.45),
            bg_variant="dark",
        )

    dr_sub = ImageDraw.Draw(im)
    studio.draw_kinetic_subtitle(dr_sub, sub_text, sub_hl, bg_variant=bg_var)
    return im


def encode_mp4_from_frames(frames_dir: Path, out_mp4: Path, fps: int = FPS):
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def render_scenes(meta: dict):
    studio = BrandSceneStudio(identity_name="odoo_enterprise")
    timeline = meta["timeline"]
    total_dur = meta["total_duration_s"]
    scene_mp4s = []
    qa_thumbs = []

    for idx, item in enumerate(timeline):
        start_s = item["start_s"]
        end_s = timeline[idx + 1]["start_s"] if idx + 1 < len(timeline) else total_dur
        dur_s = max(1.0, end_s - start_s)
        n_frames = max(1, int(round(dur_s * FPS)))

        s_dir = SCENES_DIR / f"s{idx:02d}"
        s_dir.mkdir(parents=True, exist_ok=True)
        print(f"[RENDER] Scene {idx + 1}/6 ({dur_s:.2f}s, {n_frames} frames)...")

        prev_end_frame = render_scene_frame(studio, idx - 1, 1.0) if idx > 0 else None
        trans_mode = ["arch_wipe", "slide_push", "radial_wipe", "arch_wipe", "slide_push"][idx - 1] if idx > 0 else None

        for f_i in range(n_frames):
            rel_p = f_i / max(1, n_frames - 1)
            frame = render_scene_frame(studio, idx, rel_p)
            if idx > 0 and f_i < 10 and prev_end_frame is not None:
                frame = studio.apply_transition(prev_end_frame, frame, (f_i + 1) / 10.0, mode=trans_mode)
            frame.convert("RGB").save(s_dir / f"frame_{f_i:04d}.png")
            if f_i == n_frames // 2:
                qa_thumbs.append(frame)

        out_mp4 = SCENES_DIR / f"scene_{idx + 1:02d}.mp4"
        encode_mp4_from_frames(s_dir, out_mp4)
        scene_mp4s.append(str(out_mp4))

    # Build 3x2 QA contact sheet
    tw, th = 360, 640
    sheet = Image.new("RGBA", (tw * 3, th * 2))
    for i, fr in enumerate(qa_thumbs):
        sheet.paste(fr.resize((tw, th), Image.Resampling.LANCZOS), ((i % 3) * tw, (i // 3) * th))
    sheet_path = PROJ_DIR / "qa_contact_sheet.png"
    sheet.save(sheet_path)
    print(f"[QA] Saved contact sheet: {sheet_path}")
    return scene_mp4s


if __name__ == "__main__":
    meta = generate_and_master_audio()
    scenes = render_scenes(meta)
    print(json.dumps({"audio": meta["master_wav"], "scenes": scenes}, indent=2, ensure_ascii=False))

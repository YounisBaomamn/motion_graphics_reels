# -*- coding: utf-8 -*-
"""
Visual QA & Verification Script for DiverseSceneStudio + Green Screen Overlays + ReelVarietyManager.
"""

import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from greenscreen_pipeline import composite_overlay, load_catalog, read_overlay_frame
from templates.variety_engine import DiverseSceneStudio, ReelVarietyManager

OUT_DIR = Path(r"D:\motion_graphics_reels\templates")


def run_qa() -> None:
    cat = load_catalog()
    overlays = cat.get("overlays", {})
    print(f"Catalog overlays loaded: {list(overlays.keys())}")

    # 1. Test ReelVarietyManager back-to-back uniqueness
    mgr = ReelVarietyManager()
    bp1 = mgr.pick_fresh_blueprint(num_scenes=5)
    mgr.record_reel("qa_test_1", bp1)
    bp2 = mgr.pick_fresh_blueprint(num_scenes=5)
    assert bp1["identity"] != bp2["identity"], "Identity repeated!"
    assert bp1["opening_hook"] != bp2["opening_hook"], "Opening hook repeated!"
    print("VarietyManager OK:", bp1["identity"], "/", bp1["opening_hook"], "->", bp2["identity"], "/", bp2["opening_hook"])

    # 2. Render 4 distinct style frames + composite keyed overlays
    studio_dark = DiverseSceneStudio("espresso_luxury")
    f1, d1 = studio_dark.create_canvas("dark")
    studio_dark.draw_hook_headline(d1, "نظام المراقبة الذكي", accent_word="الذكي", bg_variant="dark")
    f1 = studio_dark.draw_hud_tech_scanner(
        f1,
        t_enter=1.0,
        scan_progress=0.38,
        header_tag="SYSTEM TELEMETRY // ODOO 19",
        center_title="تحليل الأداء الفوري",
        nodes=[
            ("سرعة الاستجابة", "0.18 ثانية"),
            ("المهام المؤتمتة", "94% مكتمل"),
            ("حالة الربط السحابي", "متصل ومستقر"),
        ],
        bg_variant="dark",
    )
    if "viewfinder_hud" in overlays:
        ov = read_overlay_frame(Path(overlays["viewfinder_hud"]["frames_dir"]), 2.0)
        f1 = composite_overlay(f1, ov, center=(540, 960), scale=0.95, opacity=0.75)

    studio_teal = DiverseSceneStudio("satr_teal_gold")
    f2, d2 = studio_teal.create_canvas("primary")
    studio_teal.draw_hook_headline(d2, "وفر وقت فريقك اليوم", accent_word="اليوم", bg_variant="primary")
    f2 = studio_teal.draw_kinetic_big_number(
        f2,
        t_enter=1.0,
        number_text="10x",
        unit_label="أسرع في الإنجاز",
        sub_caption="من الفكرة إلى التنفيذ الآلي",
        ring_ratio=0.86,
        bg_variant="primary",
    )
    if "sparkle_burst" in overlays:
        ov = read_overlay_frame(Path(overlays["sparkle_burst"]["frames_dir"]), 2.0)
        f2 = composite_overlay(f2, ov, center=(540, 760), scale=0.8, opacity=0.9)

    studio_ed = DiverseSceneStudio("younis_editorial")
    f3, d3 = studio_ed.create_canvas("secondary")
    studio_ed.draw_hook_headline(d3, "ثلاث خطوات تغير شغلك", accent_word="تغير", bg_variant="secondary")
    f3 = studio_ed.draw_editorial_papercut_collage(
        f3,
        t_enter=1.0,
        cards=[
            ("١. الفكرة والهوك", "بداية مختلفة لكل فيديو"),
            ("٢. عناصر حية", "أسهم ومؤثرات بدون تكرار"),
            ("٣. هوية بصرية ثابتة", "ألوان وخطوط متناسقة"),
        ],
        stamp_text="تحديث جديد",
        bg_variant="secondary",
    )
    if "arrow_elements" in overlays:
        ov = read_overlay_frame(Path(overlays["arrow_elements"]["frames_dir"]), 2.0)
        f3 = composite_overlay(f3, ov, center=(260, 720), scale=0.5, opacity=0.95)

    studio_odoo = DiverseSceneStudio("odoo_enterprise")
    f4, d4 = studio_odoo.create_canvas("dark")
    studio_odoo.draw_hook_headline(d4, "عرض المنتج بأسلوب جديد", accent_word="جديد", bg_variant="dark")
    f4 = studio_odoo.draw_podium_spotlight_card(
        f4,
        t_enter=1.0,
        float_phase=0.25,
        badge_text="قالب ٣D تفاعلي",
        hero_title="منصة أتمتة ذكية",
        hero_subtitle="تجربة بصرية مختلفة كلياً",
        bg_variant="dark",
    )
    if "cta_button_anim" in overlays:
        ov = read_overlay_frame(Path(overlays["cta_button_anim"]["frames_dir"]), 2.0)
        f4 = composite_overlay(f4, ov, center=(540, 1420), scale=0.65, opacity=0.95)

    # Combine into a 2x2 contact sheet (half-res per tile -> 1080x1920)
    sheet = Image.new("RGBA", (1080, 1920), (20, 20, 24, 255))
    tiles = [f1, f2, f3, f4]
    positions = [(0, 0), (540, 0), (0, 960), (540, 960)]
    for tile, pos in zip(tiles, positions):
        sheet.paste(tile.resize((540, 960), Image.Resampling.LANCZOS), pos)

    out_path = OUT_DIR / "preview_sheet_diverse_styles.png"
    sheet.save(out_path)
    print(f"Saved preview sheet: {out_path}")


if __name__ == "__main__":
    run_qa()

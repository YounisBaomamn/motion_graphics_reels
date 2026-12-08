import sys
from pathlib import Path
from PIL import Image

sys.path.append(str(Path(r"D:\motion_graphics_reels\templates")))
from scene_library import BrandSceneStudio

OUT_DIR = Path(r"D:\motion_graphics_reels\templates")

# Render a 2x4 contact sheet across 2 locked identities to verify visual consistency & diversity
def build_preview_sheet(identity_name: str, out_name: str):
    st = BrandSceneStudio(identity_name=identity_name)
    frames = []

    # 1. Chat Pain Stack
    im, dr = st.create_canvas("primary")
    st.draw_brand_watermark(dr, "primary")
    st.draw_hook_headline(dr, "كم مرة شرحت نفس الفكرة؟", "نفس", 1.0, "primary")
    im = st.draw_chat_pain_stack(im, 1.0, ["نفس الشرح يتكرر كل يوم من الصفر"], counter_value=47, progress_pct=0)
    st.draw_kinetic_subtitle(dr, "محادثة جديدة ونفس الشرح", "ونفس")
    frames.append(im)

    # 2. Isometric Workspace
    im, dr = st.create_canvas("secondary")
    st.draw_brand_watermark(dr, "secondary")
    st.draw_hook_headline(dr, "الحل: مكان شغل متكامل", "مكان", 1.0, "secondary")
    im = st.draw_isometric_workspace(im, 1.0, ["Instructions", "Knowledge", "Skills"], "Project = مكان الشغل")
    frames.append(im)

    # 3. Split Comparison
    im, dr = st.create_canvas("secondary")
    st.draw_brand_watermark(dr, "secondary")
    st.draw_hook_headline(dr, "الفرق بين الطريقتين", "الفرق", 1.0, "secondary")
    im = st.draw_split_comparison(im, 1.0, "يشرح كل يوم من الصفر", "الأربعاء · يوم 4", "شرحها مرة واحدة فقط", "جاهز للأبد")
    frames.append(im)

    # 4. Doc Pipeline Drop
    im, dr = st.create_canvas("primary")
    st.draw_brand_watermark(dr, "primary")
    st.draw_hook_headline(dr, "ارفع ملفاتك مرة واحدة", "مرة", 1.0, "primary")
    im = st.draw_doc_pipeline_drop(im, 0.55, "هوية البراند.pdf", "محتوى النظام", ["Knowledge · 4", "Instructions"])
    frames.append(im)

    # 5. Checklist + x1 Badge
    im, dr = st.create_canvas("secondary")
    st.draw_brand_watermark(dr, "secondary")
    st.draw_hook_headline(dr, "القواعد تشتغل تلقائياً", "تلقائياً", 1.0, "secondary")
    im = st.draw_checklist_badge_card(im, 1.0, "قواعد الهوية البصرية", "×1", ["ألوان موحدة في كل مشهد", "خط عربي واضح ومقروء", "تحولات بصرية مبتكرة"], "مرة واحدة فقط")
    frames.append(im)

    # 6. Notification Toast Over Phone
    im, dr = st.create_canvas("primary")
    st.draw_brand_watermark(dr, "primary")
    st.draw_hook_headline(dr, "النتيجة توصلك في ثانية", "ثانية", 1.0, "primary")
    im = st.draw_notification_toast_over_phone(im, 1.0, "طلب جديد معتمد", "أودو أنشأ الفاتورة وأرسلها للعميل")
    frames.append(im)

    # 7. Comment Keyword CTA
    im, dr = st.create_canvas("secondary")
    st.draw_brand_watermark(dr, "secondary")
    im = st.draw_comment_keyword_cta(im, 1.0, "اكتب في الكومنت", "نظام", ["رابط القالب جاهز", "الكود كامل مفتوح المصدر", "خطوات التفعيل في أودو"], bg_variant="secondary")
    frames.append(im)

    # 8. Bookmark / Follow CTA
    im, dr = st.create_canvas("primary")
    st.draw_brand_watermark(dr, "primary")
    im = st.draw_bookmark_follow_cta(im, 1.0, "احفظ الريل للرجوع له", "ابدأ مشروعك", "تابعني للمزيد من الأتمتة")
    frames.append(im)

    # Stitch 4x2 contact sheet
    tw, th = 360, 640
    sheet = Image.new("RGBA", (tw * 4, th * 2))
    for i, fr in enumerate(frames):
        thumb = fr.resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(thumb, ((i % 4) * tw, (i // 4) * th))
    sheet.save(OUT_DIR / out_name)
    print(f"Saved {out_name}")

build_preview_sheet("satr_teal_gold", "preview_sheet_satr_teal.png")
build_preview_sheet("espresso_luxury", "preview_sheet_espresso.png")

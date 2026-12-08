import sys
from pathlib import Path

# Add templates directory to path
sys.path.append(str(Path(r"D:\motion_graphics_reels\templates")))
from modular_templates import MotionTemplates

mt = MotionTemplates()

# 1. Test Hero Mac Window
im1, draw1 = mt.create_canvas()
mt.draw_hook_headline(draw1, "كيف تربط أودو بالذكاء الاصطناعي؟", "أودو", 0.0)
im1 = mt.draw_hero_mac_window(im1, 1.0, "Odoo 18 Studio", "أمر بيع معتمد", "SO0042", "⚡ تحليل بالذكاء الاصطناعي", True, 1.0, {"title": "تم التوقع بنجاح", "subtitle": "الدقة 99.4% • تم تحديث النظام"})
mt.draw_kinetic_subtitle(draw1, "بضغطة زر واحدة فقط", "بضغطة")
mt.paste_icon(im1, "odoo", 100, 100, 64)
im1.save(r"D:\motion_graphics_reels\templates\test_preview_hero.png")
print("1. Hero Window rendered successfully!")

# 2. Test Code Terminal
im2, draw2 = mt.create_canvas()
mt.draw_hook_headline(draw2, "أقوى إضافة برمجية في أودو", "برمجية", 0.0)
code = [
    "from odoo import models, fields, api",
    "import openai",
    "",
    "class SaleOrder(models.Model):",
    "    _inherit = 'sale.order'",
    "",
    "    @api.model",
    "    def predict_sales_churn(self):",
    "        return openai.predict(self.partner_id)"
]
im2 = mt.draw_code_terminal(im2, 1.0, "~/custom_addons/ai_sales.py", code, 999)
mt.draw_kinetic_subtitle(draw2, "كود بايثون بسيط ومباشر", "بايثون")
im2.save(r"D:\motion_graphics_reels\templates\test_preview_terminal.png")
print("2. Code Terminal rendered successfully!")

# 3. Test Metric KPI
im3, draw3 = mt.create_canvas()
mt.draw_hook_headline(draw3, "سرعة إنجاز الفواتير تضاعفت", "الفواتير", 0.0)
im3 = mt.draw_metric_kpi(im3, 1.0, "توفير الوقت المحقق", 94.5, "%", "من 4 ساعات إلى 12 ثانية فقط")
mt.draw_kinetic_subtitle(draw3, "وفرنا أكثر من تسعين بالمية من الوقت", "تسعين")
im3.save(r"D:\motion_graphics_reels\templates\test_preview_metric.png")
print("3. Metric KPI rendered successfully!")

# 4. Test CTA Outro
im4, draw4 = mt.create_canvas()
mt.draw_hook_headline(draw4, "جاهز تطبق هذا في مشروعك؟", "مشروعك", 0.0)
im4 = mt.draw_cta_outro(im4, 1.0, "@younis_tech", "تابع لحلول أودو المتقدمة والذكاء الاصطناعي", is_followed=True)
mt.draw_kinetic_subtitle(draw4, "تابع الحساب لتصلك الشروحات القادمة", "تابع")
im4.save(r"D:\motion_graphics_reels\templates\test_preview_cta.png")
print("4. CTA Outro rendered successfully!")

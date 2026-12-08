import arabic_reshaper
from bidi.algorithm import get_display

def shape_ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

print("WITHOUT RLM:", shape_ar("جاهز لتطوير Odoo 20؟"))
print("WITH RLM:   ", shape_ar("جاهز لتطوير Odoo 20\u200F؟"))

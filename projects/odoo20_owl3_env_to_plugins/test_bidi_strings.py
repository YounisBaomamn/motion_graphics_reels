import arabic_reshaper
from bidi.algorithm import get_display

for t in [
    'نظيف و Type-Safe',
    'Type-Safe ونظيف',
    'نظام Plugins',
    'Plugins نظام',
    'الانتقال من Environment إلى Plugins بالكامل',
    'تحديث تقني في Odoo 20'
]:
    reshaped = get_display(arabic_reshaper.reshape(t))
    print(f"ORIGINAL: {t}")
    print(f"DISPLAY:  {reshaped}\n")

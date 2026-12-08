with open(r"d:\motion_graphics_reels\odoo20_animated_engine.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if "draw_instagram_icon" in l or "younisobed82" in l:
        print(f"Line {i}: {l.strip()}")

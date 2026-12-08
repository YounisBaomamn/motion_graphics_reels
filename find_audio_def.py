with open(r"D:\motion_graphics_reels\odoo20_mobile_motion_engine.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if "sfx" in l.lower() or "audio" in l.lower() or "ffmpeg" in l.lower():
        if "def " in l:
            print(f"Line {i+1}: {l.strip()}")

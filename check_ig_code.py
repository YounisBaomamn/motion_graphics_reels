with open(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\odoo20_animated_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

for line in text.splitlines():
    if "instagram" in line.lower() or "younisobed82" in line.lower():
        print(line)

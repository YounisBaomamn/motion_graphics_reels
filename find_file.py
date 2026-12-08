from pathlib import Path

root = Path(r"d:\motion_graphics_reels")
for p in root.rglob("odoo20_animated_engine.py"):
    print(p)

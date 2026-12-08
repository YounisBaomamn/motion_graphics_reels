with open(r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\render_final_reel.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'render_scene' in l or 'durations' in l or 'total_duration' in l:
        print(f"{i}: {l.strip()}")

with open(r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\render_final_reel.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'sfx_events' in l or 'scene_3' in l:
        print(f"{i}: {l.strip()}")

import json

# Check the audio durations and scene boundaries in render_final_reel.py
with open(r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\render_final_reel.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'scene_durations\s*=\s*\[(.*?)\]', text, re.DOTALL)
print("Scene durations:", matches)

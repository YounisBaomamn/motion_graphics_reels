import os
from pathlib import Path
import wave

TEMP_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\render_temp")
for p in sorted(TEMP_DIR.glob("*_voice.wav")):
    with wave.open(str(p), "r") as w:
        frames = w.getnframes()
        rate = w.getframerate()
        dur = frames / float(rate)
        print(f"{p.name}: {dur:.2f}s")

import wave
from pathlib import Path

temp_dir = Path(r"d:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\render_temp")
for wav_f in sorted(temp_dir.glob("scene_*.wav")):
    with wave.open(str(wav_f)) as w:
        dur = w.getnframes() / w.getframerate()
        print(f"{wav_f.name}: {dur:.2f}s")

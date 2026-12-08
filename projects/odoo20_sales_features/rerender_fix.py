import json
import sys
from pathlib import Path

sys.path.append(r"D:\motion_graphics_reels\projects\odoo20_sales_features")
import build_odoo20_sales_reel as b

meta = json.loads((b.PROJ_DIR / "audio_timeline.json").read_text(encoding="utf-8"))
studio = b.BrandSceneStudio("odoo_enterprise")
tl = meta["timeline"]
total = meta["total_duration_s"]

for idx in [3, 4]:
    s_s = tl[idx]["start_s"]
    e_s = tl[idx + 1]["start_s"] if idx + 1 < len(tl) else total
    dur = max(1.0, e_s - s_s)
    nf = max(1, int(round(dur * b.FPS)))
    sd = b.SCENES_DIR / f"s{idx:02d}"
    sd.mkdir(parents=True, exist_ok=True)
    prev = b.render_scene_frame(studio, idx - 1, 1.0)
    tm = ["arch_wipe", "slide_push", "radial_wipe", "arch_wipe", "slide_push"][idx - 1]
    for fi in range(nf):
        fr = b.render_scene_frame(studio, idx, fi / max(1, nf - 1))
        if fi < 10:
            fr = studio.apply_transition(prev, fr, (fi + 1) / 10.0, mode=tm)
        fr.convert("RGB").save(sd / f"frame_{fi:04d}.png")
    b.encode_mp4_from_frames(sd, b.SCENES_DIR / f"scene_{idx + 1:02d}.mp4")
    print(f"Re-rendered scene {idx + 1}")

import json
import sys
from pathlib import Path
from PIL import Image

sys.path.append(r"D:\motion_graphics_reels\projects\odoo_features_trial")
import build_odoo_trial_reel as b
from scene_library import BrandSceneStudio

meta = json.loads((b.PROJ_DIR / "audio_timeline.json").read_text(encoding="utf-8"))
st = BrandSceneStudio("odoo_enterprise")
tl = meta["timeline"]
td = meta["total_duration_s"]

for idx in [3, 4, 5]:
    s_s = tl[idx]["start_s"]
    e_s = tl[idx + 1]["start_s"] if idx + 1 < len(tl) else td
    dur = max(1.0, e_s - s_s)
    nf = max(1, int(round(dur * 30)))
    sd = b.SCENES_DIR / f"s{idx:02d}"
    sd.mkdir(parents=True, exist_ok=True)
    prev = b.render_scene_frame(st, idx - 1, 1.0)
    tm = ["arch_wipe", "slide_push", "radial_wipe", "arch_wipe", "slide_push"][idx - 1]
    for fi in range(nf):
        fr = b.render_scene_frame(st, idx, fi / max(1, nf - 1))
        if fi < 10:
            fr = st.apply_transition(prev, fr, (fi + 1) / 10.0, mode=tm)
        fr.convert("RGB").save(sd / f"frame_{fi:04d}.png")
    b.encode_mp4_from_frames(sd, b.SCENES_DIR / f"scene_{idx+1:02d}.mp4")
    print(f"Done scene {idx+1}")

sheet = Image.new("RGBA", (360 * 3, 640 * 2))
for i in range(6):
    fr = b.render_scene_frame(st, i, 0.55)
    sheet.paste(fr.resize((360, 640), Image.Resampling.LANCZOS), ((i % 3) * 360, (i // 3) * 640))
sheet.save(b.PROJ_DIR / "qa_contact_sheet.png")
print("QA sheet updated")

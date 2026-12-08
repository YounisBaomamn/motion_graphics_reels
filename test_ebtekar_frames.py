# -*- coding: utf-8 -*-
from pathlib import Path
from odoo20_ebtekar_sales_engine import EbtekarOdooSalesEngine, PROJECT_DIR, get_audio_duration

scenes_def = [
    {"idx": 0, "name": "Hook"},
    {"idx": 1, "name": "Lock Invoicing"},
    {"idx": 2, "name": "Modular Quotations"},
    {"idx": 3, "name": "Margins & Commissions"},
    {"idx": 4, "name": "Impact & Architecture"},
    {"idx": 5, "name": "Outro CTA"}
]

current_time = 0.0
for sc in scenes_def:
    idx = sc["idx"]
    clip_wav = PROJECT_DIR / f"scene_{idx}.wav"
    dur = get_audio_duration(str(clip_wav))
    sc["start"] = current_time
    sc["end"] = current_time + dur + 0.25
    sc["dur"] = dur
    current_time = sc["end"]

total_dur = current_time
print(f"Total Duration: {total_dur:.2f}s")

engine = EbtekarOdooSalesEngine()
test_times = [
    (0, scenes_def[0]["start"] + 6.0),
    (1, scenes_def[1]["start"] + 7.5),
    (2, scenes_def[2]["start"] + 8.5),
    (3, scenes_def[3]["start"] + 9.5),
    (4, scenes_def[4]["start"] + 7.5),
    (5, scenes_def[5]["start"] + 8.0),
]

verify_dir = PROJECT_DIR / "verify_ebtekar_frames"
verify_dir.mkdir(parents=True, exist_ok=True)

for sc_idx, t in test_times:
    im = engine.render_frame(t, total_dur, scenes_def)
    out_p = verify_dir / f"ebtekar_scene_{sc_idx}.png"
    im.save(out_p)
    print(f"✔ Saved Scene {sc_idx} frame at t={t:.2f}s -> {out_p.name}")

print("\n🎉 All 6 Ebtekar frames verified and saved successfully!")

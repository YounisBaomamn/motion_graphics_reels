from odoo20_interactive_engine import InteractiveOdooReelEngine, PROJECT_DIR, get_audio_duration
from pathlib import Path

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
engine = InteractiveOdooReelEngine()

verify_dir = PROJECT_DIR / "verify_interactive_frames"
verify_dir.mkdir(parents=True, exist_ok=True)

test_times = [
    (0, scenes_def[0]["start"] + 2.8), # Clicking sales app
    (0, scenes_def[0]["start"] + 5.5), # Sales list view
    (1, scenes_def[1]["start"] + 2.5), # Clicking lock button
    (1, scenes_def[1]["start"] + 6.0), # Editable lines
    (2, scenes_def[2]["start"] + 3.0), # Live typing description
    (3, scenes_def[3]["start"] + 3.0), # Margin slider
    (3, scenes_def[3]["start"] + 7.0), # Cash payout
    (4, scenes_def[4]["start"] + 5.0), # Dual impact
    (5, scenes_def[5]["start"] + 5.0), # VIP CTA
]

for idx, t in test_times:
    im = engine.render_frame(t, total_dur, scenes_def)
    out_p = verify_dir / f"frame_t_{t:.1f}.png"
    im.save(out_p)
    print(f"✔ Saved frame at t={t:.2f}s -> {out_p.name}")

print("\n🎉 All interactive test frames rendered successfully!")

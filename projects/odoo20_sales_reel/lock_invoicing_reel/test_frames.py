from engine import LockInvoicingEngine, REEL_DIR
import json

with open(REEL_DIR / "timings.json", "r", encoding="utf-8") as f:
    scenes_def = json.load(f)

total_dur = scenes_def[-1]["end"]
engine = LockInvoicingEngine()

verify_dir = REEL_DIR / "verify_frames"
verify_dir.mkdir(parents=True, exist_ok=True)

test_times = [
    (0, scenes_def[0]["start"] + 6.0),
    (1, scenes_def[1]["start"] + 6.0),
    (2, scenes_def[2]["start"] + 6.0),
    (3, scenes_def[3]["start"] + 4.0),
]

for sc_idx, t in test_times:
    im = engine.render_frame(t, total_dur, scenes_def)
    out_p = verify_dir / f"frame_scene_{sc_idx}.png"
    im.save(out_p)
    print(f"✔ Saved Scene {sc_idx} at t={t:.2f}s -> {out_p.name}")

print("\n🎉 All 4 scene frames verified and saved successfully!")

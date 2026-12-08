import json
from pathlib import Path

REEL_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_sales_reel\lock_invoicing_reel")

results = [
    {
        "idx": 0,
        "name": "Hook",
        "dur": 11.71,
        "start": 0.0,
        "end": 11.96,
        "wav": str(REEL_DIR / "scene_0.wav")
    },
    {
        "idx": 1,
        "name": "Feature_Solution",
        "dur": 14.93,
        "start": 11.96,
        "end": 27.14,
        "wav": str(REEL_DIR / "scene_1.wav")
    },
    {
        "idx": 2,
        "name": "Business_Impact",
        "dur": 11.98,
        "start": 27.14,
        "end": 39.37,
        "wav": str(REEL_DIR / "scene_2.wav")
    },
    {
        "idx": 3,
        "name": "Outro_CTA",
        "dur": 9.07,
        "start": 39.37,
        "end": 48.69,
        "wav": str(REEL_DIR / "scene_3.wav")
    }
]

with open(REEL_DIR / "timings.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("✔ Saved timings.json successfully!")

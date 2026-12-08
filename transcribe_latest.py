import whisper
from pathlib import Path

# Find the latest audio uploaded
brain_dir = Path(r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded")
ogg_files = sorted(brain_dir.glob("*.ogg"), key=lambda p: p.stat().st_mtime, reverse=True)
latest_ogg = ogg_files[0]
print("Transcribing:", latest_ogg.name)

model = whisper.load_model("base")
res = model.transcribe(str(latest_ogg), language="ar")
print("FULL TEXT:")
print(res["text"])
for seg in res.get("segments", []):
    print(f"[{seg['start']:.1f}s - {seg['end']:.1f}s]: {seg['text']}")

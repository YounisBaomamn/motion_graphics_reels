import whisper
from pathlib import Path

brain_dir = Path(r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded")
ogg_files = sorted(brain_dir.glob("*.ogg"), key=lambda p: p.stat().st_mtime, reverse=True)
latest_ogg = ogg_files[0]

model = whisper.load_model("small")
res = model.transcribe(
    str(latest_ogg),
    language="ar",
    initial_prompt="شوف عندك هنا النص ذا في جهة وهذا في جهة شوف إيش رأيك تخليهم كلهم في جهة واحدة إما على جهة اليمين أو يكون كلهم متوسطين البادج مع النص اللي تحته والله شوف أنت خلي البادج يكون متوسط وخلي النص يكون",
    temperature=0.0
)
for seg in res.get("segments", []):
    if seg['start'] >= 25.0:
        print(f"[{seg['start']:.1f}s - {seg['end']:.1f}s]: {seg['text']}")

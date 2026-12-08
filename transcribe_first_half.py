import whisper

audio_path = r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\uploaded_media_1795090507817.ogg"
model = whisper.load_model("base")
# Transcribe just the first 25 seconds
res = model.transcribe(
    audio_path,
    language="ar",
    initial_prompt="البادج، النقطة الحمراء، النقطة الخضراء، المقارنة، التوسيط، الكلام، الخط، المشهد الأول، المشهد الثاني",
    temperature=0.0
)
for seg in res.get("segments", []):
    print(f"[{seg['start']:.1f}s - {seg['end']:.1f}s]: {seg['text']}")

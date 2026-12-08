import whisper

audio_path = r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\uploaded_media_1795090507817.ogg"
model = whisper.load_model("base")
res = model.transcribe(audio_path, language="ar", no_speech_threshold=0.6, condition_on_previous_text=False)
for seg in res.get("segments", []):
    print(f"[{seg['start']:.1f}s - {seg['end']:.1f}s]: {seg['text']}")

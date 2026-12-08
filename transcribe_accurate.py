import whisper

audio_path = r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\uploaded_media_1795090507817.ogg"
model = whisper.load_model("small")
res = model.transcribe(
    audio_path, 
    language="ar", 
    temperature=0.0,
    initial_prompt="ملاحظات على تصميم ومشاهد الفيديو والبادج والنصوص والأنيميشن في المشهد"
)
print("ACCURATE TRANSCRIPTION:")
print(res["text"])

import whisper
import os

audio_path = r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\uploaded_media_1795090507817.ogg"
if os.path.exists(audio_path):
    model = whisper.load_model("base")
    res = model.transcribe(audio_path, language="ar")
    print("TRANSCRIPTION:")
    print(res["text"])
else:
    print("File not found:", audio_path)

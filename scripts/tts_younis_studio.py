import os
import requests
import json
import subprocess

API_KEY = "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc"
VOICE_ID = "o2VTdHgIhw3GJ3Kn3rKY"

SCRATCH = r"C:\Users\Younis\.gemini\antigravity\brain\42268669-8a28-42e3-b285-083496106546\scratch"
raw_audio = os.path.join(SCRATCH, "younis_raw_voice.mp3")
mastered_audio = os.path.join(SCRATCH, "younis_studio_voice.wav")

text = "بدل ما تراجع الفاتورة بند بند يدويًا وتضيع وقتك، أودو 18 يدققها بالذكاء الاصطناعي في ثانية واحدة ويعتمد القيد فوراً!"

url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"

headers = {
    "Accept": "audio/mpeg",
    "Content-Type": "application/json",
    "xi-api-key": API_KEY
}

data = {
    "text": text,
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {
        "stability": 0.50,
        "similarity_boost": 0.88,
        "style": 0.15,
        "use_speaker_boost": True
    }
}

print("Calling ElevenLabs API with Younis cloned voice...")
response = requests.post(url, json=data, headers=headers)

if response.status_code == 200:
    with open(raw_audio, "wb") as f:
        f.write(response.content)
    print(f"Raw voice successfully generated: {raw_audio} ({len(response.content)} bytes)")
    
    # Apply Studio Vocal Mastering Chain via FFmpeg
    # 1. highpass at 80Hz (cuts room rumble / AC hum)
    # 2. gentle EQ: warmth at 220Hz, clarity at 4.5kHz
    # 3. compand (broadcast compressor for punchy speech)
    # 4. loudnorm (EBU R128 standard -14 LUFS)
    filter_chain = (
        "highpass=f=80,"
        "equalizer=f=220:t=q:w=1.2:g=2.5,"
        "equalizer=f=4500:t=q:w=1.5:g=3.0,"
        "compand=attacks=0.03:decays=0.3:points=-80/-80|-40/-32|-20/-16|-10/-9|0/-6:gain=2,"
        "loudnorm=I=-14:LRA=7:TP=-1.5"
    )
    
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-i", raw_audio,
        "-af", filter_chain,
        mastered_audio
    ]
    subprocess.run(ffmpeg_cmd, check=True)
    print(f"Studio-mastered voice saved to: {mastered_audio}")
    
    # Also save to D drive output
    dest = r"D:\motion_graphics_reels\output\younis_studio_voice.wav"
    import shutil
    shutil.copy(mastered_audio, dest)
    print(f"Copied to output: {dest}")

else:
    print(f"Error {response.status_code}: {response.text}")

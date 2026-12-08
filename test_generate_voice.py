import urllib.request
import json
import subprocess
import time
from pathlib import Path

# Test VoiceStudio HTTP API
url = "http://127.0.0.1:3900/v1/audio/speech"
req_data = {
    "model": "tts-1",
    "voice": "7590068e",
    "input": "في أودو عشرين وإطار أو دبليو إل ثلاثة.. أودو حذفت رسمياً أهم ميزة كان يعتمد عليها المطورين.. ذِس دوت إنف!",
    "response_format": "wav"
}

out_wav = Path(r"C:\Users\Younis\.gemini\antigravity\scratch\voice_profiles\younis\test_scene0_younis.wav")
req = urllib.request.Request(
    url,
    data=json.dumps(req_data).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

print("Sending speech generation request to VoiceStudio...")
start = time.time()
try:
    with urllib.request.urlopen(req, timeout=120) as resp:
        audio_bytes = resp.read()
        out_wav.write_bytes(audio_bytes)
        dur_taken = time.time() - start
        print(f"SUCCESS in {dur_taken:.2f}s! Saved {len(audio_bytes)} bytes to {out_wav}")
except Exception as e:
    print(f"HTTP request error: {e}")
    # Try CLI fallback
    print("Trying CLI fallback...")
    cmd = [
        r"C:\Program Files\VoiceStudio\resources\cli\voicestudio.exe",
        "speak",
        "--voice", "7590068e",
        "--text", req_data["input"],
        "-o", str(out_wav),
        "--overwrite"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    print("CLI returncode:", res.returncode)
    print("CLI stdout:", res.stdout)
    print("CLI stderr:", res.stderr)

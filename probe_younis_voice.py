import subprocess
from pathlib import Path

p = Path(r"C:\Users\Younis\.gemini\antigravity\scratch\voice_profiles\younis")
for f in p.glob("*.*"):
    if f.suffix in [".wav", ".mp3", ".ogg"]:
        cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(f)]
        try:
            dur = subprocess.check_output(cmd).decode().strip()
            print(f.name, dur + "s")
        except Exception as e:
            print(f.name, e)

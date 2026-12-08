import os, sys, time
from pathlib import Path

p = Path(r"C:\Users\Younis\.gemini\antigravity\scratch")
now = time.time()
print("--- Recent files in scratch ---")
for f in p.iterdir():
    try:
        mtime = f.stat().st_mtime
        if now - mtime < 6 * 3600:
            print(f"[{time.ctime(mtime)}] {f.name}")
    except:
        pass

p_voice = Path(r"C:\Users\Younis\.gemini\antigravity\scratch\voice_profiles\younis")
print("\n--- Files in voice_profiles/younis ---")
if p_voice.exists():
    for f in p_voice.iterdir():
        print(f"[{time.ctime(f.stat().st_mtime)}] {f.name} ({f.stat().st_size} bytes)")

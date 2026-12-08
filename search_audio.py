import os, sys, time
from pathlib import Path
import urllib.request

print("--- Checking Port 8000 ---")
try:
    req = urllib.request.urlopen("http://localhost:8000", timeout=2)
    print("Port 8000 response:", req.getcode(), req.read().decode('utf-8', errors='ignore')[:300])
except Exception as e:
    print("Port 8000 error:", e)

search_dirs = [
    Path(r"C:\Users\Younis\Downloads"),
    Path(r"C:\Users\Younis\Desktop"),
    Path(r"C:\Users\Younis\Documents"),
    Path(r"D:\motion_graphics_reels"),
    Path(r"D:\motion_graphics_reels\assets"),
    Path(r"C:\Users\Younis\AppData\Roaming\VoiceStudio"),
    Path(r"C:\Users\Younis\AppData\Local\VoiceStudio"),
    Path(r"C:\Users\Younis\.gemini\antigravity\scratch"),
]

print("\n--- Audio & Recent files ---")
now = time.time()
found = []
for sdir in search_dirs:
    if not sdir.exists():
        continue
    for root, dirs, files in os.walk(sdir):
        # don't go deep into node_modules or .git
        if any(ign in root for ign in ['.git', 'node_modules', '.cache', 'temp', 'venv']):
            continue
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in ['.wav', '.mp3', '.ogg', '.m4a', '.flac', '.aac', '.pth', '.pt', '.onnx']:
                fp = Path(root) / f
                try:
                    mtime = fp.stat().st_mtime
                    if now - mtime < 7 * 86400 or 'younis' in f.lower() or 'يونس' in f.lower():
                        found.append((mtime, fp, fp.stat().st_size))
                except Exception:
                    pass

found.sort(key=lambda x: x[0], reverse=True)
for mtime, fp, sz in found[:40]:
    print(f"[{time.ctime(mtime)}] ({sz // 1024} KB) {fp}")

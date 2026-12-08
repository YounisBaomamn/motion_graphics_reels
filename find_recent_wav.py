import os, time
from pathlib import Path

now = time.time()
search_roots = [
    Path(r"C:\Users\Younis\AppData\Roaming\VoiceStudio"),
    Path(r"C:\Users\Younis\AppData\Local\VoiceStudio"),
    Path(r"C:\Users\Younis\AppData\Local\Temp"),
    Path(r"C:\Users\Younis\Downloads"),
    Path(r"C:\Users\Younis\Music"),
]

for sroot in search_roots:
    if not sroot.exists():
        continue
    for root, dirs, files in os.walk(sroot):
        if any(ign in root for ign in ['.git', 'node_modules', '.uv-cache']):
            continue
        for f in files:
            if f.endswith(('.wav', '.mp3', '.ogg', '.m4a')):
                fp = Path(root) / f
                try:
                    mtime = fp.stat().st_mtime
                    if now - mtime < 3600 * 3:
                        print(f"[{time.ctime(mtime)}] ({fp.stat().st_size} bytes) {fp}")
                except:
                    pass

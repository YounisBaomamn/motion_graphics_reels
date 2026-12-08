import os, sys, glob
import urllib.request

for port in [3900, 5000, 8000, 8080, 7860, 9880, 50021]:
    url = f"http://localhost:{port}"
    try:
        req = urllib.request.urlopen(url, timeout=1)
        print(f"Port {port}: OPEN - code {req.getcode()}")
    except Exception as e:
        pass

# Also look for any newly created audio files or voice profiles on disk
print("\n--- Recent files in D:/motion_graphics_reels ---")
for root, dirs, files in os.walk("D:/motion_graphics_reels"):
    for f in files:
        if any(ext in f.lower() for ext in ['.wav', '.mp3', '.ogg', '.m4a', '.flac', '.json']):
            fp = os.path.join(root, f)
            try:
                mtime = os.path.getmtime(fp)
                # check if modified in last 7 days
                import time
                if time.time() - mtime < 7 * 86400:
                    if 'younis' in f.lower() or 'voice' in f.lower() or 'tone' in f.lower() or 'custom' in f.lower():
                        print(f"MATCH: {fp} (mtime: {time.ctime(mtime)})")
            except:
                pass

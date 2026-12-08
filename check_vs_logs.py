import os
from pathlib import Path

log_dir = Path(r"C:\Users\Younis\AppData\Roaming\VoiceStudio")
for root, dirs, files in os.walk(log_dir):
    for f in files:
        if f.endswith(".log"):
            fp = Path(root) / f
            print(fp, f"({fp.stat().st_size} bytes)")

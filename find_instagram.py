import os
from pathlib import Path

root = Path(r"d:\motion_graphics_reels")
found = []
for p in root.rglob("*.py"):
    try:
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if "instagram" in txt.lower() or "insta" in txt.lower() or "@" in txt:
            for line in txt.splitlines():
                if any(k in line.lower() for k in ["instagram", "insta", "@"]) and not line.strip().startswith("#"):
                    found.append((p.name, line.strip()))
    except Exception:
        pass

for f in found[:30]:
    print(f[0], ":", f[1])

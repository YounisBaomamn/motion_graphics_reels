import os, sys, time
from pathlib import Path

now = time.time()
print(f"Current time: {time.ctime(now)}")

dirs_to_check = [
    Path(r"C:\Users\Younis\Downloads"),
    Path(r"C:\Users\Younis\Desktop"),
    Path(r"D:\motion_graphics_reels"),
    Path(r"C:\Program Files"),
    Path(r"C:\Program Files (x86)"),
    Path(r"C:\Users\Younis\AppData\Local\Programs"),
    Path(r"C:\Users\Younis\.gemini\antigravity\scratch"),
]

print("\n=== RECENTLY CREATED / MODIFIED (Last 24 hours) ===")
recent_items = []
for d in dirs_to_check:
    if not d.exists():
        continue
    # For top level of Program Files
    if "Program Files" in str(d):
        for item in d.iterdir():
            try:
                mtime = item.stat().st_mtime
                if now - mtime < 24 * 3600:
                    recent_items.append((mtime, "DIR/APP", item))
            except:
                pass
        continue

    # For Downloads, Desktop, motion_graphics_reels, scratch:
    for root, dirs, files in os.walk(d):
        if any(ign in root for ign in ['.git', 'node_modules', '.cache']):
            continue
        for f in files:
            fp = Path(root) / f
            try:
                mtime = fp.stat().st_mtime
                if now - mtime < 24 * 3600:
                    recent_items.append((mtime, "FILE", fp))
            except:
                pass
        for sdir in dirs:
            dp = Path(root) / sdir
            try:
                mtime = dp.stat().st_mtime
                if now - mtime < 24 * 3600:
                    recent_items.append((mtime, "DIR", dp))
            except:
                pass

recent_items.sort(key=lambda x: x[0], reverse=True)
for mtime, typ, p in recent_items[:60]:
    sz = ""
    if typ == "FILE":
        try:
            sz = f" ({p.stat().st_size // 1024} KB)"
        except:
            pass
    print(f"[{time.ctime(mtime)}] [{typ}] {p}{sz}")

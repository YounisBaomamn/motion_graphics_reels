import os
import requests
from pathlib import Path

ANIM_DIR = Path(r"D:\motion_graphics_reels\assets\icons_animated")
ANIM_DIR.mkdir(parents=True, exist_ok=True)

LOTTIE_URLS = {
    # Public domain / CC0 Lottie animations for tech UI
    "success_check": "https://assets9.lottiefiles.com/packages/lf20_jbrwfydd.json",
    "ai_brain": "https://assets4.lottiefiles.com/packages/lf20_m6cu9nqm.json",
    "rocket_launch": "https://assets1.lottiefiles.com/packages/lf20_jcikwtux.json",
    "loading_dots": "https://assets3.lottiefiles.com/packages/lf20_b88nh30c.json",
    "sparkle_particles": "https://assets10.lottiefiles.com/packages/lf20_touohxv0.json",
}

headers = {"User-Agent": "Mozilla/5.0"}

def download_lotties():
    print(f"Downloading {len(LOTTIE_URLS)} Lottie animations...")
    for name, url in LOTTIE_URLS.items():
        out_p = ANIM_DIR / f"{name}.json"
        if out_p.exists() and out_p.stat().st_size > 0:
            print(f"  [✓] Exists: {name}.json")
            continue
        try:
            r = requests.get(url, headers=headers, timeout=10)
            if r.status_code == 200:
                out_p.write_text(r.text, encoding="utf-8")
                print(f"  [+] Downloaded: {name}.json ({len(r.content)} bytes)")
            else:
                print(f"  [-] Failed {name}: HTTP {r.status_code}")
        except Exception as e:
            print(f"  [-] Error {name}: {e}")

if __name__ == "__main__":
    download_lotties()

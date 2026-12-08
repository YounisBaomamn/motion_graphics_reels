import os
import requests
from pathlib import Path

BASE_DIR = Path(r"D:\motion_graphics_reels")
ICONS_SVG_DIR = BASE_DIR / "assets" / "icons" / "svg"
ICONS_PNG_DIR = BASE_DIR / "assets" / "icons" / "png"
ICONS_SVG_DIR.mkdir(parents=True, exist_ok=True)
ICONS_PNG_DIR.mkdir(parents=True, exist_ok=True)

TECH_ICONS = {
    "odoo": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/odoo.svg",
    "python": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/python.svg",
    "github": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/github.svg",
    "openai": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/openai.svg",
    "anthropic": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/anthropic.svg",
    "googlegemini": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/googlegemini.svg",
    "nextdotjs": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/nextdotjs.svg",
    "react": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/react.svg",
    "docker": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/docker.svg",
    "postgresql": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/postgresql.svg",
    "fastapi": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/fastapi.svg",
    "typescript": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/typescript.svg",
    "javascript": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/javascript.svg",
    "tailwindcss": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/tailwindcss.svg",
    "supabase": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/supabase.svg",
    "linux": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/linux.svg",
    "git": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/git.svg",
    "visualstudiocode": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/visualstudiocode.svg",
    "apple": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/apple.svg",
    "android": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/android.svg",
    "elevenlabs": "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/elevenlabs.svg",
}

LUCIDE_ICONS = {
    "sparkles": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/sparkles.svg",
    "bot": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/bot.svg",
    "terminal": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/terminal.svg",
    "code": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/code.svg",
    "zap": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/zap.svg",
    "shield_check": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/shield-check.svg",
    "database": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/database.svg",
    "layers": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/layers.svg",
    "cpu": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/cpu.svg",
    "check_circle": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/check-circle-2.svg",
    "mouse_pointer": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/mouse-pointer-click.svg",
    "bell": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/bell.svg",
    "sliders": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/sliders.svg",
    "rocket": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/rocket.svg",
    "trending_up": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/trending-up.svg",
    "workflow": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/workflow.svg",
    "refresh_cw": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/refresh-cw.svg",
}

headers = {"User-Agent": "Mozilla/5.0"}

def download_icons():
    all_icons = {**TECH_ICONS, **LUCIDE_ICONS}
    print(f"Starting download of {len(all_icons)} vector icons...")
    success = 0
    for name, url in all_icons.items():
        svg_file = ICONS_SVG_DIR / f"{name}.svg"
        if svg_file.exists() and svg_file.stat().st_size > 0:
            success += 1
            continue
        try:
            r = requests.get(url, headers=headers, timeout=10)
            if r.status_code == 200:
                svg_file.write_text(r.text, encoding="utf-8")
                success += 1
                print(f"  [+] Downloaded: {name}.svg")
            else:
                print(f"  [-] Failed {name}: HTTP {r.status_code}")
        except Exception as e:
            print(f"  [-] Error {name}: {e}")
    print(f"Completed: {success}/{len(all_icons)} icons ready in {ICONS_SVG_DIR}")

if __name__ == "__main__":
    download_icons()

import os
import requests
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"D:\motion_graphics_reels")
ICONS_SVG_DIR = BASE_DIR / "assets" / "icons" / "svg"
ICONS_PNG_DIR = BASE_DIR / "assets" / "icons" / "png"
ICONS_ANIM_DIR = BASE_DIR / "assets" / "icons_animated"
ICONS_PNG_DIR.mkdir(parents=True, exist_ok=True)
ICONS_ANIM_DIR.mkdir(parents=True, exist_ok=True)

# Fetch missing ones
headers = {"User-Agent": "Mozilla/5.0"}
FIXES = {
    "openai": "https://raw.githubusercontent.com/simple-icons/simple-icons/master/icons/openai.svg",
    "visualstudiocode": "https://raw.githubusercontent.com/simple-icons/simple-icons/master/icons/visualstudiocode.svg",
    "capcut": "https://raw.githubusercontent.com/simple-icons/simple-icons/master/icons/bytedance.svg",
    "check_circle": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/circle-check.svg",
    "sliders": "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/sliders-horizontal.svg",
}

for name, url in FIXES.items():
    svg_p = ICONS_SVG_DIR / f"{name}.svg"
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            svg_p.write_text(r.text, encoding="utf-8")
            print(f"[+] Fixed & saved {name}.svg")
    except Exception as e:
        print(f"[-] Error fetching {name}: {e}")

# Color mapping for brand icons
BRAND_COLORS = {
    "odoo": "#714B67",
    "python": "#3776AB",
    "github": "#181717",
    "openai": "#10A37F",
    "anthropic": "#D97706",
    "googlegemini": "#4285F4",
    "nextdotjs": "#000000",
    "react": "#61DAFB",
    "docker": "#2496ED",
    "postgresql": "#4169E1",
    "fastapi": "#009688",
    "typescript": "#3178C6",
    "javascript": "#F7DF1E",
    "tailwindcss": "#06B6D4",
    "supabase": "#3ECF8E",
    "linux": "#FCC624",
    "git": "#F05032",
    "visualstudiocode": "#007ACC",
    "apple": "#A2AAAD",
    "android": "#34A853",
    "elevenlabs": "#000000",
    # Lucide defaults
    "sparkles": "#C84B31",
    "bot": "#2563EB",
    "terminal": "#10B981",
    "code": "#8B5CF6",
    "zap": "#F59E0B",
    "shield_check": "#10B981",
    "database": "#6366F1",
    "layers": "#EC4899",
    "cpu": "#3B82F6",
    "check_circle": "#10B981",
    "mouse_pointer": "#C84B31",
    "bell": "#F59E0B",
    "sliders": "#64748B",
    "rocket": "#EF4444",
    "trending_up": "#10B981",
    "workflow": "#8B5CF6",
    "refresh_cw": "#06B6D4",
}

def render_svgs_to_png():
    svg_files = list(ICONS_SVG_DIR.glob("*.svg"))
    print(f"Rasterizing {len(svg_files)} SVGs to 512x512 transparent PNGs...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 512, "height": 512})
        
        for svg_path in svg_files:
            stem = svg_path.stem
            out_png = ICONS_PNG_DIR / f"{stem}.png"
            svg_content = svg_path.read_text(encoding="utf-8")
            
            color = BRAND_COLORS.get(stem, "#1E232A")
            
            # If lucide stroke icon, ensure stroke is colored
            if "stroke=" in svg_content:
                svg_content = svg_content.replace('stroke="currentColor"', f'stroke="{color}"')
            elif "fill=" in svg_content and not "fill=\"none\"" in svg_content:
                svg_content = svg_content.replace('fill="currentColor"', f'fill="{color}"')
                if not 'fill="' in svg_content:
                    svg_content = svg_content.replace('<path ', f'<path fill="{color}" ')
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    html, body {{
                        margin: 0;
                        padding: 0;
                        width: 512px;
                        height: 512px;
                        background: transparent;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                    }}
                    svg {{
                        width: 440px;
                        height: 440px;
                        color: {color};
                    }}
                </style>
            </head>
            <body>
                {svg_content}
            </body>
            </html>
            """
            page.set_content(html)
            page.screenshot(path=str(out_png), omit_background=True)
            print(f"  [✓] Rendered: {stem}.png")
            
        browser.close()
    print("All icons rasterized to high-res transparent PNGs successfully!")

if __name__ == "__main__":
    render_svgs_to_png()

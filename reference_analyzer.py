# -*- coding: utf-8 -*-
"""
Reference Video & Motion Graphics DNA Analyzer
Extracts visual style, color palettes, transition speeds, typography, and pacing
from reference videos (YouTube, Pinterest, MP4) to generate reproducible templates.
"""

import os
import sys
import json
import subprocess
from pathlib import Path

BASE_DIR = Path(r"D:\motion_graphics_reels")
TEMPLATES_DIR = BASE_DIR / "templates"
REFERENCES_DIR = BASE_DIR / "references"

class ReferenceAnalyzer:
    """Analyzes reference videos to extract color palettes and motion profiles."""
    
    SYSTEM_ANALYSIS_PROMPT = """
حلل المقطع المرفق أو الفيديو المرجعي بدقة واستخرج أسلوبه البصري والحركي بالتفصيل:
1. الألوان الرئيسية (Primary, Surface, Background, Accent).
2. نوع الخطوط المقترحة وأسلوب العرض (Kinetic Typography, Highlighting).
3. سرعة الانتقالات وحركة الفريمات (Easing, Zoom, Slide).
4. المؤثرات الصوتية المرافقة (SFX: Whoosh, Pop, Ambient).
ثم حولها إلى ملف إعدادات JSON مطابق لنظام templates/ في محرك الموشن جرافيك.
"""

    @classmethod
    def create_template_from_spec(cls, template_name: str, display_name: str, spec: dict) -> Path:
        target = TEMPLATES_DIR / f"{template_name}.json"
        with open(target, "w", encoding="utf-8") as f:
            json.dump(spec, f, ensure_ascii=False, indent=2)
        print(f"[✓] Created new template: {target}")
        return target

if __name__ == "__main__":
    print("Reference Video Analyzer ready.")

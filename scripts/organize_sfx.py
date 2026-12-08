import os
import shutil
from pathlib import Path

SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")

CATEGORIES = {
    "foley": [
        "click.wav", "key_click_1.wav", "key_click_2.wav", "key_click_3.wav",
        "mech_key_1.wav", "mech_key_2.wav", "mech_key_3.wav", "mech_key_4.wav",
        "paper_slide.wav", "camera_shutter.wav", "stamp_thud.wav"
    ],
    "ui": [
        "pop.wav", "pop_harmonic_1.wav", "pop_harmonic_2.wav", "pop_harmonic_3.wav", "pop_harmonic_4.wav",
        "code_success_chime.wav", "warm_chime.wav", "ding.wav", "tech_hud_ping.wav",
        "code_bug_warning.wav", "reject_cancel.wav"
    ],
    "transitions": [
        "whoosh.wav", "whip_cut.wav", "whip_whoosh_stereo.wav", "card_slide_1.wav",
        "card_slide_2.wav", "card_slide_3.wav", "migration_bounce.wav", "slash_strike.wav",
        "marker_strike.wav", "cinematic_impact.wav", "cinematic_riser.wav", "cinematic_sub_boom.wav",
        "glitch_digital.wav"
    ],
    "bgm": [
        "lofi_ambient.wav"
    ]
}

def organize_sfx():
    for cat, files in CATEGORIES.items():
        cat_dir = SFX_DIR / cat
        cat_dir.mkdir(parents=True, exist_ok=True)
        for fname in files:
            src = SFX_DIR / fname
            if src.exists():
                shutil.copy2(src, cat_dir / fname)
    print("SFX library organized into categorized folders (foley, ui, transitions, bgm)!")

if __name__ == "__main__":
    organize_sfx()

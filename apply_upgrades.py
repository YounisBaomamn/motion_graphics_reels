import sys
from pathlib import Path

script_path = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\render_final_reel.py")
content = script_path.read_text(encoding="utf-8")

# 1. Update _load_images to load icons
old_load_images = """    def _load_images(self):
        owl_p = IMAGES_DIR / "new_owl.png"
        self.owl_img = None
        if owl_p.exists():
            try:
                self.owl_img = Image.open(str(owl_p)).convert("RGBA")
            except Exception:
                pass"""

new_load_images = """    def _load_images(self):
        owl_p = IMAGES_DIR / "new_owl.png"
        self.owl_img = None
        if owl_p.exists():
            try:
                self.owl_img = Image.open(str(owl_p)).convert("RGBA")
            except Exception:
                pass
                
        # Load official tech & motion icons
        self.icons = {}
        icons_dir = ASSETS_DIR / "icons" / "png"
        if icons_dir.exists():
            for ico_f in icons_dir.glob("*.png"):
                try:
                    self.icons[ico_f.stem] = Image.open(str(ico_f)).convert("RGBA")
                except Exception:
                    pass

    def paste_icon(self, im: Image.Image, name: str, x: int, y: int, size: int = 32, alpha: float = 1.0):
        if hasattr(self, "icons") and name in self.icons and self.icons[name]:
            ico = self.icons[name].resize((size, size), Image.Resampling.LANCZOS)
            if alpha < 1.0:
                ico = ico.copy()
                r, g, b, a = ico.split()
                a = a.point(lambda p: int(p * alpha))
                ico = Image.merge("RGBA", (r, g, b, a))
            im.paste(ico, (x, y), ico)"""

if old_load_images in content:
    content = content.replace(old_load_images, new_load_images)

# 2. Update draw_ide_window to support icon_name
old_ide_def = """    def draw_ide_window(self, draw: ImageDraw.Draw, x1: int, y1: int, x2: int, y2: int, filename: str, code_tokens_lines: List[List[Tuple[str, Tuple]]]):"""

new_ide_def = """    def draw_ide_window(self, draw: ImageDraw.Draw, x1: int, y1: int, x2: int, y2: int, filename: str, code_tokens_lines: List[List[Tuple[str, Tuple]]], im: Optional[Image.Image] = None, icon_name: Optional[str] = None):"""

if old_ide_def in content:
    content = content.replace(old_ide_def, new_ide_def)

# Update file tab in draw_ide_window to draw the icon if provided
old_tab_code = """        # File tab
        tab_x = dot_x + len(dots) * 20 + 20
        font_tab = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 20)
        draw.text((tab_x, y1 + 12), filename, font=font_tab, fill=(180, 170, 200))"""

new_tab_code = """        # File tab
        tab_x = dot_x + len(dots) * 20 + 16
        if im is not None and icon_name:
            self.paste_icon(im, icon_name, tab_x, y1 + 11, size=22)
            tab_x += 28
        font_tab = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 20)
        draw.text((tab_x, y1 + 12), filename, font=font_tab, fill=(180, 170, 200))"""

if old_tab_code in content:
    content = content.replace(old_tab_code, new_tab_code)

# 3. Update Scene 1 call to draw_ide_window with javascript and typescript icons
old_ide_call_1 = """            self.draw_ide_window(draw, cx + 30, c1_y + 160, cx + cw - 30, c1_y + ch1 - 30, "DashboardParent.js", code1_tokens)"""
new_ide_call_1 = """            self.draw_ide_window(draw, cx + 30, c1_y + 160, cx + cw - 30, c1_y + ch1 - 30, "DashboardParent.js", code1_tokens, im=im, icon_name="javascript")"""
if old_ide_call_1 in content:
    content = content.replace(old_ide_call_1, new_ide_call_1)

old_ide_call_2 = """            self.draw_ide_window(draw, cx + 30, c2_y + 160, cx + cw - 30, c2_y + ch2 - 30, "DashboardPlugin.js", code2_tokens)"""
new_ide_call_2 = """            self.draw_ide_window(draw, cx + 30, c2_y + 160, cx + cw - 30, c2_y + ch2 - 30, "DashboardPlugin.js", code2_tokens, im=im, icon_name="typescript")"""
if old_ide_call_2 in content:
    content = content.replace(old_ide_call_2, new_ide_call_2)

# 4. Update Scene 3 to show tech icons on each pillar card
old_scene_3_pillar = """        for i, (p_title, p_desc, cir_clr, title_clr) in enumerate(pillars):
            p_start = 0.5 + i * 1.8
            p_prog = smooth_spring(clamp01((rel_t - p_start) / 0.75))
            if p_prog > 0:
                cy = int(start_y + i * (ch + gap) + (1 - p_prog) * 70)
                
                self.draw_rounded_rect(draw, (cx, cy, cx + cw, cy + ch), radius=26, fill=COLOR_CARD_DARK, outline=COLOR_CARD_BORDER, width=2)
                
                # Number Circle on RIGHT side (Consistent RTL layout)
                cir_d = 76
                cir_x = cx + cw - 35 - cir_d
                cir_y = cy + (ch - cir_d) // 2
                draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=cir_clr)
                draw.text((cir_x + cir_d // 2, cir_y + cir_d // 2), str(i + 1), font=font_num, fill=(255, 255, 255), anchor="mm")
                
                # Texts aligned to the right, just to the left of circle
                text_right = cir_x - 28
                
                # Title
                t_w = font_c_title.getbbox(p_title)[2]
                draw.text((text_right - t_w, cy + 42), p_title, font=font_c_title, fill=title_clr)
                
                # Description
                sh_desc = shape_ar(p_desc)
                d_w = font_c_desc.getbbox(sh_desc)[2]
                draw.text((text_right - d_w, cy + 112), sh_desc, font=font_c_desc, fill=(240, 240, 245))"""

new_scene_3_pillar = """        pillar_icons = ["layers", "shield_check", "zap", "rocket"]
        for i, (p_title, p_desc, cir_clr, title_clr) in enumerate(pillars):
            p_start = 0.5 + i * 1.8
            p_prog = smooth_spring(clamp01((rel_t - p_start) / 0.75))
            if p_prog > 0:
                cy = int(start_y + i * (ch + gap) + (1 - p_prog) * 70)
                
                self.draw_rounded_rect(draw, (cx, cy, cx + cw, cy + ch), radius=26, fill=COLOR_CARD_DARK, outline=COLOR_CARD_BORDER, width=2)
                
                # Tech Icon Box on LEFT side (Subtle SaaS Accent)
                ico_box_w = 64
                ico_box_h = 64
                ico_box_x = cx + 30
                ico_box_y = cy + (ch - ico_box_h) // 2
                self.draw_rounded_rect(draw, (ico_box_x, ico_box_y, ico_box_x + ico_box_w, ico_box_y + ico_box_h), 
                                       radius=16, fill=(28, 22, 38), outline=cir_clr, width=1)
                self.paste_icon(im, pillar_icons[i], ico_box_x + 14, ico_box_y + 14, size=36)
                
                # Number Circle on RIGHT side (Consistent RTL layout)
                cir_d = 76
                cir_x = cx + cw - 35 - cir_d
                cir_y = cy + (ch - cir_d) // 2
                draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=cir_clr)
                draw.text((cir_x + cir_d // 2, cir_y + cir_d // 2), str(i + 1), font=font_num, fill=(255, 255, 255), anchor="mm")
                
                # Texts aligned to the right, just to the left of circle
                text_right = cir_x - 28
                
                # Title
                t_w = font_c_title.getbbox(p_title)[2]
                draw.text((text_right - t_w, cy + 42), p_title, font=font_c_title, fill=title_clr)
                
                # Description
                sh_desc = shape_ar(p_desc)
                d_w = font_c_desc.getbbox(sh_desc)[2]
                draw.text((text_right - d_w, cy + 112), sh_desc, font=font_c_desc, fill=(240, 240, 245))"""

assert old_scene_3_pillar in content, "old_scene_3_pillar not found"
content = content.replace(old_scene_3_pillar, new_scene_3_pillar)

# 5. Update SFX Setup & Events
old_sfx_setup = """    # SFX Setup
    whoosh = SFX_DIR / "whoosh.wav"
    paper_slide = SFX_DIR / "paper_slide.wav"
    stamp_thud = SFX_DIR / "stamp_thud.wav"
    slash_strike = SFX_DIR / "slash_strike.wav"
    warm_chime = SFX_DIR / "warm_chime.wav"
    pop_1 = SFX_DIR / "pop_harmonic_1.wav"
    pop_2 = SFX_DIR / "pop_harmonic_2.wav"
    pop_3 = SFX_DIR / "pop_harmonic_3.wav"
    click_1 = SFX_DIR / "key_click_1.wav"
    click_2 = SFX_DIR / "key_click_2.wav"
    
    k1 = SFX_DIR / "mech_key_1.wav"
    k2 = SFX_DIR / "mech_key_2.wav"
    k3 = SFX_DIR / "mech_key_3.wav"
    k4 = SFX_DIR / "mech_key_4.wav"
    
    cs1 = SFX_DIR / "card_slide_1.wav"
    cs2 = SFX_DIR / "card_slide_2.wav"
    cs3 = SFX_DIR / "card_slide_3.wav"
    
    code_bug_warning = SFX_DIR / "code_bug_warning.wav"
    migration_bounce = SFX_DIR / "migration_bounce.wav"
    code_success_chime = SFX_DIR / "code_success_chime.wav" """

new_sfx_setup = """    # SFX Setup (Upgraded with new cinematic, stereo and tech sound design)
    whoosh = SFX_DIR / "whoosh.wav"
    whip_whoosh_stereo = SFX_DIR / "whip_whoosh_stereo.wav"
    cinematic_sub_boom = SFX_DIR / "cinematic_sub_boom.wav"
    cinematic_impact = SFX_DIR / "cinematic_impact.wav"
    glitch_digital = SFX_DIR / "glitch_digital.wav"
    tech_hud_ping = SFX_DIR / "tech_hud_ping.wav"
    cinematic_riser = SFX_DIR / "cinematic_riser.wav"
    
    paper_slide = SFX_DIR / "paper_slide.wav"
    stamp_thud = SFX_DIR / "stamp_thud.wav"
    slash_strike = SFX_DIR / "slash_strike.wav"
    warm_chime = SFX_DIR / "warm_chime.wav"
    pop_1 = SFX_DIR / "pop_harmonic_1.wav"
    pop_2 = SFX_DIR / "pop_harmonic_2.wav"
    pop_3 = SFX_DIR / "pop_harmonic_3.wav"
    click_1 = SFX_DIR / "key_click_1.wav"
    click_2 = SFX_DIR / "key_click_2.wav"
    
    k1 = SFX_DIR / "mech_key_1.wav"
    k2 = SFX_DIR / "mech_key_2.wav"
    k3 = SFX_DIR / "mech_key_3.wav"
    k4 = SFX_DIR / "mech_key_4.wav"
    
    cs1 = SFX_DIR / "card_slide_1.wav"
    cs2 = SFX_DIR / "card_slide_2.wav"
    cs3 = SFX_DIR / "card_slide_3.wav"
    
    code_bug_warning = SFX_DIR / "code_bug_warning.wav"
    migration_bounce = SFX_DIR / "migration_bounce.wav"
    code_success_chime = SFX_DIR / "code_success_chime.wav" """

old_events_block = """    sfx_events = [
        # Scene 0: Smooth orchestration with dedicated synced SFX
        (whoosh, s0 + 0.25, 0.20),
        (paper_slide, s0 + 0.80, 0.16),
        (whoosh, s0 + 1.00, 0.16),
        (pop_1, s0 + 1.50, 0.18),
        
        # Real Mechanical Keyboard typing for 'this.env' (8 letters, 1 per character)
        (k1, s0 + 2.30, 0.24),
        (k2, s0 + 2.45, 0.24),
        (k3, s0 + 2.60, 0.22),
        (k1, s0 + 2.75, 0.24),
        (k4, s0 + 2.90, 0.26),
        (k2, s0 + 3.05, 0.24),
        (k3, s0 + 3.20, 0.24),
        (k1, s0 + 3.35, 0.26),
        
        # Red Strike Line cutting across
        (slash_strike, s0 + 3.80, 0.32),
        
        # Bottom Pill expand + content fade
        (paper_slide, s0 + 4.70, 0.16),
        (warm_chime, s0 + 5.20, 0.22),
        
        # 3 Distinct Upward Card Slides (No repetitive pops!)
        (cs1, s0 + 6.20, 0.32),
        (cs2, s0 + 7.70, 0.32),
        (cs3, s0 + 9.20, 0.32),
        
        # Scene 1: Transition + OWL 2 card (Bug/Warning) + MIGRATION (Bounce) + OWL 3 card (Success Chime)
        (whoosh, s1 - 0.10, 0.22),
        (paper_slide, s1 + 0.60, 0.18),
        (code_bug_warning, s1 + 1.30, 0.35),
        (migration_bounce, s1 + 2.80, 0.32),
        (paper_slide, s1 + 3.80, 0.18),
        (code_success_chime, s1 + 4.40, 0.38),
        
        # Scene 2: 4 replacement rules (5-step synchronized audio)
        (whoosh, s2 - 0.10, 0.20),
        
        # Card 1 (0.6s)
        (cs1, s2 + 0.60, 0.24),
        (k1, s2 + 1.00, 0.18),
        (whoosh, s2 + 1.40, 0.12),
        (slash_strike, s2 + 1.80, 0.26),
        
        # Card 2 (3.2s)
        (cs2, s2 + 3.20, 0.24),
        (k2, s2 + 3.60, 0.18),
        (whoosh, s2 + 4.00, 0.12),
        (pop_1, s2 + 4.40, 0.22),
        
        # Card 3 (5.8s)
        (cs3, s2 + 5.80, 0.24),
        (k3, s2 + 6.20, 0.18),
        (whoosh, s2 + 6.60, 0.12),
        (code_success_chime, s2 + 7.00, 0.28),
        
        # Card 4 (8.4s)
        (cs1, s2 + 8.40, 0.24),
        (k1, s2 + 8.80, 0.18),
        (whoosh, s2 + 9.20, 0.12),
        (warm_chime, s2 + 9.60, 0.24),
        
        # Scene 3: 4 pillars
        (whoosh, s3 - 0.10, 0.22),
        (cs1, s3 + 0.50, 0.22),
        (cs2, s3 + 2.30, 0.22),
        (cs3, s3 + 4.10, 0.22),
        (warm_chime, s3 + 5.90, 0.26),
        
        # Scene 4: CTA
        (whoosh, s4 - 0.10, 0.22),
        (stamp_thud, s4 + 0.50, 0.24),
        (pop_1, s4 + 1.20, 0.20),
        (warm_chime, s4 + 1.80, 0.22),
    ]"""

new_events_block = """    sfx_events = [
        # Scene 0: Smooth orchestration with dedicated synced SFX
        (cinematic_sub_boom, s0 + 0.05, 0.45),
        (whip_whoosh_stereo, s0 + 0.25, 0.22),
        (paper_slide, s0 + 0.80, 0.16),
        (whoosh, s0 + 1.00, 0.16),
        (pop_1, s0 + 1.50, 0.18),
        
        # Real Mechanical Keyboard typing for 'this.env' (8 letters, 1 per character)
        (k1, s0 + 2.30, 0.24),
        (k2, s0 + 2.45, 0.24),
        (k3, s0 + 2.60, 0.22),
        (k1, s0 + 2.75, 0.24),
        (k4, s0 + 2.90, 0.26),
        (k2, s0 + 3.05, 0.24),
        (k3, s0 + 3.20, 0.24),
        (k1, s0 + 3.35, 0.26),
        
        # Digital Glitch + Sharp Slash Strike + Cinematic Impact for the red cancellation
        (glitch_digital, s0 + 3.75, 0.35),
        (slash_strike, s0 + 3.80, 0.32),
        (cinematic_impact, s0 + 3.82, 0.28),
        
        # Bottom Pill expand + content fade
        (paper_slide, s0 + 4.70, 0.16),
        (tech_hud_ping, s0 + 5.20, 0.28),
        
        # 3 Distinct Upward Card Slides (No repetitive pops!)
        (cs1, s0 + 6.20, 0.32),
        (cs2, s0 + 7.70, 0.32),
        (cs3, s0 + 9.20, 0.32),
        
        # Scene 1: Transition + OWL 2 card (Bug/Warning) + MIGRATION (Bounce) + OWL 3 card (Success Chime)
        (whip_whoosh_stereo, s1 - 0.12, 0.30),
        (paper_slide, s1 + 0.60, 0.18),
        (code_bug_warning, s1 + 1.30, 0.35),
        (migration_bounce, s1 + 2.80, 0.32),
        (paper_slide, s1 + 3.80, 0.18),
        (tech_hud_ping, s1 + 4.30, 0.26),
        (code_success_chime, s1 + 4.40, 0.38),
        
        # Scene 2: 4 replacement rules (5-step synchronized audio)
        (whip_whoosh_stereo, s2 - 0.12, 0.26),
        
        # Card 1 (0.6s)
        (cs1, s2 + 0.60, 0.24),
        (k1, s2 + 1.00, 0.18),
        (whoosh, s2 + 1.40, 0.12),
        (slash_strike, s2 + 1.80, 0.26),
        
        # Card 2 (3.2s)
        (cs2, s2 + 3.20, 0.24),
        (k2, s2 + 3.60, 0.18),
        (whoosh, s2 + 4.00, 0.12),
        (tech_hud_ping, s2 + 4.40, 0.26),
        
        # Card 3 (5.8s)
        (cs3, s2 + 5.80, 0.24),
        (k3, s2 + 6.20, 0.18),
        (whoosh, s2 + 6.60, 0.12),
        (code_success_chime, s2 + 7.00, 0.28),
        
        # Card 4 (8.4s)
        (cs1, s2 + 8.40, 0.24),
        (k1, s2 + 8.80, 0.18),
        (whoosh, s2 + 9.20, 0.12),
        (warm_chime, s2 + 9.60, 0.24),
        
        # Scene 3: 4 pillars
        (whip_whoosh_stereo, s3 - 0.12, 0.28),
        (cs1, s3 + 0.50, 0.22),
        (tech_hud_ping, s3 + 0.60, 0.24),
        (cs2, s3 + 2.30, 0.22),
        (cs3, s3 + 4.10, 0.22),
        (warm_chime, s3 + 5.90, 0.26),
        
        # Scene 4: CTA
        (whip_whoosh_stereo, s4 - 0.12, 0.28),
        (stamp_thud, s4 + 0.50, 0.24),
        (pop_1, s4 + 1.20, 0.20),
        (warm_chime, s4 + 1.80, 0.22),
    ]"""

if old_sfx_setup.strip() in content:
    content = content.replace(old_sfx_setup.strip(), new_sfx_setup.strip())

if old_events_block.strip() in content:
    content = content.replace(old_events_block.strip(), new_events_block.strip())

# 6. Add CapCut exporter call at the end
capcut_block = """    # Step 4: Export to CapCut Draft for final studio timeline
    try:
        sys.path.append(str(BASE_DIR / "scripts"))
        from export_to_capcut import create_capcut_draft
        draft_dir = create_capcut_draft("Odoo20_OWL3_Reel", str(out_reel), str(master_voice_wav), str(bgm_file))
        if draft_dir:
            print(f"🎬 CapCut Project Draft created successfully at: {draft_dir}")
    except Exception as e:
        print(f"Notice: CapCut draft export skipped: {e}")
"""

if 'create_capcut_draft' not in content:
    content = content.replace('print(f"\\n🎉 FULL PRODUCTION COMPLETE! Final Reel saved to:\\n{out_reel}")', 
                            'print(f"\\n🎉 FULL PRODUCTION COMPLETE! Final Reel saved to:\\n{out_reel}")\n\n' + capcut_block)

script_path.write_text(content, encoding="utf-8")
print("SUCCESS: render_final_reel.py successfully updated with new icons, SFX and CapCut draft exporter!")

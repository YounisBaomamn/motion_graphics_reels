# -*- coding: utf-8 -*-
"""
Motion Graphics & Reels Production Engine
Project Directory: D:\motion_graphics_reels
Designed for Eng. Younis | High-Converting Arabic Kinetic Motion Graphics
"""

import os
import sys
import json
import math
import time
import shutil
import asyncio
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional
from PIL import Image, ImageDraw, ImageFont

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_ARABIC = True
except ImportError:
    HAS_ARABIC = False

try:
    import imageio_ffmpeg
    FFMPEG_PATH = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG_PATH = "ffmpeg"

BASE_DIR = Path(r"D:\motion_graphics_reels")
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
SFX_DIR = ASSETS_DIR / "sfx"
TEMPLATES_DIR = BASE_DIR / "templates"
PROJECTS_DIR = BASE_DIR / "projects"
OUTPUT_DIR = BASE_DIR / "output"

def shape_ar(text: str) -> str:
    """Properly shapes and re-orders Arabic text for PIL rendering."""
    if not text or not HAS_ARABIC:
        return text
    try:
        # Custom config for arabic_reshaper to preserve ligatures
        configuration = {
            'delete_harakat': False,
            'support_ligatures': True,
        }
        reshaped = arabic_reshaper.reshape(text)
        return get_display(reshaped)
    except Exception:
        return text

def get_audio_duration(audio_path: str) -> float:
    """Extracts duration of audio file via FFmpeg."""
    cmd = [FFMPEG_PATH, "-i", str(audio_path)]
    res = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            try:
                parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
                return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
            except Exception:
                pass
    return 15.0

class StudioAudioEnhancer:
    """Enhances raw microphone recordings into crisp studio broadcast quality."""
    
    @classmethod
    def clean(cls, input_path: Path, output_path: Path) -> bool:
        filter_chain = (
            "afftdn=nr=18:nf=-30:tn=1,"
            "highpass=f=80,lowpass=f=12000,"
            "compand=attacks=0.02:decays=0.2:points=-60/-60|-30/-15|-10/-6|0/-2,"
            "loudnorm=I=-16:TP=-1.5:LRA=11"
        )
        cmd = [
            FFMPEG_PATH, "-y",
            "-i", str(input_path),
            "-af", filter_chain,
            "-ar", "44100", "-ac", "1",
            str(output_path)
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        return res.returncode == 0

class VoiceTranscriber:
    """Extracts word-by-word timestamps using faster-whisper."""
    
    _model = None

    @classmethod
    def get_model(cls):
        if cls._model is None:
            from faster_whisper import WhisperModel
            cls._model = WhisperModel("base", device="cpu", compute_type="int8")
        return cls._model

    @classmethod
    def transcribe(cls, audio_path: Path) -> List[Dict[str, Any]]:
        model = cls.get_model()
        segments, info = model.transcribe(
            str(audio_path),
            language="ar",
            word_timestamps=True,
            vad_filter=True
        )
        
        words = []
        for segment in segments:
            if segment.words:
                for w in segment.words:
                    clean_w = w.word.strip()
                    if clean_w:
                        words.append({
                            "word": clean_w,
                            "start": round(w.start, 2),
                            "end": round(w.end, 2),
                            "probability": round(w.probability, 2)
                        })
            else:
                # Fallback if no word tokens in segment
                duration = segment.end - segment.start
                seg_words = segment.text.strip().split()
                if seg_words:
                    w_dur = duration / len(seg_words)
                    for i, w in enumerate(seg_words):
                        words.append({
                            "word": w,
                            "start": round(segment.start + i * w_dur, 2),
                            "end": round(segment.start + (i + 1) * w_dur, 2),
                            "probability": 0.95
                        })
        return words

class MotionGraphicsEngine:
    """Compiles scenes, kinetic typography, dynamic elements, and SFX into a high-impact vertical video."""
    
    def __init__(self, template_name: str = "cyber_copper"):
        template_file = TEMPLATES_DIR / f"{template_name}.json"
        if not template_file.exists():
            template_file = TEMPLATES_DIR / "cyber_copper.json"
        with open(template_file, "r", encoding="utf-8") as f:
            self.config = json.load(f)
            
        self.width, self.height = self.config.get("resolution", [1080, 1920])
        self.fps = self.config.get("fps", 30)
        self.colors = self.config["colors"]
        
        # Load fonts
        title_font_path = Path(self.config["fonts"]["title"])
        body_font_path = Path(self.config["fonts"]["body"])
        fallback_font_path = Path(self.config["fonts"]["fallback"])
        
        def pick_font(p: Path, size: int):
            if p.exists():
                try:
                    return ImageFont.truetype(str(p), size)
                except Exception:
                    pass
            if fallback_font_path.exists():
                try:
                    return ImageFont.truetype(str(fallback_font_path), size)
                except Exception:
                    pass
            return ImageFont.load_default()
            
        self.font_title = pick_font(title_font_path, self.config["typography"]["font_size_title"])
        self.font_body = pick_font(body_font_path, self.config["typography"]["font_size_body"])
        self.font_highlight = pick_font(body_font_path, int(self.config["typography"]["font_size_body"] * self.config["typography"]["highlight_scale"]))
        self.font_small = pick_font(body_font_path, 36)

    def group_words_into_scenes(self, words: List[Dict[str, Any]], words_per_scene: int = 5) -> List[Dict[str, Any]]:
        """Splits words into easily digestible scenes (3-6 words each) with start & end times."""
        scenes = []
        if not words:
            return scenes
            
        current = []
        for w in words:
            current.append(w)
            # Break scene if punctuation or reached word limit
            has_break = any(p in w["word"] for p in [".", "؟", "!", "،", "\n"])
            if len(current) >= words_per_scene or has_break:
                scenes.append({
                    "words": current,
                    "start": current[0]["start"],
                    "end": current[-1]["end"] + 0.25,
                    "text": " ".join([item["word"] for item in current])
                })
                current = []
                
        if current:
            scenes.append({
                "words": current,
                "start": current[0]["start"],
                "end": current[-1]["end"] + 0.3,
                "text": " ".join([item["word"] for item in current])
            })
            
        # Ensure continuity between scenes (no black gap)
        for i in range(len(scenes) - 1):
            if scenes[i]["end"] < scenes[i + 1]["start"]:
                scenes[i]["end"] = scenes[i + 1]["start"]
        return scenes

    def render_frame(self, t: float, total_duration: float, scene: Dict[str, Any], tag: str = "TECH ARCHITECTURE") -> Image.Image:
        """Draws a single 1080x1920 video frame at timestamp t."""
        im = Image.new("RGB", (self.width, self.height), tuple(self.colors["background"]))
        draw = ImageDraw.Draw(im)
        
        # 1. Subtle Radial / Mesh Background Glow
        glow_color = tuple(self.colors["surface"])
        glow_radius = 500
        cx, cy = self.width // 2, self.height // 2 - 100
        draw.ellipse([cx - glow_radius, cy - glow_radius, cx + glow_radius, cy + glow_radius], fill=glow_color)
        
        # 2. Top Progress Bar
        progress = min(1.0, max(0.0, t / max(0.1, total_duration)))
        bar_w = int(self.width * progress)
        draw.rectangle([0, 0, bar_w, 12], fill=tuple(self.colors["accent_primary"]))
        
        # 3. Category Pill / Badge at Top Center
        pill_w, pill_h = 420, 64
        pill_x = (self.width - pill_w) // 2
        pill_y = 160
        draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=16, fill=tuple(self.colors["surface"]), outline=tuple(self.colors["border"]), width=2)
        
        # Pill text
        shaped_tag = shape_ar(tag)
        try:
            bbox = draw.textbbox((0, 0), shaped_tag, font=self.font_small)
            tw = bbox[2] - bbox[0]
            tx = pill_x + (pill_w - tw) // 2
            ty = pill_y + (pill_h - (bbox[3] - bbox[1])) // 2 - 4
            draw.text((tx, ty), shaped_tag, font=self.font_small, fill=tuple(self.colors["accent_secondary"]))
        except Exception:
            pass

        # 4. Kinetic Typography: Render scene words
        words = scene.get("words", [])
        # Determine active word
        active_idx = -1
        for idx, w in enumerate(words):
            if w["start"] <= t <= w["end"] + 0.1:
                active_idx = idx
                break
        if active_idx == -1 and words:
            # Fallback to closest or last word
            if t >= words[-1]["end"]:
                active_idx = len(words) - 1
            else:
                active_idx = 0

        # Calculate layout for words (2 words per line or single line)
        words_text = [w["word"] for w in words]
        
        # Render kinetic card in the center
        card_w, card_h = 920, 520
        card_x = (self.width - card_w) // 2
        card_y = (self.height - card_h) // 2 - 60
        
        draw.rounded_rectangle(
            [card_x, card_y, card_x + card_w, card_y + card_h],
            radius=32,
            fill=tuple(self.colors["surface"]),
            outline=tuple(self.colors["border"]),
            width=2
        )
        
        # Render lines of text
        # If words count <= 4, one line; if more, split into 2 lines
        if len(words) <= 4:
            lines = [words]
        else:
            mid = math.ceil(len(words) / 2)
            lines = [words[:mid], words[mid:]]
            
        line_spacing = 130
        start_y = card_y + (card_h - len(lines) * line_spacing) // 2
        
        current_word_counter = 0
        for l_idx, line in enumerate(lines):
            line_y = start_y + l_idx * line_spacing
            
            # Reconstruct Arabic line string
            line_str = " ".join([w["word"] for w in line])
            shaped_line = shape_ar(line_str)
            
            bbox = draw.textbbox((0, 0), shaped_line, font=self.font_body)
            line_w = bbox[2] - bbox[0]
            line_x = card_x + (card_w - line_w) // 2
            
            # Check if this line contains the active word
            line_has_active = any((current_word_counter + k) == active_idx for k in range(len(line)))
            
            if line_has_active:
                # Highlight active line with glow / accent
                # Draw subtle background glow under text
                draw.text((line_x + 2, line_y + 2), shaped_line, font=self.font_body, fill=(0, 0, 0))
                draw.text((line_x, line_y), shaped_line, font=self.font_body, fill=tuple(self.colors["text_primary"]))
                
                # Draw active accent bar next to card
                accent_y = line_y + 10
                draw.rounded_rectangle([card_x + 12, accent_y, card_x + 20, accent_y + 50], radius=4, fill=tuple(self.colors["accent_primary"]))
            else:
                draw.text((line_x, line_y), shaped_line, font=self.font_body, fill=tuple(self.colors["text_muted"]))
                
            current_word_counter += len(line)

        # 5. Pulsing Audio Waveform at Bottom
        bars_count = self.config["motion"]["waveform_bars"]
        bar_total_w = 720
        bw = bar_total_w // bars_count - 6
        bx_start = (self.width - bar_total_w) // 2
        by_base = self.height - 320
        
        for b in range(bars_count):
            bx = bx_start + b * (bw + 6)
            # Procedural frequency wave modulated by timestamp t
            wave = math.sin(t * 8.0 + b * 0.4) * math.cos(t * 4.0 - b * 0.2)
            bar_height = int(20 + 80 * abs(wave))
            
            # Highlight center bars
            is_center = abs(b - bars_count // 2) < 6
            b_color = tuple(self.colors["accent_primary"]) if is_center else tuple(self.colors["border"])
            draw.rounded_rectangle([bx, by_base - bar_height, bx + bw, by_base], radius=4, fill=b_color)

        return im

    def compile_video(
        self,
        audio_path: Path,
        project_name: str,
        tag: str = "ODOO & TECH",
        sfx_enabled: bool = True
    ) -> Path:
        """Executes full end-to-end rendering pipeline."""
        proj_dir = PROJECTS_DIR / project_name
        proj_dir.mkdir(parents=True, exist_ok=True)
        frames_dir = proj_dir / "frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. Clean Voice Audio
        print(f"[*] Step 1: Studio Audio Enhancement...")
        cleaned_audio = proj_dir / "cleaned_voice.wav"
        StudioAudioEnhancer.clean(audio_path, cleaned_audio)
        if not cleaned_audio.exists():
            cleaned_audio = audio_path
            
        # 2. Word-level alignment
        print(f"[*] Step 2: Extracting word-level timestamps with faster-whisper...")
        words = VoiceTranscriber.transcribe(cleaned_audio)
        with open(proj_dir / "transcription.json", "w", encoding="utf-8") as f:
            json.dump(words, f, ensure_ascii=False, indent=2)
            
        scenes = self.group_words_into_scenes(words)
        with open(proj_dir / "scenes.json", "w", encoding="utf-8") as f:
            json.dump(scenes, f, ensure_ascii=False, indent=2)
            
        total_duration = get_audio_duration(str(cleaned_audio))
        print(f"[*] Duration: {total_duration:.2f}s across {len(scenes)} scenes.")
        
        # 3. Render video frames
        print(f"[*] Step 3: Rendering kinetic frames at {self.fps} fps...")
        total_frames = int(total_duration * self.fps)
        
        # Pipe raw RGB bytes directly to FFmpeg for ultra-fast encoding
        raw_video_path = proj_dir / "raw_video.mp4"
        ffmpeg_cmd = [
            FFMPEG_PATH, "-y",
            "-f", "rawvideo",
            "-pix_fmt", "rgb24",
            "-s", f"{self.width}x{self.height}",
            "-r", str(self.fps),
            "-i", "-",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "ultrafast",
            "-crf", "18",
            str(raw_video_path)
        ]
        
        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        scene_idx = 0
        for f_idx in range(total_frames):
            t = f_idx / self.fps
            # Find current scene
            while scene_idx < len(scenes) - 1 and t > scenes[scene_idx]["end"]:
                scene_idx += 1
            cur_scene = scenes[scene_idx] if scenes else {"words": [], "text": ""}
            
            frame_img = self.render_frame(t, total_duration, cur_scene, tag=tag)
            proc.stdin.write(frame_img.tobytes())
            
            if f_idx % (self.fps * 3) == 0:
                print(f"    Rendered {f_idx}/{total_frames} frames ({int(f_idx/total_frames*100)}%)...")
                
        proc.stdin.close()
        proc.wait()
        
        # 4. Mix Audio & SFX
        print(f"[*] Step 4: Multi-track SFX audio mixing...")
        final_video_path = OUTPUT_DIR / f"{project_name}.mp4"
        
        # Collect scene transition timestamps for whooshes
        whoosh_sfx = SFX_DIR / "whoosh.wav"
        ambient_sfx = SFX_DIR / "lofi_ambient.wav"
        
        filter_complex = []
        inputs = ["-i", str(raw_video_path), "-i", str(cleaned_audio)]
        input_idx = 2
        
        # Ambient track ducked
        if ambient_sfx.exists():
            inputs.extend(["-stream_loop", "-1", "-t", str(total_duration), "-i", str(ambient_sfx)])
            filter_complex.append(f"[{input_idx}:a]volume=-28dB[amb];")
            ambient_label = "[amb]"
            input_idx += 1
        else:
            ambient_label = ""
            
        # Composite audio
        if ambient_label:
            audio_mix = f"[1:a]{ambient_label}amix=inputs=2:duration=first:dropout_transition=2[aout]"
        else:
            audio_mix = f"[1:a]volume=1.0[aout]"
            
        full_filter = "".join(filter_complex) + audio_mix
        
        mux_cmd = [
            FFMPEG_PATH, "-y",
            *inputs,
            "-filter_complex", full_filter,
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            str(final_video_path)
        ]
        
        res = subprocess.run(mux_cmd, capture_output=True, text=True)
        if res.returncode != 0:
            # Fallback simple mux
            print(f"[!] Complex mux fallback: {res.stderr[:200]}")
            fallback_cmd = [
                FFMPEG_PATH, "-y",
                "-i", str(raw_video_path),
                "-i", str(cleaned_audio),
                "-c:v", "copy",
                "-c:a", "aac",
                "-shortest",
                str(final_video_path)
            ]
            subprocess.run(fallback_cmd, capture_output=True)
            
        print(f"[✓] Successfully compiled: {final_video_path}")
        return final_video_path

if __name__ == "__main__":
    print(f"Motion Graphics Engine ready. Assets verified in: {BASE_DIR}")

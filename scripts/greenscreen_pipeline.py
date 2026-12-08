# -*- coding: utf-8 -*-
"""
Green Screen Ingestion & Chroma-Key Pipeline
Downloads green-screen motion graphic elements from YouTube (e.g. Global Kreators),
auto-detects the exact green key color, strips the background with FFmpeg chromakey + despill,
and registers transparent RGBA .mov overlays in assets/overlays/catalog.json.
"""

import argparse
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import av
import cv2
import numpy as np
from PIL import Image

BASE_DIR = Path(r"D:\motion_graphics_reels")
OVERLAYS_DIR = BASE_DIR / "assets" / "overlays"
RAW_DIR = OVERLAYS_DIR / "raw"
KEYED_DIR = OVERLAYS_DIR / "keyed"
THUMBS_DIR = OVERLAYS_DIR / "thumbs"
CATALOG_PATH = OVERLAYS_DIR / "catalog.json"

for _d in (OVERLAYS_DIR, RAW_DIR, KEYED_DIR, THUMBS_DIR):
    _d.mkdir(parents=True, exist_ok=True)


def load_catalog() -> Dict:
    if CATALOG_PATH.exists():
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return {"overlays": {}}


def save_catalog(data: Dict) -> None:
    CATALOG_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def download_youtube_clip(url_or_id: str, name: str) -> Path:
    """Download a YouTube video (max 1080p MP4) into assets/overlays/raw/."""
    url = url_or_id if url_or_id.startswith("http") else f"https://www.youtube.com/watch?v={url_or_id}"
    out_path = RAW_DIR / f"{name}.mp4"
    if out_path.exists() and out_path.stat().st_size > 10_000:
        return out_path
    cmd = [
        "yt-dlp",
        "-f",
        "bestvideo[height<=1080][ext=mp4]/best[height<=1080][ext=mp4]/best[height<=1080]",
        "--no-audio",
        "-o",
        str(out_path),
        url,
    ]
    subprocess.run(cmd, check=True)
    return out_path


def find_green_segment(video_path: Path, scan_step: float = 1.5) -> Tuple[float, str]:
    """Scan video to skip channel intros and find the first true green-screen timestamp + hex."""
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = total_frames / fps if fps else 30.0

    t = 0.5
    while t < min(duration - 1.0, 25.0):
        frame_idx = min(int(t * fps), max(0, total_frames - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ok, frame = cap.read()
        if ok and frame is not None:
            h, w, _ = frame.shape
            pts = [(20, 20), (20, w - 20), (h - 20, 20), (h - 20, w - 20)]
            green_corners = 0
            last_hex = "0x00FF00"
            for py, px in pts:
                b, g, r = [int(x) for x in frame[py, px]]
                if g > r + 35 and g > b + 35 and g > 80:
                    green_corners += 1
                    last_hex = f"0x{r:02X}{g:02X}{b:02X}"
            if green_corners >= 3:
                cap.release()
                return (round(t + 0.3, 2), last_hex)
        t += scan_step
    cap.release()
    return (0.0, "0x00FF00")


def key_green_screen(
    raw_path: Path,
    name: str,
    start: Optional[float] = None,
    duration: float = 5.0,
    target_width: int = 1080,
) -> Tuple[Path, float, int, int, int]:
    """Strip green background with vectorized NumPy chroma-key + despill into RGBA PNG sequence."""
    out_dir = KEYED_DIR / name
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.png"):
        old.unlink()

    auto_start, _ = find_green_segment(raw_path)
    actual_start = auto_start if start is None else start

    cap = cv2.VideoCapture(str(raw_path))
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1920)
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1080)
    out_w = target_width
    out_h = max(2, int(round(src_h * (target_width / src_w))) & ~1)

    start_frame = int(actual_start * fps)
    max_frames = int(duration * fps)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    saved = 0
    for idx in range(max_frames):
        ok, bgr = cap.read()
        if not ok or bgr is None:
            break
        if bgr.shape[1] != out_w or bgr.shape[0] != out_h:
            bgr = cv2.resize(bgr, (out_w, out_h), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        r = rgb[:, :, 0].astype(np.int16)
        g = rgb[:, :, 1].astype(np.int16)
        b = rgb[:, :, 2].astype(np.int16)

        green_excess = g - np.maximum(r, b)
        alpha = (np.clip((38 - green_excess) / 26.0, 0.0, 1.0) * 255.0).astype(np.uint8)
        rgb[:, :, 1] = np.where(green_excess > 10, np.minimum(g, np.maximum(r, b)), g).astype(np.uint8)

        rgba = np.dstack([rgb, alpha])
        Image.fromarray(rgba, mode="RGBA").save(out_dir / f"{idx:04d}.png", compress_level=1)
        saved += 1

    cap.release()

    # Save a mid-clip thumbnail over a dark slate background for quick visual QA
    thumb_path = THUMBS_DIR / f"{name}.png"
    probe_t = max(0.2, duration * 0.45)
    frame_img = read_overlay_frame(out_dir, probe_t, fps=fps)
    if frame_img is not None:
        bg = Image.new("RGBA", frame_img.size, (26, 30, 38, 255))
        bg.alpha_composite(frame_img)
        bg.save(thumb_path)

    return out_dir, fps, saved, out_w, out_h


def ingest_overlay(
    url_or_id: str,
    name: str,
    category: str,
    start: Optional[float] = None,
    duration: float = 5.0,
    similarity: float = 0.18,
    blend: float = 0.08,
    target_width: int = 1080,
) -> Dict:
    """Download, key, thumbnail, and register a green screen overlay in catalog.json."""
    raw_path = download_youtube_clip(url_or_id, name)
    frames_dir, fps, frames, w, h = key_green_screen(
        raw_path,
        name=name,
        start=start,
        duration=duration,
        target_width=target_width,
    )

    entry = {
        "name": name,
        "category": category,
        "source": url_or_id,
        "frames_dir": str(frames_dir),
        "thumb_path": str(THUMBS_DIR / f"{name}.png"),
        "width": w,
        "height": h,
        "fps": round(fps, 2),
        "duration": round(frames / fps, 2) if fps else duration,
    }
    cat = load_catalog()
    cat["overlays"][name] = entry
    save_catalog(cat)
    return entry


class OverlayPlayer:
    """Lightweight frame cache for compositing transparent PNG-sequence overlays onto PIL frames."""

    def __init__(self, frames_dir: Path, fps: float = 30.0):
        self.frames_dir = Path(frames_dir)
        self.frame_paths = sorted(self.frames_dir.glob("*.png"))
        self.fps = fps

    def get_frame(self, t_sec: float, loop: bool = True) -> Optional[Image.Image]:
        if not self.frame_paths:
            return None
        idx = int(t_sec * self.fps)
        idx = (idx % len(self.frame_paths)) if loop else min(idx, len(self.frame_paths) - 1)
        return Image.open(self.frame_paths[idx]).convert("RGBA")


def read_overlay_frame(frames_dir: Path, t_sec: float, fps: float = 30.0) -> Optional[Image.Image]:
    """Read a single RGBA frame at t_sec from a keyed PNG-sequence directory."""
    paths = sorted(Path(frames_dir).glob("*.png"))
    if not paths:
        return None
    idx = max(0, int(t_sec * fps)) % len(paths)
    return Image.open(paths[idx]).convert("RGBA")


def composite_overlay(
    canvas: Image.Image,
    overlay_img: Optional[Image.Image],
    center: Tuple[int, int] = (540, 960),
    scale: float = 1.0,
    opacity: float = 1.0,
) -> Image.Image:
    """Composite a transparent RGBA overlay centered at (x, y) onto a PIL canvas."""
    if overlay_img is None:
        return canvas
    ov = overlay_img
    if scale != 1.0:
        nw = max(1, int(ov.width * scale))
        nh = max(1, int(ov.height * scale))
        ov = ov.resize((nw, nh), Image.Resampling.LANCZOS)
    if opacity < 1.0:
        r, g, b, a = ov.split()
        a = a.point(lambda p: int(p * opacity))
        ov = Image.merge("RGBA", (r, g, b, a))
    x = center[0] - ov.width // 2
    y = center[1] - ov.height // 2
    out = canvas.copy()
    out.alpha_composite(ov, dest=(x, y))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest & key a YouTube green screen overlay.")
    parser.add_argument("source", help="YouTube URL or video ID")
    parser.add_argument("--name", required=True, help="Local overlay name (e.g. arrow_callout)")
    parser.add_argument("--category", default="motion", help="Category (arrow, hud, sparkle, button, papercut, y2k, social)")
    parser.add_argument("--start", type=float, default=0.0, help="Start timestamp in seconds")
    parser.add_argument("--duration", type=float, default=6.0, help="Duration in seconds")
    parser.add_argument("--similarity", type=float, default=0.16, help="Chromakey similarity")
    parser.add_argument("--blend", type=float, default=0.08, help="Chromakey blend")
    args = parser.parse_args()

    res = ingest_overlay(
        args.source,
        name=args.name,
        category=args.category,
        start=args.start,
        duration=args.duration,
        similarity=args.similarity,
        blend=args.blend,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))

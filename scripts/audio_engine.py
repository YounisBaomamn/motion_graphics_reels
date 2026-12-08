# -*- coding: utf-8 -*-
"""
Dedicated Audio Production Engine for Motion Graphics Reels.
Separates speech synthesis, segmentation, acoustic processing, multitrack mixing,
ducking, and mastering/export from video rendering scripts.

Reuses existing environment tools: FFmpeg 7.1, FFprobe 9.0.2, Python wave, NumPy,
and the existing ElevenLabs cloned voice (o2VTdHgIhw3GJ3Kn3rKY).
"""

import os
import re
import json
import wave
import base64
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Union

import numpy as np
import requests


DEFAULT_VOICE_ID = "S3DBztgoWZe9kEGifsgg"  # younis_studio_v2 (clean 48kHz studio clone)
DEFAULT_MODEL_ID = "eleven_multilingual_v2"
DEFAULT_SAMPLE_RATE = 44100


@dataclass
class VoiceSettings:
    """Verified ElevenLabs cloned voice settings (Variant 1 Expressive)."""
    stability: float = 0.40
    similarity_boost: float = 0.72
    style: float = 0.15
    speed: float = 1.00
    use_speaker_boost: bool = True

    def to_dict(self) -> Dict:
        return {
            "stability": self.stability,
            "similarity_boost": self.similarity_boost,
            "style": self.style,
            "speed": self.speed,
            "use_speaker_boost": self.use_speaker_boost,
        }


@dataclass
class ProcessingConfig:
    """Acoustic processing and mastering configuration."""
    speed: float = 1.0
    highpass_hz: int = 80
    warmth_freq_hz: int = 220
    warmth_gain_db: float = 2.2
    clarity_freq_hz: int = 4500
    clarity_gain_db: float = 2.8
    enable_compression: bool = True
    enable_noise_reduction: bool = False
    noise_reduction_db: float = 14.0
    noise_floor_db: float = -45.0
    target_lufs: float = -14.0
    true_peak_db: float = -1.5
    lra: float = 7.0


@dataclass
class SFXCue:
    """Single sound effect cue on the timeline."""
    path: Union[str, Path]
    delay_ms: int = 0
    volume: float = 0.16
    fade_in_ms: int = 0
    fade_out_ms: int = 0


def probe_duration(audio_path: Union[str, Path]) -> float:
    """Return duration in seconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ]
    out = subprocess.check_output(cmd, stderr=subprocess.STDOUT).decode().strip()
    return float(out)


def analyze_audio(audio_path: Union[str, Path]) -> Dict[str, float]:
    """Measure Integrated LUFS, True Peak, Mean Volume, Max Volume, and Duration."""
    dur = probe_duration(audio_path)

    # EBU R128 loudness scan
    cmd_r128 = [
        "ffmpeg", "-nostats", "-i", str(audio_path),
        "-filter_complex", "ebur128=peak=true",
        "-f", "null", "-",
    ]
    res_r128 = subprocess.run(cmd_r128, capture_output=True, text=True)
    stderr_r128 = res_r128.stderr

    integrated_lufs = None
    true_peak = None
    m_i = re.search(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", stderr_r128)
    # Grab the Summary block values (last occurrences)
    all_i = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", stderr_r128)
    all_tp = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", stderr_r128)
    if all_i:
        integrated_lufs = float(all_i[-1])
    if all_tp:
        true_peak = float(all_tp[-1])

    # Volume detect for RMS/max
    cmd_vol = [
        "ffmpeg", "-i", str(audio_path),
        "-af", "volumedetect",
        "-f", "null", "-",
    ]
    res_vol = subprocess.run(cmd_vol, capture_output=True, text=True)
    m_mean = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", res_vol.stderr)
    m_max = re.search(r"max_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", res_vol.stderr)

    return {
        "duration_s": round(dur, 3),
        "integrated_lufs": integrated_lufs,
        "true_peak_dbfs": true_peak,
        "mean_volume_db": float(m_mean.group(1)) if m_mean else None,
        "max_volume_db": float(m_max.group(1)) if m_max else None,
    }


def _build_atempo_chain(speed: float) -> str:
    """Build valid FFmpeg atempo filter chain for any speed > 0."""
    if abs(speed - 1.0) < 1e-4:
        return ""
    filters = []
    s = speed
    while s < 0.5:
        filters.append("atempo=0.5")
        s /= 0.5
    while s > 2.0:
        filters.append("atempo=2.0")
        s /= 2.0
    filters.append(f"atempo={s:.4f}")
    return ",".join(filters)


def scale_timestamps(items: List[Dict], speed: float) -> List[Dict]:
    """Scale start/end/duration timestamps by 1/speed when post-synthesis atempo is applied."""
    if abs(speed - 1.0) < 1e-4 or speed <= 0:
        return [dict(item) for item in items]
    scaled = []
    for item in items:
        row = dict(item)
        for key in ("start", "end", "start_s", "end_s", "duration", "duration_s"):
            if key in row and isinstance(row[key], (int, float)):
                row[key] = round(row[key] / speed, 3)
        scaled.append(row)
    return scaled


class AudioSegmenter:
    """Handles text paragraph splitting, WAV trimming, and natural pause merging."""

    @staticmethod
    def split_paragraphs(script_text: str) -> List[Dict[str, str]]:
        """Split a raw script into structured paragraph sections."""
        raw_parts = [p.strip() for p in re.split(r"\n\s*\n+", script_text.strip()) if p.strip()]
        return [{"id": f"p_{i+1}", "text": part} for i, part in enumerate(raw_parts)]

    @staticmethod
    def trim_audio(
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        start_s: float = 0.0,
        end_s: Optional[float] = None,
        sample_rate: int = DEFAULT_SAMPLE_RATE,
    ) -> Path:
        """Trim an audio file cleanly using FFmpeg."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = ["ffmpeg", "-y", "-ss", f"{start_s:.3f}"]
        if end_s is not None:
            cmd.extend(["-to", f"{end_s:.3f}"])
        cmd.extend([
            "-i", str(input_path),
            "-ar", str(sample_rate), "-ac", "1", "-c:a", "pcm_s16le",
            str(output_path),
        ])
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return output_path

    @staticmethod
    def merge_segments(
        segment_paths: List[Union[str, Path]],
        output_path: Union[str, Path],
        default_pause_s: float = 0.75,
        pause_overrides: Optional[Dict[int, float]] = None,
        fade_in_ms: int = 25,
        fade_out_ms: int = 60,
        sample_rate: int = DEFAULT_SAMPLE_RATE,
    ) -> Tuple[Path, List[Dict]]:
        """
        Merge WAV segments with smooth edge fades and configurable dithered pauses.
        Returns (output_path, timeline_metadata).
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        pause_overrides = pause_overrides or {}

        chunks = []
        timeline = []
        cursor_s = 0.0

        for idx, seg_path in enumerate(segment_paths):
            # Ensure standardized 44.1kHz mono PCM before reading
            tmp_wav = output_path.parent / f"_norm_seg_{idx}.wav"
            subprocess.run([
                "ffmpeg", "-y", "-i", str(seg_path),
                "-ar", str(sample_rate), "-ac", "1", "-c:a", "pcm_s16le",
                str(tmp_wav),
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            with wave.open(str(tmp_wav), "rb") as wf:
                sr = wf.getframerate()
                raw = wf.readframes(wf.getnframes())
                samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            tmp_wav.unlink(missing_ok=True)

            # Smooth cosine/linear edge fades to prevent clicks
            fi_len = int(sr * (fade_in_ms / 1000.0))
            fo_len = int(sr * (fade_out_ms / 1000.0))
            if len(samples) > fi_len + fo_len:
                if fi_len > 0:
                    samples[:fi_len] *= np.linspace(0.0, 1.0, fi_len, dtype=np.float32)
                if fo_len > 0:
                    samples[-fo_len:] *= np.linspace(1.0, 0.0, fo_len, dtype=np.float32)

            dur_s = len(samples) / sr
            timeline.append({
                "index": idx,
                "source": str(seg_path),
                "start_s": round(cursor_s, 3),
                "end_s": round(cursor_s + dur_s, 3),
                "duration_s": round(dur_s, 3),
            })
            chunks.append(samples)
            cursor_s += dur_s

            if idx < len(segment_paths) - 1:
                pause_s = float(pause_overrides.get(idx, default_pause_s))
                if pause_s > 0:
                    p_len = int(sr * pause_s)
                    # Subtle -80dB room dither avoids abrupt digital-zero gating
                    dither = np.random.normal(0.0, 0.0001, p_len).astype(np.float32)
                    chunks.append(dither)
                    cursor_s += pause_s

        combined = np.concatenate(chunks)
        int16_data = (np.clip(combined, -1.0, 1.0) * 32767.0).astype(np.int16)

        with wave.open(str(output_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(int16_data.tobytes())

        return output_path, timeline


class SpeechGenerator:
    """
    ElevenLabs TTS wrapper preserving the cloned voice and verified settings.
    Never makes network requests unless explicitly called.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        voice_id: str = DEFAULT_VOICE_ID,
        model_id: str = DEFAULT_MODEL_ID,
        voice_settings: Optional[VoiceSettings] = None,
    ):
        self.api_key = api_key or os.environ.get("ELEVENLABS_API_KEY", "")
        self.voice_id = voice_id
        self.model_id = model_id
        self.voice_settings = voice_settings or VoiceSettings()
        self.session = requests.Session()

    def synthesize_paragraphs(
        self,
        sections: List[Dict[str, str]],
        output_dir: Union[str, Path],
        pause_s: float = 0.75,
        pause_overrides: Optional[Dict[int, float]] = None,
        compound_map: Optional[Dict[Tuple[str, str], str]] = None,
        standalone_map: Optional[Dict[str, str]] = None,
        atempo_speed: float = 1.0,
    ) -> Dict:
        """Synthesize paragraphs with previous_text/next_text continuity and merge them."""
        if not self.api_key:
            raise RuntimeError("Missing ELEVENLABS_API_KEY. Set it in environment or pass api_key.")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}/with-timestamps"
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key,
        }

        wav_paths = []
        raw_alignments = []

        for idx, sec in enumerate(sections):
            payload = {
                "text": sec["text"],
                "model_id": self.model_id,
                "voice_settings": self.voice_settings.to_dict(),
            }
            if idx > 0:
                payload["previous_text"] = sections[idx - 1]["text"]
            if idx < len(sections) - 1:
                payload["next_text"] = sections[idx + 1]["text"]

            resp = None
            for _ in range(4):
                resp = self.session.post(url, headers=headers, json=payload, timeout=45)
                if resp.status_code == 200:
                    break
            if resp is None or resp.status_code != 200:
                code = resp.status_code if resp else "N/A"
                raise RuntimeError(f"ElevenLabs API error for {sec.get('id', idx)}: HTTP {code}")

            data = resp.json()
            mp3_path = output_dir / f"{sec['id']}.mp3"
            wav_path = output_dir / f"{sec['id']}.wav"
            mp3_path.write_bytes(base64.b64decode(data["audio_base64"]))

            subprocess.run([
                "ffmpeg", "-y", "-i", str(mp3_path),
                "-ar", str(DEFAULT_SAMPLE_RATE), "-ac", "1",
                str(wav_path),
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            wav_paths.append(wav_path)
            raw_alignments.append((sec["id"], data.get("alignment", {})))

        merged_wav = output_dir / "combined_raw.wav"
        _, timeline = AudioSegmenter.merge_segments(
            wav_paths, merged_wav, default_pause_s=pause_s, pause_overrides=pause_overrides
        )

        # Build word timeline aligned to merged segments & scale if post-synthesis atempo is used
        words = self._extract_words(raw_alignments, timeline, compound_map, standalone_map)
        words = scale_timestamps(words, atempo_speed)
        words_json = output_dir / "words.json"
        words_json.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")

        sections_info = [
            {
                "id": sections[i]["id"],
                "start": timeline[i]["start_s"],
                "end": timeline[i]["end_s"],
                "duration": timeline[i]["duration_s"],
            }
            for i in range(len(sections))
        ]
        sections_info = scale_timestamps(sections_info, atempo_speed)
        sections_json = output_dir / "sections.json"
        sections_json.write_text(json.dumps(sections_info, ensure_ascii=False, indent=2), encoding="utf-8")

        return {
            "merged_wav": merged_wav,
            "words_json": words_json,
            "sections_json": sections_json,
            "timeline": timeline,
        }

    @staticmethod
    def _extract_words(
        raw_alignments: List[Tuple[str, Dict]],
        timeline: List[Dict],
        compound_map: Optional[Dict[Tuple[str, str], str]] = None,
        standalone_map: Optional[Dict[str, str]] = None,
    ) -> List[Dict]:
        all_words = []
        for idx, (sec_id, alignment) in enumerate(raw_alignments):
            offset = timeline[idx]["start_s"]
            chars = alignment.get("characters", [])
            starts = alignment.get("character_start_times_seconds", [])
            ends = alignment.get("character_end_times_seconds", [])
            curr, w_st, w_en = [], None, None

            for c_i, ch in enumerate(chars):
                if ch.strip() == "":
                    if curr:
                        w_text = "".join(curr).strip("،.؟!-—…\n ")
                        if w_text:
                            all_words.append({
                                "word": w_text,
                                "start": round(offset + w_st, 3),
                                "end": round(offset + w_en, 3),
                                "section": sec_id,
                            })
                        curr, w_st, w_en = [], None, None
                else:
                    if w_st is None:
                        w_st = starts[c_i]
                    w_en = ends[c_i]
                    curr.append(ch)
            if curr:
                w_text = "".join(curr).strip("،.؟!-—…\n ")
                if w_text:
                    all_words.append({
                        "word": w_text,
                        "start": round(offset + w_st, 3),
                        "end": round(offset + w_en, 3),
                        "section": sec_id,
                    })

        compound_map = compound_map or {}
        standalone_map = standalone_map or {}

        merged = []
        i = 0
        while i < len(all_words):
            w = dict(all_words[i])
            if i + 1 < len(all_words):
                pair = (w["word"], all_words[i + 1]["word"])
                if pair in compound_map:
                    merged.append({
                        "word": compound_map[pair],
                        "start": w["start"],
                        "end": all_words[i + 1]["end"],
                        "section": w["section"],
                    })
                    i += 2
                    continue
            if w["word"] in standalone_map:
                w["word"] = standalone_map[w["word"]]
            merged.append(w)
            i += 1
        return merged


class SpeechProcessor:
    """Applies speed, noise reduction, EQ, compression, and -14 LUFS loudness normalization."""

    @staticmethod
    def process(
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        config: Optional[ProcessingConfig] = None,
        sample_rate: int = DEFAULT_SAMPLE_RATE,
    ) -> Path:
        cfg = config or ProcessingConfig()
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        chain = []
        tempo = _build_atempo_chain(cfg.speed)
        if tempo:
            chain.append(tempo)

        if cfg.enable_noise_reduction:
            chain.append(f"afftdn=nr={cfg.noise_reduction_db}:nf={cfg.noise_floor_db}:tn=1")

        if cfg.highpass_hz > 0:
            chain.append(f"highpass=f={cfg.highpass_hz}")

        chain.append(f"equalizer=f={cfg.warmth_freq_hz}:t=q:w=1.2:g={cfg.warmth_gain_db}")
        chain.append(f"equalizer=f={cfg.clarity_freq_hz}:t=q:w=1.5:g={cfg.clarity_gain_db}")

        if cfg.enable_compression:
            chain.append(
                "compand=attacks=0.03:decays=0.3:"
                "points=-80/-80|-40/-32|-20/-16|-10/-9|0/-6:gain=2"
            )

        chain.append(f"loudnorm=I={cfg.target_lufs}:LRA={cfg.lra}:TP={cfg.true_peak_db}")

        cmd = [
            "ffmpeg", "-y",
            "-i", str(input_path),
            "-af", ",".join(chain),
            "-ar", str(sample_rate), "-ac", "1", "-c:a", "pcm_s16le",
            str(output_path),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return output_path


class AudioMixer:
    """
    Multitrack mixer supporting:
    - Main voice track
    - Background music track with automatic sidechain ducking
    - Up to 8 SFX tracks with independent volumes, delays, and fades
    - Master fade-in / fade-out and -14 LUFS true-peak-protected final mix
    """

    MAX_SFX_TRACKS = 8

    @classmethod
    def mix(
        cls,
        voice_path: Union[str, Path],
        output_path: Union[str, Path],
        bgm_path: Optional[Union[str, Path]] = None,
        sfx_cues: Optional[List[SFXCue]] = None,
        voice_volume: float = 1.0,
        bgm_volume: float = 0.08,
        enable_ducking: bool = True,
        ducking_threshold: float = 0.02,
        ducking_ratio: float = 6.0,
        master_fade_in_s: float = 0.0,
        master_fade_out_s: float = 0.4,
        normalize_final: bool = True,
        target_lufs: float = -14.0,
        true_peak_db: float = -1.5,
        sample_rate: int = DEFAULT_SAMPLE_RATE,
    ) -> Path:
        sfx_cues = sfx_cues or []
        if len(sfx_cues) > cls.MAX_SFX_TRACKS:
            raise ValueError(f"Maximum {cls.MAX_SFX_TRACKS} SFX tracks supported, got {len(sfx_cues)}.")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        voice_dur = probe_duration(voice_path)

        inputs = ["-i", str(voice_path)]
        filter_parts = []
        mix_labels = []

        # Voice track: split if ducking BGM is enabled
        if bgm_path and enable_ducking:
            filter_parts.append(f"[0:a]volume={voice_volume},asplit=2[v_main][v_sc];")
            mix_labels.append("[v_main]")
        else:
            filter_parts.append(f"[0:a]volume={voice_volume}[v_main];")
            mix_labels.append("[v_main]")

        next_idx = 1

        # Background music track
        if bgm_path:
            inputs.extend(["-i", str(bgm_path)])
            bgm_idx = next_idx
            next_idx += 1
            if enable_ducking:
                filter_parts.append(
                    f"[{bgm_idx}:a]volume={bgm_volume},aloop=loop=-1:size=2e+09,"
                    f"atrim=0:{voice_dur:.3f},asetpts=PTS-STARTPTS[bgm_raw];"
                    f"[bgm_raw][v_sc]sidechaincompress=threshold={ducking_threshold}:"
                    f"ratio={ducking_ratio}:attack=40:release=350[bgm_ducked];"
                )
                mix_labels.append("[bgm_ducked]")
            else:
                filter_parts.append(
                    f"[{bgm_idx}:a]volume={bgm_volume},aloop=loop=-1:size=2e+09,"
                    f"atrim=0:{voice_dur:.3f},asetpts=PTS-STARTPTS[bgm_loop];"
                )
                mix_labels.append("[bgm_loop]")

        # Up to 8 SFX tracks
        for s_i, cue in enumerate(sfx_cues):
            inputs.extend(["-i", str(cue.path)])
            in_idx = next_idx
            next_idx += 1
            sfx_dur = probe_duration(cue.path)
            s_chain = [f"volume={cue.volume}"]
            if cue.fade_in_ms > 0:
                s_chain.append(f"afade=t=in:st=0:d={cue.fade_in_ms / 1000.0:.3f}")
            if cue.fade_out_ms > 0 and sfx_dur > (cue.fade_out_ms / 1000.0):
                fo_st = max(0.0, sfx_dur - cue.fade_out_ms / 1000.0)
                s_chain.append(f"afade=t=out:st={fo_st:.3f}:d={cue.fade_out_ms / 1000.0:.3f}")
            if cue.delay_ms > 0:
                s_chain.append(f"adelay={cue.delay_ms}|{cue.delay_ms}")

            lbl = f"sfx_{s_i}"
            filter_parts.append(f"[{in_idx}:a]{','.join(s_chain)}[{lbl}];")
            mix_labels.append(f"[{lbl}]")

        # Mix all tracks
        n_inputs = len(mix_labels)
        post_chain = []
        if master_fade_in_s > 0:
            post_chain.append(f"afade=t=in:st=0:d={master_fade_in_s:.3f}")
        if master_fade_out_s > 0 and voice_dur > master_fade_out_s:
            fo_start = max(0.0, voice_dur - master_fade_out_s)
            post_chain.append(f"afade=t=out:st={fo_start:.3f}:d={master_fade_out_s:.3f}")
        if normalize_final:
            post_chain.append(f"loudnorm=I={target_lufs}:LRA=7:TP={true_peak_db}")

        if post_chain:
            filter_parts.append(
                f"{''.join(mix_labels)}amix=inputs={n_inputs}:duration=first:"
                f"dropout_transition=2,normalize=0[pre_out];"
                f"[pre_out]{','.join(post_chain)}[a_out]"
            )
            # Wait: amix doesn't take normalize=0 inside dropout_transition; use amix=inputs=...:normalize=0
        else:
            filter_parts.append(
                f"{''.join(mix_labels)}amix=inputs={n_inputs}:duration=first:"
                f"dropout_transition=2:normalize=0[a_out]"
            )

        # Fix amix syntax cleanly
        filter_str = "".join(filter_parts).replace(",normalize=0", ":normalize=0")

        cmd = [
            "ffmpeg", "-y",
            *inputs,
            "-filter_complex", filter_str,
            "-map", "[a_out]",
            "-c:a", "pcm_s16le",
            "-ar", str(sample_rate),
            "-ac", "1",
            str(output_path),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return output_path


class AudioExporter:
    """Exports mastered audio to WAV and MP3 with consistent quality."""

    @staticmethod
    def export_wav(
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        sample_rate: int = 44100,
    ) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(input_path),
            "-c:a", "pcm_s16le", "-ar", str(sample_rate),
            str(output_path),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return output_path

    @staticmethod
    def export_mp3(
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        bitrate: str = "320k",
        sample_rate: int = 44100,
    ) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(input_path),
            "-c:a", "libmp3lame", "-b:a", bitrate, "-ar", str(sample_rate),
            str(output_path),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return output_path


class AudioProductionEngine:
    """High-level facade combining generation, segmentation, processing, mixing, and export."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        voice_id: str = DEFAULT_VOICE_ID,
        voice_settings: Optional[VoiceSettings] = None,
        processing_config: Optional[ProcessingConfig] = None,
    ):
        self.generator = SpeechGenerator(
            api_key=api_key, voice_id=voice_id, voice_settings=voice_settings
        )
        self.processor = SpeechProcessor()
        self.mixer = AudioMixer()
        self.exporter = AudioExporter()
        self.processing_config = processing_config or ProcessingConfig()

    def process_and_mix(
        self,
        voice_segments: List[Union[str, Path]],
        output_dir: Union[str, Path],
        output_name: str = "master_audio",
        pause_s: float = 0.75,
        pause_overrides: Optional[Dict[int, float]] = None,
        bgm_path: Optional[Union[str, Path]] = None,
        sfx_cues: Optional[List[SFXCue]] = None,
        voice_volume: float = 1.0,
        bgm_volume: float = 0.08,
        enable_ducking: bool = True,
        export_mp3: bool = True,
    ) -> Dict[str, Union[Path, Dict, List]]:
        """End-to-end local audio processing, mixing, and export without calling paid APIs."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        merged_wav = output_dir / f"{output_name}_merged.wav"
        _, timeline = AudioSegmenter.merge_segments(
            voice_segments, merged_wav, default_pause_s=pause_s, pause_overrides=pause_overrides
        )

        processed_voice = output_dir / f"{output_name}_voice_processed.wav"
        self.processor.process(merged_wav, processed_voice, self.processing_config)

        mixed_wav = output_dir / f"{output_name}.wav"
        self.mixer.mix(
            voice_path=processed_voice,
            output_path=mixed_wav,
            bgm_path=bgm_path,
            sfx_cues=sfx_cues,
            voice_volume=voice_volume,
            bgm_volume=bgm_volume,
            enable_ducking=enable_ducking,
            target_lufs=self.processing_config.target_lufs,
            true_peak_db=self.processing_config.true_peak_db,
        )

        result = {
            "merged_wav": merged_wav,
            "processed_voice_wav": processed_voice,
            "master_wav": mixed_wav,
            "timeline": timeline,
            "metrics_original": analyze_audio(merged_wav),
            "metrics_processed_voice": analyze_audio(processed_voice),
            "metrics_master": analyze_audio(mixed_wav),
        }

        if export_mp3:
            master_mp3 = output_dir / f"{output_name}.mp3"
            self.exporter.export_mp3(mixed_wav, master_mp3)
            result["master_mp3"] = master_mp3

        return result

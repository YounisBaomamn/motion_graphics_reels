import os
import sys
from pathlib import Path

SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from audio_engine import (
    DEFAULT_VOICE_ID,
    ProcessingConfig,
    SpeechGenerator,
    SpeechProcessor,
    VoiceSettings,
)

PROJECT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")
OUTPUT_VOICE_DIR = PROJECT_DIR / "voice_coherent"
OUTPUT_VOICE_DIR.mkdir(parents=True, exist_ok=True)

API_KEY = os.environ.get("ELEVENLABS_API_KEY", "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc")
VOICE_ID = DEFAULT_VOICE_ID  # o2VTdHgIhw3GJ3Kn3rKY

SECTIONS = [
    {
        "id": "s1_hook",
        "text": "في أودو عشرين، وإطار OWL 3... حَذَفَت أودو رَسميّاً أهم ميزة كان يَعتَمِد عليها المُطوِّرون... وهي this.env!"
    },
    {
        "id": "s2_problem",
        "text": "سابِقاً... كُنا نُشارِك البيانات عبر useSubEnv ونَقرأها من this.env... وهذا كان يُسبِّب فَوضى وتَداخُل في الـ State العامّة."
    },
    {
        "id": "s3_plugins",
        "text": "الآن... التَّحوُّل صار كامِل إلى نظام الـ Plugins الصَّريح والمَحكوم."
    },
    {
        "id": "s4_action",
        "text": "بِضَغطة واحدة، تَستَدعي usePlugin... ويصير كودَك مُنظَّم، Type-Safe، ومَحمي تماماً!"
    },
    {
        "id": "s5_cta",
        "text": "احفَظ هذا المَرجِع لِتطوير موديولاتك القادِمة... وتابِع الحساب لِلمزيد من شُروحات أودو!"
    }
]

COMPOUND_MAP = {
    ("أودو", "عشرين"): "Odoo 20",
    ("Odoo", "20"): "Odoo 20",
    ("OWL", "3"): "OWL 3",
    ("this", "env"): "this.env",
    ("Type", "Safe"): "Type-Safe",
}
STANDALONE_MAP = {"أودو": "Odoo"}


def main():
    # Locked Variant 1 expressive settings (speed=1.00 preserves native word alignment)
    voice_settings = VoiceSettings(
        stability=0.40,
        similarity_boost=0.72,
        style=0.15,
        speed=1.00,
        use_speaker_boost=True,
    )
    generator = SpeechGenerator(
        api_key=API_KEY,
        voice_id=VOICE_ID,
        voice_settings=voice_settings,
    )

    synth_result = generator.synthesize_paragraphs(
        sections=SECTIONS,
        output_dir=OUTPUT_VOICE_DIR,
        pause_s=0.75,
        compound_map=COMPOUND_MAP,
        standalone_map=STANDALONE_MAP,
        atempo_speed=1.0,
    )

    mastered_wav = OUTPUT_VOICE_DIR / "younis_coherent_mastered.wav"
    proc_cfg = ProcessingConfig(
        speed=1.0,
        highpass_hz=80,
        warmth_freq_hz=220,
        warmth_gain_db=2.2,
        clarity_freq_hz=4500,
        clarity_gain_db=2.8,
        enable_compression=True,
        enable_noise_reduction=False,
        target_lufs=-14.0,
        true_peak_db=-1.5,
    )
    SpeechProcessor.process(synth_result["merged_wav"], mastered_wav, proc_cfg)
    print(f"Studio Mastered Vocal saved to: {mastered_wav}")
    print(f"Words alignment saved to: {synth_result['words_json']}")
    print(f"Sections timeline saved to: {synth_result['sections_json']}")


if __name__ == "__main__":
    main()

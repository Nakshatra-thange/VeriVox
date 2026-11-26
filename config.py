from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
SENTENCES_PATH = DATA_DIR / "sentences.jsonl"
AUDIO_DIR = DATA_DIR / "audio"
CLIPS_PATH = DATA_DIR / "clips.jsonl"
ERRORS_PATH = DATA_DIR / "generation_errors.jsonl"
VOICES_DIR = ROOT / "voices"

SEED = 1337

CATEGORY_TARGETS = {
    "digits": 80,
    "amounts_dates": 70,
    "names_places": 80,
    "repetition": 40,
    "long_form": 50,
    "hinglish": 100,
}

SPLIT_RATIOS = {"val": 0.2, "test": 0.2}

KOKORO_REPO = "hexgrad/Kokoro-82M"
KOKORO_LANG_CODES = {"en": "a", "hinglish": "h"}

VOICES = {
    "kokoro": {
        "en": ["af_heart", "am_michael"],
        "hinglish": ["hf_alpha", "hm_omega"],
    },
    "piper": {
        "en": ["en_US-lessac-medium", "en_US-ryan-medium"],
        "hinglish": ["hi_IN-pratham-medium", "hi_IN-rohan-medium"],
    },
}
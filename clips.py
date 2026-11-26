import json
from datetime import datetime, timezone

import soundfile as sf

from config import AUDIO_DIR, CLIPS_PATH


def read_jsonl(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def append_jsonl(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def finished_clip_ids():
    return {row["clip_id"] for row in read_jsonl(CLIPS_PATH)}


def make_clip_id(system, voice, sentence_id, set_name="A"):
    return f"{set_name}__{system}__{voice}__{sentence_id}"


def wav_path_for(system, voice, clip_id):
    return AUDIO_DIR / system / voice / f"{clip_id}.wav"


def save_wav(audio, sample_rate, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), audio, sample_rate, subtype="PCM_16")
    peak = float(abs(audio).max()) if len(audio) else 0.0
    return len(audio) / sample_rate, peak


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
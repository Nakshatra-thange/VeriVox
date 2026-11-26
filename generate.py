import argparse
import random
import time

from adapters import ADAPTERS
from clips import (
    append_jsonl,
    finished_clip_ids,
    make_clip_id,
    now_iso,
    read_jsonl,
    save_wav,
    wav_path_for,
)
from config import CATEGORY_TARGETS, CLIPS_PATH, ERRORS_PATH, ROOT, SEED, SENTENCES_PATH, VOICES


def select_sentences(per_category, language):
    sentences = read_jsonl(SENTENCES_PATH)
    if language != "all":
        sentences = [s for s in sentences if s["language"] == language]
    if not per_category:
        return sentences
    rng = random.Random(SEED)
    chosen = []
    for category in CATEGORY_TARGETS:
        pool = [s for s in sentences if s["category"] == category]
        chosen += rng.sample(pool, min(per_category, len(pool)))
    return chosen


def run(adapter, sentences):
    done = finished_clip_ids()
    completed = 0
    skipped = 0
    failed = 0
    started = time.time()
    for sentence in sentences:
        for voice in VOICES[adapter.name][sentence["language"]]:
            clip_id = make_clip_id(adapter.name, voice, sentence["id"])
            if clip_id in done:
                skipped += 1
                continue
            begin = time.time()
            try:
                audio, sample_rate = adapter.synthesize(sentence["text"], sentence["language"], voice)
                path = wav_path_for(adapter.name, voice, clip_id)
                duration, peak = save_wav(audio, sample_rate, path)
            except Exception as error:
                failed += 1
                append_jsonl(ERRORS_PATH, {
                    "clip_id": clip_id,
                    "system": adapter.name,
                    "voice": voice,
                    "sentence_id": sentence["id"],
                    "error": f"{type(error).__name__}: {error}",
                    "created": now_iso(),
                })
                print(f"FAILED {clip_id}: {type(error).__name__}: {error}")
                continue
            append_jsonl(CLIPS_PATH, {
                "clip_id": clip_id,
                "set": "A",
                "sentence_id": sentence["id"],
                "system": adapter.name,
                "voice": voice,
                "language": sentence["language"],
                "category": sentence["category"],
                "text_sent": sentence["text"],
                "n_words": sentence["n_words"],
                "wav": str(path.relative_to(ROOT)),
                "sample_rate": sample_rate,
                "duration_s": round(duration, 3),
                "peak": round(peak, 4),
                "gen_seconds": round(time.time() - begin, 2),
                "created": now_iso(),
            })
            completed += 1
            if completed % 10 == 0:
                print(f"{completed} clips done, {failed} failed, {time.time() - started:.0f}s elapsed")
    print(f"finished: {completed} new, {skipped} skipped, {failed} failed, {time.time() - started:.0f}s total")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--system", required=True, choices=sorted(ADAPTERS))
    parser.add_argument("--language", default="all", choices=["all", "en", "hinglish"])
    parser.add_argument("--per-category", type=int, default=0)
    args = parser.parse_args()
    sentences = select_sentences(args.per_category, args.language)
    print(f"system={args.system} sentences={len(sentences)} manifest={CLIPS_PATH}")
    run(ADAPTERS[args.system](), sentences)


if __name__ == "__main__":
    main()
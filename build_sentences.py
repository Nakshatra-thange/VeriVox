import json
import random
import re

from config import CATEGORY_TARGETS, DATA_DIR, SEED, SENTENCES_PATH, SPLIT_RATIOS
from entities import make_entity
from templates import TEMPLATES

SLOT_PATTERN = re.compile(r"\{(\w+)\}")


def render(template, rng):
    text_parts = []
    spoken_parts = []
    entities = []
    cursor = 0
    position = 0
    for match in SLOT_PATTERN.finditer(template):
        literal = template[position:match.start()]
        text_parts.append(literal)
        spoken_parts.append(literal)
        cursor += len(literal)
        entity = make_entity(match.group(1), rng)
        start = cursor
        cursor += len(entity["text"])
        text_parts.append(entity["text"])
        spoken_parts.append(entity["spoken"][0])
        entities.append({
            "kind": entity["kind"],
            "text": entity["text"],
            "start": start,
            "end": cursor,
            "spoken": entity["spoken"],
        })
        position = match.end()
    tail = template[position:]
    text_parts.append(tail)
    spoken_parts.append(tail)
    return "".join(text_parts), "".join(spoken_parts), entities


def assign_splits(template_ids, category):
    groups = {}
    for template_id in sorted(template_ids):
        groups.setdefault(template_id.split("_")[0], []).append(template_id)
    mapping = {}
    for key in sorted(groups):
        rng = random.Random(f"{SEED}-split-{category}-{key}")
        ordered = list(groups[key])
        rng.shuffle(ordered)
        total = len(ordered)
        n_val = max(1, round(total * SPLIT_RATIOS["val"]))
        n_test = max(1, round(total * SPLIT_RATIOS["test"]))
        for index, template_id in enumerate(ordered):
            if index < n_val:
                mapping[template_id] = "val"
            elif index < n_val + n_test:
                mapping[template_id] = "test"
            else:
                mapping[template_id] = "train"
    return mapping


def build():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    records = []
    seen_texts = set()
    for category, specs in TEMPLATES.items():
        splits = assign_splits([spec[0] for spec in specs], category)
        for template_id, language, template, count in specs:
            rng = random.Random(f"{SEED}-{template_id}")
            produced = 0
            attempts = 0
            while produced < count:
                attempts += 1
                if attempts > count * 200:
                    raise RuntimeError(f"cannot make {count} unique sentences for {template_id}")
                text, spoken, entities = render(template, rng)
                if text in seen_texts:
                    continue
                seen_texts.add(text)
                records.append({
                    "template_id": template_id,
                    "category": category,
                    "language": language,
                    "script": "latin",
                    "text": text,
                    "spoken": spoken,
                    "entities": entities,
                    "n_words": len(text.split()),
                    "split": splits[template_id],
                })
                produced += 1
    final = []
    for index, record in enumerate(records, start=1):
        final.append({"id": f"VV{index:04d}", **record})
    counts = {}
    for record in final:
        counts[record["category"]] = counts.get(record["category"], 0) + 1
    for category, target in CATEGORY_TARGETS.items():
        if counts.get(category, 0) != target:
            raise RuntimeError(f"{category}: expected {target}, got {counts.get(category, 0)}")
    with SENTENCES_PATH.open("w", encoding="utf-8") as handle:
        for record in final:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return final


def preview(records):
    rng = random.Random(SEED)
    for category in CATEGORY_TARGETS:
        pool = [r for r in records if r["category"] == category]
        for record in rng.sample(pool, 2):
            print(f"[{record['id']}] {record['category']} / {record['split']}")
            print(f"  text   : {record['text']}")
            print(f"  spoken : {record['spoken']}")


if __name__ == "__main__":
    built = build()
    print(f"wrote {len(built)} sentences to {SENTENCES_PATH}")
    preview(built)
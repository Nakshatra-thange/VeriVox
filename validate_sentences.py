import json
import re
import sys
from collections import Counter, defaultdict
from statistics import mean

from config import CATEGORY_TARGETS, SENTENCES_PATH

FORBIDDEN_IN_SPOKEN = re.compile(r"[\d₹$%/@#&{}]")


def load():
    with SENTENCES_PATH.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def find_problems(records):
    problems = []
    id_counts = Counter(r["id"] for r in records)
    text_counts = Counter(r["text"] for r in records)
    problems += [f"duplicate id {k}" for k, v in id_counts.items() if v > 1]
    problems += [f"duplicate text {k!r}" for k, v in text_counts.items() if v > 1]
    category_counts = Counter(r["category"] for r in records)
    for category, target in CATEGORY_TARGETS.items():
        if category_counts.get(category, 0) != target:
            problems.append(f"{category}: expected {target}, got {category_counts.get(category, 0)}")
    template_splits = defaultdict(set)
    for record in records:
        template_splits[record["template_id"]].add(record["split"])
        if not record["spoken"].strip():
            problems.append(f"{record['id']}: empty spoken form")
        if FORBIDDEN_IN_SPOKEN.search(record["spoken"]):
            problems.append(f"{record['id']}: unnormalised characters in spoken form: {record['spoken']!r}")
        for entity in record["entities"]:
            if record["text"][entity["start"]:entity["end"]] != entity["text"]:
                problems.append(f"{record['id']}: entity span mismatch for {entity['text']!r}")
            if not entity["spoken"]:
                problems.append(f"{record['id']}: entity without spoken variants")
    for template_id, splits in template_splits.items():
        if len(splits) > 1:
            problems.append(f"template {template_id} leaks across splits {sorted(splits)}")
    for category in CATEGORY_TARGETS:
        present = {r["split"] for r in records if r["category"] == category}
        for split in ("train", "val", "test"):
            if split not in present:
                problems.append(f"{category}: no sentences in split {split}")
    return problems


def report(records):
    print("\nsentences per category and split")
    print(f"{'category':<15}{'train':>7}{'val':>7}{'test':>7}{'total':>8}")
    for category in CATEGORY_TARGETS:
        rows = [r for r in records if r["category"] == category]
        split_counts = Counter(r["split"] for r in rows)
        print(f"{category:<15}{split_counts['train']:>7}{split_counts['val']:>7}{split_counts['test']:>7}{len(rows):>8}")
    print("\nwords per sentence")
    print(f"{'category':<15}{'min':>6}{'mean':>8}{'max':>6}")
    for category in CATEGORY_TARGETS:
        lengths = [r["n_words"] for r in records if r["category"] == category]
        print(f"{category:<15}{min(lengths):>6}{mean(lengths):>8.1f}{max(lengths):>6}")
    kinds = Counter(e["kind"] for r in records for e in r["entities"])
    print("\nentities by kind")
    for kind, count in kinds.most_common():
        print(f"  {kind:<10}{count:>5}")
    languages = Counter(r["language"] for r in records)
    print("\nlanguages:", dict(languages))


if __name__ == "__main__":
    loaded = load()
    issues = find_problems(loaded)
    report(loaded)
    if issues:
        print(f"\n{len(issues)} problems found")
        for issue in issues[:30]:
            print(" -", issue)
        sys.exit(1)
    print("\nall checks passed")
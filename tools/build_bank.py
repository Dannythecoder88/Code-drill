#!/usr/bin/env python3
"""Build data/problems.json from the generator families.

Run:  python3 tools/build_bank.py
"""

import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gen_core
import gen_java
import gen_python
import gen_arrays
import gen_loops
import gen_cs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "problems.json")

MODULES = [gen_java, gen_python, gen_arrays, gen_loops, gen_cs]
TARGET = 1000


def validate(problems):
    errors = []
    for p in problems:
        pid = p["id"]
        if p["difficulty"] not in ("easy", "medium", "hard"):
            errors.append(f"{pid}: bad difficulty {p['difficulty']}")
        if not p.get("prompt"):
            errors.append(f"{pid}: empty prompt")
        if not p.get("explanation"):
            errors.append(f"{pid}: empty explanation")
        if p["type"] == "mcq":
            ch = p.get("choices") or []
            if len(ch) != 4:
                errors.append(f"{pid}: has {len(ch)} choices, expected 4")
            if len(set(ch)) != len(ch):
                errors.append(f"{pid}: duplicate choices")
            if not isinstance(p.get("answer"), int) or not 0 <= p["answer"] < len(ch):
                errors.append(f"{pid}: answer index out of range")
            if any(c is None or c == "" for c in ch):
                errors.append(f"{pid}: empty choice text")
        else:
            if not p.get("solution"):
                errors.append(f"{pid}: FRQ without a solution")
    return errors


def main():
    rng = random.Random(20260919)
    gen_core.reset_seen()

    problems = []
    for mod in MODULES:
        got = mod.generate(rng)
        problems.extend(got)
        print(f"  {mod.__name__:<12} {len(got):>5} problems")

    # Stable ids, grouped by topic + difficulty.
    counters = {}
    slug = {"Java": "java", "Python": "py", "Arrays": "arr", "Loops": "loop",
            "CS Concepts": "cs"}
    for p in problems:
        key = (p["topic"], p["difficulty"])
        counters[key] = counters.get(key, 0) + 1
        p["id"] = f"{slug[p['topic']]}-{p['difficulty'][0]}-{counters[key]:04d}"

    # Interleave families so Browse shows variety instead of 40 consecutive
    # clones of the same template. Deterministic: ids are already assigned.
    rng.shuffle(problems)

    errors = validate(problems)
    if errors:
        print("\nVALIDATION FAILED:")
        for e in errors[:40]:
            print("  " + e)
        print(f"  ({len(errors)} total)")
        return 1

    by_topic = {}
    by_diff = {}
    by_type = {}
    for p in problems:
        by_topic[p["topic"]] = by_topic.get(p["topic"], 0) + 1
        by_diff[p["difficulty"]] = by_diff.get(p["difficulty"], 0) + 1
        by_type[p["type"]] = by_type.get(p["type"], 0) + 1

    bank = {
        "version": 1,
        "count": len(problems),
        "topics": sorted(by_topic),
        "difficulties": ["easy", "medium", "hard"],
        "stats": {"byTopic": by_topic, "byDifficulty": by_diff, "byType": by_type},
        "problems": problems,
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(bank, fh, separators=(",", ":"))

    size = os.path.getsize(OUT) / 1024
    print(f"\n  total        {len(problems):>5} problems  ({size:.0f} KB)")
    print(f"  by topic     {by_topic}")
    print(f"  by difficulty{by_diff}")
    print(f"  by type      {by_type}")
    print(f"\n  wrote {OUT}")

    if len(problems) < TARGET:
        print(f"\n  WARNING: below target of {TARGET}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Execute every runnable Python problem and compare real interpreter output
to the answer stored in the bank.

Run:  python3 tools/verify_python.py
"""

import io
import json
import os
import re
import sys
import contextlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, "data", "problems.json")

ERROR_RE = re.compile(r"^[A-Z]\w*(?:Error|Exception)$")


def norm(s):
    return re.sub(r"[ \t]+", " ", s.strip())


def main():
    bank = json.load(open(BANK))
    cands = [p for p in bank["problems"]
             if p["type"] == "mcq" and p.get("lang") == "python" and p.get("code")
             and "print" in p["code"] and "print" in p["prompt"].lower()]

    mismatches, checked, skipped = [], 0, 0
    for p in cands:
        expected = p["choices"][p["answer"]]
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(p["code"], p["id"], "exec"), {"__name__": "__main__"})
        except Exception as exc:
            if ERROR_RE.match(expected) and type(exc).__name__ == expected:
                checked += 1
                continue
            mismatches.append((p, expected, f"<raised {type(exc).__name__}: {exc}>"))
            continue
        checked += 1
        if norm(buf.getvalue()) != norm(expected):
            mismatches.append((p, expected, buf.getvalue()))

    print(f"verified {checked} Python snippets against the interpreter")
    if skipped:
        print(f"skipped: {skipped}")
    if mismatches:
        print(f"\n{len(mismatches)} MISMATCHES:\n")
        for p, exp, got in mismatches[:25]:
            print(f"  {p['id']} [{p['title']}]")
            print(f"    expected: {exp!r}")
            print(f"    actual:   {got!r}")
            print("    " + p["code"].replace("\n", "\n    "))
            print()
        return 1
    print("all outputs match the stored answers")
    return 0


if __name__ == "__main__":
    sys.exit(main())

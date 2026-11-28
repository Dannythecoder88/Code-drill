#!/usr/bin/env python3
"""Compile and run every executable Java problem, comparing real JVM output
to the answer stored in the bank.

This is the ground truth for the Java-topic questions: the generators compute
expected values by simulating Java semantics in Python, and this script checks
that simulation against an actual JVM.

Run:  python3 tools/verify_java.py [--limit N]
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, "data", "problems.json")

CLASS_RE = re.compile(r"^\s*(?:abstract\s+)?(?:class|interface)\s+\w+")
METHOD_RE = re.compile(r"^\s*(?:public|private|protected)?\s*static\s+[\w\[\]<>]+\s+\w+\s*\(")
EXCEPTION_RE = re.compile(r"^[A-Z]\w*(?:Exception|Error)$")


def split_chunks(code):
    """Split a snippet into top-level chunks, tracking brace depth."""
    chunks, cur, depth = [], [], 0
    for line in code.split("\n"):
        cur.append(line)
        depth += line.count("{") - line.count("}")
        if depth == 0 and line.strip():
            chunks.append("\n".join(cur))
            cur = []
    if cur and "\n".join(cur).strip():
        chunks.append("\n".join(cur))
    return chunks


def wrap(code, cls):
    """Wrap a snippet into a compilable class. Returns None if unsupported."""
    decls, stmts = [], []
    for chunk in split_chunks(code):
        head = chunk.lstrip()
        if not head:
            continue
        if CLASS_RE.match(chunk):
            decls.append("    static " + chunk.lstrip())
        elif METHOD_RE.match(chunk):
            decls.append("    " + chunk.lstrip())
        else:
            stmts.append("        " + chunk.replace("\n", "\n        "))
    if not stmts:
        return None
    return (f"import java.util.*;\n\npublic class {cls} {{\n"
            + "\n".join(decls) + "\n"
            + "    public static void main(String[] args) {\n"
            + "\n".join(stmts)
            + "\n    }\n}\n")


def norm(s):
    return re.sub(r"[ \t]+", " ", s.strip()).replace("\r", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    bank = json.load(open(BANK))
    java = [p for p in bank["problems"]
            if p["type"] == "mcq" and p.get("lang") == "java" and p.get("code")]

    cands = []
    for p in java:
        runnable = "System.out" in p["code"] and "print" in p["prompt"].lower()
        throws = EXCEPTION_RE.match(p["choices"][p["answer"]]) and "System.out" in p["code"]
        # "How many times does count++ execute?" — runnable once instrumented.
        counting = "count++" in p["code"] and "count++" in p["prompt"]
        if runnable or throws or counting:
            cands.append((p, counting))
    if args.limit:
        cands = cands[:args.limit]

    work = tempfile.mkdtemp(prefix="codedrilljava")
    written = []
    for i, (p, counting) in enumerate(cands):
        cls = f"P{i:05d}"
        code = p["code"]
        if counting:
            code = "int count = 0;\n" + code + "\nSystem.out.println(count);"
        src = wrap(code, cls)
        if src is None:
            continue
        with open(os.path.join(work, cls + ".java"), "w") as fh:
            fh.write(src)
        written.append((cls, p))

    print(f"compiling {len(written)} programs…")
    skipped_compile = []
    proc = subprocess.run(["javac", "-nowarn", "-d", work] +
                          [os.path.join(work, c + ".java") for c, _ in written],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        bad = set(re.findall(r"(P\d{5})\.java", proc.stderr))
        skipped_compile = [(c, p) for c, p in written if c in bad]
        written = [(c, p) for c, p in written if c not in bad]
        print(f"  {len(bad)} did not compile; recompiling the rest")
        proc = subprocess.run(["javac", "-nowarn", "-d", work] +
                              [os.path.join(work, c + ".java") for c, _ in written],
                              capture_output=True, text=True)
        if proc.returncode != 0:
            print(proc.stderr[:3000])
            return 2

    mismatches, checked = [], 0
    for cls, p in written:
        r = subprocess.run(["java", "-cp", work, cls],
                           capture_output=True, text=True, timeout=20)
        expected = p["choices"][p["answer"]]
        checked += 1
        if EXCEPTION_RE.match(expected):
            if expected not in r.stderr:
                mismatches.append((p, expected, f"<no {expected}; stdout={r.stdout!r}>"))
            continue
        if r.returncode != 0:
            mismatches.append((p, expected, f"<crashed: {r.stderr.strip().splitlines()[0] if r.stderr.strip() else '?'}>"))
            continue
        if norm(r.stdout) != norm(expected):
            mismatches.append((p, expected, r.stdout))

    shutil.rmtree(work, ignore_errors=True)

    print(f"\nverified {checked} Java programs against the JVM")
    print(f"skipped (not compilable as a snippet): {len(skipped_compile)}")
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

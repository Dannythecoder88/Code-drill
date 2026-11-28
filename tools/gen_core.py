"""Shared helpers for the problem-bank generators."""

import hashlib
import random

EASY, MEDIUM, HARD = "easy", "medium", "hard"
TOPICS = ["Java", "Python", "Arrays", "Loops", "CS Concepts"]

_seen = set()


def reset_seen():
    _seen.clear()


def _key(prompt, code):
    return hashlib.sha1((prompt + "\x00" + (code or "")).encode()).hexdigest()


def mcq(topic, difficulty, title, prompt, choices, answer, explanation,
        code=None, lang=None, tags=(), source=None):
    """Build a multiple-choice problem, shuffling choices deterministically.

    `answer` is the *value* of the correct choice, not an index, so callers
    never have to track index bookkeeping through the shuffle.
    """
    choices = [str(c) for c in choices]
    answer = str(answer)
    if answer not in choices:
        raise ValueError(f"answer {answer!r} missing from choices {choices!r}")
    if not answer:
        return None  # an empty correct answer reads as a broken question
    # De-duplicate distractors while keeping the correct answer; drop blanks.
    uniq = []
    for c in choices:
        if c and c not in uniq:
            uniq.append(c)
    if len(uniq) < 4:
        return None
    rng = random.Random(_key(prompt, code))
    if len(uniq) > 4:
        # Callers may pass a generous distractor pool; keep the answer plus a
        # deterministic sample of three others.
        others = [c for c in uniq if c != answer]
        rng.shuffle(others)
        uniq = [answer] + others[:3]
    rng.shuffle(uniq)
    k = _key(prompt, code)
    if k in _seen:
        return None
    _seen.add(k)
    return {
        "type": "mcq",
        "topic": topic,
        "difficulty": difficulty,
        "title": title,
        "prompt": prompt,
        "code": code,
        "lang": lang,
        "choices": uniq,
        "answer": uniq.index(answer),
        "explanation": explanation,
        "tags": list(tags),
        "source": source or "AP-style practice",
    }


def frq(topic, difficulty, title, prompt, solution, lang, explanation,
        code=None, tags=(), source=None, tests=None):
    k = _key(prompt, code)
    if k in _seen:
        return None
    _seen.add(k)
    return {
        "type": "frq",
        "topic": topic,
        "difficulty": difficulty,
        "title": title,
        "prompt": prompt,
        "code": code,
        "lang": lang,
        "solution": solution,
        "explanation": explanation,
        "tags": list(tags),
        "source": source or "AP-style free response",
        "tests": tests or [],
    }


def numeric_distractors(correct, rng, n=3, pool=()):
    """Plausible near-miss integers around `correct`."""
    out = []
    cands = [c for c in pool]
    cands += [correct + 1, correct - 1, correct + 2, correct - 2,
              correct * 2, correct + 10, correct - 10, correct // 2 if correct else 3]
    rng.shuffle(cands)
    for c in cands:
        if c != correct and c not in out and isinstance(c, int):
            out.append(c)
        if len(out) == n:
            break
    i = 3
    while len(out) < n:
        if correct + i not in out and correct + i != correct:
            out.append(correct + i)
        i += 1
    return out


def str_distractors(correct, rng, pool, n=3):
    out = []
    p = [x for x in pool if x != correct]
    rng.shuffle(p)
    for c in p:
        if c not in out:
            out.append(c)
        if len(out) == n:
            break
    return out

"""Human-like typing: ~400 chars/min on average, ~3% of chars mistyped and then corrected.

plan() is pure (no browser) so speed and error rate can be tested; type_human() plays a plan
through a Playwright keyboard.
"""
from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass

TARGET_CPM = 400.0
TYPO_RATE = 0.03          # share of intended chars that get mistyped
BASE_SCALE = 1.0          # calibrated by test_humantype.py so the mean lands on TARGET_CPM

RU_ROWS = ["йцукенгшщзхъ", "фывапролджэ", "ячсмитьбю"]
EN_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]


@dataclass
class Act:
    kind: str          # "type" | "backspace"
    ch: str = ""
    wait_ms: float = 0  # pause BEFORE this action
    hold_ms: float = 0  # key hold time (type only)


def _neighbors(ch: str) -> list[str]:
    low = ch.lower()
    for rows in (RU_ROWS, EN_ROWS):
        for r, row in enumerate(rows):
            i = row.find(low)
            if i < 0:
                continue
            cand = []
            if i > 0: cand.append(row[i - 1])
            if i < len(row) - 1: cand.append(row[i + 1])
            if r > 0:
                up = rows[r - 1]
                cand += [up[j] for j in (i, i + 1) if 0 <= j < len(up)]
            if r < len(rows) - 1:
                dn = rows[r + 1]
                cand += [dn[j] for j in (i - 1, i) if 0 <= j < len(dn)]
            return [c.upper() if ch.isupper() else c for c in cand]
    return []


def _is_letter(ch: str) -> bool:
    return bool(_neighbors(ch))


def _interval(rng: random.Random, speed: float) -> float:
    """Gap between key presses in ms (log-normal: mostly steady, sometimes slow)."""
    return BASE_SCALE * speed * 112.0 * math.exp(rng.gauss(0, 0.35) - 0.35 ** 2 / 2)


def _after(ch: str, nxt: str | None, rng: random.Random) -> float:
    """Extra pause after typing ch, before the next key."""
    extra = 0.0
    if ch == " ":
        extra += max(0.0, rng.gauss(55, 30))
        if rng.random() < 0.05:            # stop to think at a word start
            extra += rng.uniform(350, 1000)
    elif ch in ",.;:!?":
        extra += max(0.0, rng.gauss(200, 90))
    return extra


def plan(text: str, rng: random.Random | None = None) -> list[Act]:
    rng = rng or random.Random()
    speed = math.exp(rng.gauss(0, 0.10))    # this message is a bit faster or slower overall
    acts: list[Act] = []

    def key(ch: str, wait: float | None = None, extra: float = 0.0):
        w = (_interval(rng, speed) if wait is None else wait) + extra
        acts.append(Act("type", ch, w, rng.uniform(45, 105)))

    def back(n: int, first_wait: float):
        for k in range(n):
            acts.append(Act("backspace", "", first_wait if k == 0 else rng.uniform(70, 130)))

    acts.append(Act("pause", "", rng.uniform(500, 1500)))      # hands move to the keyboard
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else None
        prev_extra = _after(text[i - 1], ch, rng) if i > 0 else 0.0
        if rng.random() < TYPO_RATE:
            kind = rng.choices(["sub", "double", "swap"], [70, 15, 15])[0]
            if kind == "swap" and not (nxt and _is_letter(ch) and _is_letter(nxt) and ch != nxt):
                kind = "sub"
            if kind == "sub" and not _is_letter(ch):
                kind = "double"
            if kind == "swap":
                key(nxt, extra=prev_extra); key(ch)
                back(2, rng.uniform(220, 520))
                key(ch, wait=rng.uniform(60, 140)); key(nxt)
                i += 2
                continue
            wrong = rng.choice(_neighbors(ch)) if kind == "sub" else ch
            key(wrong, extra=prev_extra)
            if kind == "double":
                key(ch)
                lag = 0
                back(1 + lag, rng.uniform(180, 450))
                i += 1
                continue
            # substitution: notice right away (65%) or a few chars later (35%)
            lag = 0 if rng.random() < 0.65 else min(rng.choice([1, 2, 3]), n - i - 1)
            for j in range(lag):
                key(text[i + 1 + j])
            back(1 + lag, rng.uniform(180, 520) if lag == 0 else rng.uniform(250, 650))
            key(ch, wait=rng.uniform(60, 150))
            for j in range(lag):
                key(text[i + 1 + j])
            i += 1 + lag
            continue
        key(ch, extra=prev_extra)
        i += 1
    return acts


def apply(acts: list[Act]) -> str:
    """Replay a plan on a plain string (for tests)."""
    buf: list[str] = []
    for a in acts:
        if a.kind == "type": buf.append(a.ch)
        elif a.kind == "backspace" and buf: buf.pop()
    return "".join(buf)


def duration_ms(acts: list[Act]) -> float:
    return sum(a.wait_ms for a in acts)


def type_human(page, text: str, rng: random.Random | None = None) -> None:
    """Type text into the focused element of a Playwright page."""
    kb = page.keyboard
    start = time.monotonic()      # schedule against a clock so hold time and CDP latency do not add up
    due = 0.0
    for a in plan(text, rng):
        due += a.wait_ms / 1000
        lag = due - (time.monotonic() - start)
        if lag > 0:
            time.sleep(lag)
        if a.kind == "type":
            kb.type(a.ch, delay=a.hold_ms)
        elif a.kind == "backspace":
            kb.press("Backspace")


def insert_paragraphs(page, text: str) -> None:
    """Put multi-line text into a ProseMirror composer in one go (like a paste), Shift+Enter between lines."""
    kb = page.keyboard
    lines = text.split("\n")
    for k, line in enumerate(lines):
        if k:
            kb.press("Shift+Enter")
        if line:
            kb.insert_text(line)

#!/usr/bin/env python3
"""Karaoke .ass captions for the Goldsboro 1961 shorts (one part per ~70 s of film).

Display text AND timing come from shorts/words.json — the DP alignment of the
recorded VO against the narration script (absolute seconds on the 704.08 s film).
No ASR pass: the tokens are already correct spelling, spoken order, per-word times.

Each part opens a few seconds early so the previous part's closing sentence is
inside the cut as a spoken recap hook.

usage: build_caps.py [part ...]   (default: all)
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
WORDS = os.path.join(BASE, "words.json")
PARTS = {int(k): v for k, v in json.load(open(os.path.join(BASE, "parts.json"))).items()}

MAX_CHARS = 24
MAX_WORDS = 6


def ts(x):
    x = max(0.0, float(x))
    h = int(x // 3600)
    m = int((x % 3600) // 60)
    s = x % 60
    return "%d:%02d:%05.2f" % (h, m, s)


def clean(w):
    return w.strip(".,;:!?\"'()").strip()


HDR = (
    "[Script Info]\n"
    "ScriptType: v4.00+\n"
    "PlayResX: 1080\n"
    "PlayResY: 1920\n"
    "WrapStyle: 0\n"
    "ScaledBorderAndShadow: yes\n"
    "\n"
    "[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
    "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
    "Alignment, MarginL, MarginR, MarginV, Encoding\n"
    "Style: Cap,DejaVu Sans,64,&H00F2E6D2,&H0046272B,&H00120A08,&H96000000,0,0,0,0,100,100,1,0,1,5,2,2,70,70,150,1\n"
    "\n"
    "[Events]\n"
    "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
)


def build(part):
    p = PARTS[part]
    ss, t, end = float(p["ss"]), float(p["t"]), float(p["end"])
    words = json.load(open(WORDS))

    # window filter: `>` on the upper bound leaks the next sentence's first word
    sel = [w for w in words if w["start"] >= ss - 0.15 and w["start"] < ss + t - 0.05]

    groups, cur, chars = [], [], 0
    for w in sel:
        txt = clean(w["word"])
        if not txt:
            continue
        add = len(txt) + (1 if cur else 0)
        if cur and (chars + add > MAX_CHARS or len(cur) >= MAX_WORDS):
            groups.append(cur)
            cur, chars = [], 0
            add = len(txt)
        cur.append(w)
        chars += add
    if cur:
        groups.append(cur)

    out = [HDR]
    for g in groups:
        # monotonic guard: a group's end never precedes the next group's start
        g0 = g[0]["start"]
        g1 = g[-1]["end"]
        a, b = g0 - ss, g1 - ss
        if a < 0:
            a = 0.0
        if b <= a:
            b = a + 0.35
        line = []
        for i, w in enumerate(g):
            nxt = g[i + 1]["start"] if i + 1 < len(g) else g1
            dur_cs = max(8, int(round((nxt - w["start"]) * 100)))
            line.append("{\\k%d}%s" % (dur_cs, clean(w["word"])))
        out.append("Dialogue: 0,%s,%s,Cap,,0,0,0,,%s\n" % (ts(a), ts(b), " ".join(line)))
    path = os.path.join(BASE, "captions_p%d.ass" % part)
    open(path, "w").write("".join(out))
    print("part %-2d ss=%7.2f t=%6.2f  words=%-4d groups=%-3d -> %s"
          % (part, ss, t, len(sel), len(groups), os.path.basename(path)))


if __name__ == "__main__":
    want = [int(x) for x in sys.argv[1:]] or sorted(PARTS)
    for p in want:
        build(p)
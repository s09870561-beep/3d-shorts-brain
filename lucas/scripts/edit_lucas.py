"""Lucas pause trim (2026-12-19, user: "yes" to trimming the opening's pauses).
Measured: the first 18 s held 4.4 s of VO silence and 9 pauses > 0.3 s (sniper, the hit reel: 1.8 s / 2).
Each cut trims the silent tail of a pause WITH the picture (no speed-up), keeping ~3 frames after the word and ~2 before
the next. Joins were checked (frame jump / normal step <= 2.4, and by eye: 61, 268, 312 sit in slow pushes, 361 in a
whip blur, 140/450/557 on shot changes). Skipped: the 0.39 s before "with 200 pieces" (the 0-200 tally starts at 478)
and the 0.28 s after "later," (join jumped 5.7x). CUTS are old-frame ranges [a, b) removed; old frames stay the source of truth."""
CUTS = [(61, 70), (140, 146), (210, 213), (268, 275), (312, 316), (361, 369), (415, 418), (450, 457), (557, 565)]
N_OLD = 1062
N = N_OLD - sum(b - a for a, b in CUTS)
KEEP = []
_s = 1
for a, b in CUTS: KEEP.append((_s, a - 1)); _s = b
KEEP.append((_s, N_OLD))

def new(f):
    "old frame -> new frame (None inside a cut); fractional frames allowed"
    d = 0
    for a, b in CUTS:
        if f < a: break
        if f < b: return None
        d += b - a
    return f - d

def snap(f):
    "old frame -> new frame; a frame inside a cut lands on the first frame after it"
    n = new(f)
    return n if n is not None else new(next(b for a, b in CUTS if a <= f < b))

def t_new(t):
    n = new(t * 30 + 1)
    return None if n is None else (n - 1) / 30

def frames():
    return [f for a, b in KEEP for f in range(a, b + 1)]

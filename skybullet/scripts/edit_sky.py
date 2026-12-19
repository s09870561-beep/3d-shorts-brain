"""Sky-bullet pause trim (2026-12-19, user: "a lot of pauses ... remove that").
Measured: 25 VO pauses > 0.2 s, 8.9 s of silence in 40 s. 20 cuts trim silent pause tails WITH the picture (no speed-up),
keeping ~3 frames after the word and ~2 before the next; 13 sit on shot changes, the rest were checked by ratio AND by eye
(fireworks / moving clouds give high ratios with no visible jump). Kept on purpose: the "kilometres... and" dead hang is only
shortened, the comic pause before "Two" (f1038-1046) stays, the 0.2 s pauses at f16 and f900 stay.
CUTS are old-frame ranges [a, b) removed; old frames stay the source of truth."""
CUTS = [(60, 67), (105, 109), (144, 150), (209, 214), (249, 255), (282, 286), (318, 321), (368, 371), (470, 482), (519, 526),
        (549, 554), (589, 594), (675, 680), (736, 745), (786, 791), (835, 841), (862, 869), (967, 972), (1113, 1122), (1143, 1147)]
N_OLD = 1201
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

"""DNA edit v6 (2026-12-19, user: "pick the one ... remove boring part ... final polish"). Base picture = render_v5 (v5 orbit).
Measured on v5 (picture motion per 0.5 s + VO silence): VO silence was already 3.2 s in 30 s (all pauses <= 0.37 s, on
shot changes), so the slow part was picture: S07 "Red blood cells throw theirs out to make room for oxygen." = 2.8 s of slow
drift past big pale cells (motion 4.4-5 vs 20+ in the ride). It is a side note: "nine in ten of your cells have none. That
still leaves three trillion threads." reads cleanly without it. So S07 is cut: audio old 384-478 removed (replaces the v4
pause trims 382-388 and 471-478); the other v4 cuts and the New Horizons cut stay.
Picture: audio 383 -> 479 would land the S06 whip on a still close-up, so the picture keeps running the whip for 5 frames
(old 384-388, ends on a near-empty blue frame) and then joins S08 at 484 (cell drifting into the white-out). Voice, SFX and
captions use KEEP; frames() is the picture list. Old frame numbers stay the source of truth."""
CUTS = [(92, 102), (202, 209), (296, 304), (320, 325), (384, 479), (547, 551), (846, 1029)]
PIC = {479: 384, 480: 385, 481: 386, 482: 387, 483: 388}    # audio-old frame -> picture-old frame (whip run-on)
N_OLD = 1129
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

def t_new(t):
    "old time in s (frame f starts at (f-1)/30) -> new time, None inside a cut"
    n = new(t * 30 + 1)
    return None if n is None else (n - 1) / 30

def segs_samples(at):
    "kept [i, j) sample ranges for a function at(frame) -> sample index"
    return [(at(a), at(b + 1)) for a, b in KEEP]

def frames():
    "picture: old frame shown at each new frame"
    return [PIC.get(f, f) for a, b in KEEP for f in range(a, b + 1)]

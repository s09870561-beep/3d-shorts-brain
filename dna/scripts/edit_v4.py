"""DNA v4 edit (2026-12-19, user: "first 18 seconds not hooking: pauses, pacing").
Measured: the first 18 s held 3.3 s of VO silence and 7 pauses > 0.3 s; the sniper reel (best performer) has 1.8 s and 2.
Almost every pause sits on a shot change, so the tail of the outgoing shot is trimmed WITH the voice (no speed-up):
each pause keeps ~0.17 s (3 frames after the word, 2 before the next). Join check (frame jump vs normal step) in the
lessons; the cell pause 129-134 stays (its join jumped the camera backwards). Plus the v3 New Horizons cut.
CUTS are old-frame ranges [a, b) removed. Old frame numbers stay the source of truth; map with new()/t_new()."""
CUTS = [(92, 102), (202, 209), (296, 304), (320, 325), (382, 388), (471, 478), (547, 551), (846, 1029)]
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

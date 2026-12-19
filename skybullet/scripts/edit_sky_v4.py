"""Sky-bullet edit v4 (2026-12-19, user: "remove pauses and boring part").
Measured on v3: the VO has only 0.88 s of silence left in 36.1 s, so the "pauses" are picture holds, not voice gaps.
v4 = the v3 cuts + one word cut: "straight up." after "Over five hundred shots," (old 1018-1038). It was redundant
(the stat label already reads SHOTS STRAIGHT UP) and sat on the stillest shot (tiny far platform, pull-back).
To hide the jump inside that pull-back, the PICTURE of old 1000-1043 is retimed to fit the kept audio (about 1.9x),
so the camera just pulls out faster; voice, SFX and captions use the plain cut (KEEP). The gun hammering
(979-999) stays in sync because the retime starts after it.
CUTS are old-frame ranges [a, b) removed; old frames stay the source of truth."""
import edit_sky as _v3
CUTS = sorted(_v3.CUTS + [(1018, 1039)])
RETIME = [(1000, 1043)]          # old picture span [p0, p1] squeezed into its kept audio length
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
    "picture: old frame shown at each new frame (audio-kept frames, with RETIME spans resampled)"
    out = [f for a, b in KEEP for f in range(a, b + 1)]
    for p0, p1 in RETIME:
        i0, i1 = out.index(p0), out.index(p1)
        n = i1 - i0
        out[i0:i1 + 1] = [round(p0 + (p1 - p0) * k / n) for k in range(n + 1)]
    return out

"""DNA v3 edit (2026-12-19, user: "sound design and other components did not catch me at all").
One cut: old frames 846-1028 (the New Horizons sentence, ~6 s of a near-static Pluto/probe hold, motion 1-6 vs 20+ in the ride)
go; "Out by Pluto." runs straight into the rope's whip-back on "And all of it...". Locked VO is cut in the edit, never rewritten.
Old frame numbers stay the source of truth (renders, timestamps, cues); map them with new()."""
CUT_A, CUT_B = 846, 1029          # first removed old frame, first kept old frame after the cut
DROP = CUT_B - CUT_A              # 183 frames
N_OLD = 1129; N = N_OLD - DROP    # 946 frames = 31.53 s
KEEP = [(1, CUT_A - 1), (CUT_B, N_OLD)]

def new(f):
    "old frame -> new frame (None inside the cut); fractional frames allowed"
    if f < CUT_A: return f
    if f < CUT_B: return None
    return f - DROP

def old(n):
    "new frame -> old frame"
    return n if n < CUT_A else n + DROP

def t_new(t):
    "old time (s, frame f starts at (f-1)/30) -> new time, None inside the cut"
    a, b = (CUT_A - 1) / 30, (CUT_B - 1) / 30
    if t < a: return t
    if t < b: return None
    return t - DROP / 30

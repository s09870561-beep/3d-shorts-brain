# Stitches sound v3: same cues as mix_st2 (picture-locked), rebalanced against the sniper RELEASE mix.
# Measured on 2026-12-13 (v2_final vs sniper): equal LUFS, but SFX sat 6 dB under the voice in the phone band
# (sniper 12), 4.7 SFX onsets/s (sniper 2.6), voice 1.7 LU under the mix (sniper 0.7), music bright and thin
# (phone -21 / full -17 re VO; sniper -27 / -13), mix 3-4 dB brighter at 2-8 kHz.
# v3 = mix hierarchy, not new sounds:
#   1. hero hits keep their size; everything between them steps back (broadband + a deeper speech-band carve under the voice)
#   2. camera whooshes keep their own bus (not trimmed by the hierarchy)
#   3. music gets its low body back and leaves the speech band (dark bed like sniper)
#   4. master to the sniper numbers: -14.6 LUFS, TP <= -2.8 dBTP, no presence lift
#   python mix_st3.py [tag]      knobs: env K_<name>=value (see K below)
import os, sys, re
TAG = sys.argv[1] if len(sys.argv) > 1 else "v3"
K = dict(FILL=-6., FILLCARVE=12., HEROCARVE=7., OPEN=0., HOOK=1., PAY=2., WH=0., MUSGAP=-17., MUSDUCK=12., MUSLOW=6., MUS260=0., MUSHI=-7.,
         LUFS=-14.6, CEIL=-2.8, PRES=0., SUB=1.5, SFXHI=-4., HPRE=.04, HPOST=.28, SFXALL=0., EMO=1., GAPLIFT=1.5, EMOSHIFT=0.)        # = v5 emotion ride (v5b), 2026-12-13; EMO=0 SFXHI=-2 gives v3h
for k in K:
    if "K_" + k in os.environ: K[k] = float(os.environ["K_" + k])
HERO = (1, 61, 68, 80, 85, 134, 235, 415, 436, 456, 513, 604, 640, 697, 699, 701, 704, 731, 794)
# emotion ride for the whole SFX layer (dB re v3), frame -> dB; follows picture, voice and music (see SHOT_TABLE_v3_leg.md)
EMOK = [(1, -3), (8, -6), (55, -6), (61, -3), (85, -1.5), (100, -3), (110, -4), (118, -8), (134, -5), (142, -8),      # hook, rip, rewind gap, "healed" catch
        (155, -9), (205, -9), (213, -7), (224, -5.5), (235, -2.5), (242, -6), (250, -4), (262, -4), (276, -8),                     # explain, five pulls to "shut", slice in
        (290, -8.5), (325, -8), (333, -6), (345, -8.5), (370, -8.5), (376, -6),                                        # rope: music carries the wonder
        (386, -8), (405, -7), (415, -3), (424, -6), (436, -3.5), (446, -6), (456, -5), (470, -7),                      # music drops: SFX carry the tension, snap, stat
        (480, -9), (500, -7), (513, -3.5), (522, -8),                                                                  # ratchet build to "strong"
        (540, -10), (598, -10), (604, -5), (612, -7), (622, -8),                                                       # repair detail, vitamin C click
        (632, -6), (640, -2.5), (648, -7), (660, -8), (690, -6),                                                       # run out snap, fifty years
        (697, 1.5), (706, 1), (716, -.5), (724, -3), (731, -2.5), (742, -6),                                        # CLIMAX: old scar opens, "scurvy"
        (750, -11), (764, -12), (776, -9), (786, -5), (792, -3.5), (794, -3.5), (802, -6), (816, -8)]                                 # suck-out, orange payoff, music owns the end
SRC = open("D:/3d shorts/stitches/audio/mix_st2.py", encoding="utf8").read()
SRC = SRC.replace('TAG = sys.argv[1] if len(sys.argv) > 1 else "v2"', "")

def PM(m_):   # music: give back the body the cactus template took out; keep it out of the speech band
    a = "mus = shelf(mus, 140, -5, \"low\"); mus = peq(mus, 260, -4.5, .8)"
    if a in m_: m_ = m_.replace(a, f"mus = shelf(mus, 140, {K['MUSLOW']}, \"low\"); mus = peq(mus, 260, {K['MUS260']}, .8); mus = shelf(mus, 3200, {K['MUSHI']}, \"high\")")
    else: print("  [PM] music EQ line not in music block (patched in mix block instead)")
    return m_

def PX(x_):
    rep = [
        ("mus *= vph * 10 ** (-11.5 / 20)", f"mus *= vph * 10 ** ({K['MUSGAP']} / 20)"),
        ("(1 - 10 ** (-9 * act / 20))", f"(1 - 10 ** (-{K['MUSDUCK']} * act / 20))"),
        ("hk = carve(wrap(BUS[\"hk\"]) * G * 10 ** (1. / 20), 1500, 4000, 3)", f"hk = carve(wrap(BUS[\"hk\"]) * G * 10 ** ({1. + K['HOOK']} / 20), 1500, 4000, 3)"),
        ("pay = carve(wrap(BUS[\"pay\"]) * G * 10 ** (-.5 / 20), 1500, 4000, 3)", f"pay = carve(wrap(BUS[\"pay\"]) * G * 10 ** ({-.5 + K['PAY']} / 20), 1500, 4000, 3)"),
        ("whb = carve(wrap(BUS[\"wh\"]) * G, 1200, 4000, 4)", f"whb = carve(wrap(BUS[\"wh\"]) * G * 10 ** ({K['WH']} / 20), 1200, 4000, 4)"),
        ("sfx = fx + gr + hitb + hb + tick + whb + amb + verb + hk + pay", f"sfx = (shelf(HIER(fx + gr + hitb + hb + tick + amb + verb + hk + pay), 4500, {K['SFXHI']}, 'high') + whb) * (10 ** (({K['SFXALL']} + _emo) / 20))[:, None]"),
        ("m = peq(m, 3000, .8, .7)", f"m = peq(m, 3000, {K['PRES']}, .7)"),
        ("limit(m * g, 10 ** (-2.4 / 20))", f"limit(m * g, 10 ** ({K['CEIL']} / 20))"),
        ("g *= 10 ** ((-14.5 - I) / 20)", f"g *= 10 ** ((({K['LUFS']}) - I) / 20)"),
        ("if abs(I + 14.5) < .1: break", f"if abs(I - ({K['LUFS']})) < .1: break"),
        ("SUBW = uniform_filter1d(SUBW, int(.1 * SR))", f"SUBW = uniform_filter1d(SUBW, int(.1 * SR))\nsfx = sfx + sosfiltfilt(butter(4, 90, 'low', fs=SR, output='sos'), sfx, axis=0) * ((10 ** ({K['SUB']} / 20) - 1) * SUBW)[:, None]"),
    ]
    for a, b in rep:
        assert x_.count(a) == 1, a; x_ = x_.replace(a, b)
    if "mus = shelf(mus, 140, -5" in x_: x_ = PM(x_)
    # hierarchy: hero windows (-HPRE .. +HPOST s around each hero frame: the transient) keep size; between them the SFX step back
    hier = f'''
_hw = np.zeros(NS)
for _f in {HERO}: _hw[max(0, S(_f) - int({K['HPRE']} * SR)):S(_f) + int({K['HPOST']} * SR)] = 1.
_hw = uniform_filter1d(_hw, int(.04 * SR))
_ow = np.zeros(NS); _ow[:S(1) + int(.45 * SR)] = 1.; _ow = uniform_filter1d(_ow, int(.04 * SR))   # cold-open hit: never carved
_ef = np.arange(NS) / SR * 30 + 1
_emo = np.interp(_ef, [a for a, b in EMOK], [b for a, b in EMOK]) * {K['EMO']} + {K['EMO']} * {K['GAPLIFT']} * (1 - act) + {K['EMOSHIFT']}
_emo = uniform_filter1d(_emo, int(.06 * SR))
def HIER(x):
    fill = 1 - _hw
    x = x * (10 ** ({K['FILL']} * fill / 20))[:, None]
    band = sosfiltfilt(butter(2, [800, 5000], "band", fs=SR, output="sos"), x, axis=0)
    depth = ({K['FILLCARVE']} * fill + {K['HEROCARVE']} * _hw * (1 - _ow) + {K['OPEN']} * _ow) * act
    return x - band * (1 - 10 ** (-depth / 20))[:, None]
'''
    i = x_.index("sfx = (shelf(HIER("); x_ = x_[:i] + hier + x_[i:]
    dbg = """
if os.environ.get("PHDBG"):
    _ph = lambda z: sosfiltfilt(butter(4, [300, 7000], "band", fs=SR, output="sos"), np.asarray(z).mean(1) if np.ndim(z) > 1 else z)
    _a = act > .9; _vr = rms(_ph(vo)[_a]); _hm = _hw > .5
    for _n, _x in (("fx", fx), ("hit", hitb), ("hb", hb), ("amb", amb), ("verb", verb), ("hk", hk), ("pay", pay), ("wh", whb), ("mus", mus)):
        _p = _ph(_x); print(f"   PH {_n:5s} underVO {20*np.log10(rms(_p[_a])/_vr+1e-9):6.1f}  fill {20*np.log10(rms(_p[_a & ~_hm])/_vr+1e-9):6.1f}  hero {20*np.log10(rms(_p[_a & _hm])/_vr+1e-9):6.1f}")
    print("   hero-window share of speech time", round(float((_a & _hm).sum() / _a.sum()), 2))
"""
    j = x_.index("SUBW = np.zeros(NS)"); x_ = x_[:j] + dbg + x_[j:]
    return x_

assert SRC.count("exec(m_)") == 1 and SRC.count("exec(x_)") == 1
SRC = SRC.replace("exec(m_)", "exec(PM(m_))").replace("exec(x_)", "exec(PX(x_))")
print("K", K)
exec(SRC)

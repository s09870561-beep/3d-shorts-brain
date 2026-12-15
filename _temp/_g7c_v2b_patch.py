p = "D:/3d shorts/_temp/g7c_audio_v2.py"; s = open(p, encoding="utf-8").read()
pairs = [
 ('''BUS["ui"] = np.zeros((N, 2), np.float32)                 # v2: signature "fix complete" chime bus (lighter ducking)''',
  '''BUS["ui"] = np.zeros((N, 2), np.float32)                 # v2: signature "fix complete" chime bus (lighter ducking)
BUS["hit"] = np.zeros((N, 2), np.float32)                # v2b: the BIG hits on their own bus (own level, never pulled down by Foley)'''),
 # stronger phone translation
 ('''    lo_ = lp(x, 160, 2); sat = np.tanh(drive * norm(lo_)); body = bp(sat, 110, 380, 2)''',
  '''    lo_ = lp(x, 160, 2); sat = np.tanh(drive * 1.4 * norm(lo_)); body = bp(sat, 140, 480, 2)'''),
 # big hits -> hit bus
 ('''    ev("sfx", boulder_hit(1.4 if hero else 0.85), fi, -1 if hero else -6, px)''',
  '''    ev("hit" if hero else "sfx", boulder_hit(1.4 if hero else 0.85), fi, 0 if hero else -6, px)'''),
 ('''ev("sfx", phone(np.sin(2 * np.pi * np.cumsum(np.interp(tvec(ns(1.3)), [0, 1.3], [52, 28])) / SR) * env(ns(1.3), 0.004, 0.45), amt=0.7), 148, -4)''',
  '''ev("hit", phone(np.sin(2 * np.pi * np.cumsum(np.interp(tvec(ns(1.3)), [0, 1.3], [52, 28])) / SR) * env(ns(1.3), 0.004, 0.45), amt=0.9), 148, -4)'''),
 ('''place("sfx", st(norm(cold), 0.4), 0.015, -3)''', '''place("hit", st(norm(cold), 0.4), 0.015, -1)'''),
 ('''ev("sfx", slam(), 790, -2, 0.1)''', '''ev("hit", slam(), 790, -1, 0.1)'''),
 ('''ev("sfx", boulder_hit(0.8), 1175, -7)''', '''ev("hit", boulder_hit(0.8), 1175, -4)'''),
 ('''ev("sfx", boulder_hit(0.7), 1331, -9); ev("sfx", glint(), 1331, -14)''', '''ev("hit", boulder_hit(0.7), 1331, -3); ev("sfx", glint(), 1331, -14)'''),
 # wall courses join the build Foley (boosted, crisp, wide)
 ('''    ev("sfx", stone_clack(1.4), fl, -9, 0.0); ev("sfx", trowel(0.2), fl + 3, -20, 0.1)''',
  '''    ev("sfx_in", stone_clack(1.4), fl, -9, 0.0); ev("sfx_in", trowel(0.2), fl + 3, -20, 0.1)'''),
 # masking fixes
 ('''for f_ in (265, 481, 1161, 1600, 1981): riser(S_(f_) - 0.55, S_(f_) - 0.03, gain=-28)''',
  '''for f_ in (265, 481, 1161, 1600, 1981): riser(S_(f_) - 0.55, S_(f_) - 0.03, gain=-31)'''),
 ('''ev("sfx_in", grains(1.0, 900, 500, 3200, decay=0.7, lpf=4200), 1496, -14)''', '''ev("sfx_in", grains(1.0, 900, 500, 3200, decay=0.7, lpf=4200), 1496, -20)'''),
 ('''for k, f_ in enumerate((1703, 1706, 1709)): ev("sfx_in", norm(bp(wn(ns(0.2)), 700, 3000) * env(ns(0.2), 0.01, 0.06)), f_, -22, -0.3 + 0.3 * k)''',
  '''for k, f_ in enumerate((1703, 1706, 1709)): ev("sfx_in", norm(bp(wn(ns(0.2)), 700, 3000) * env(ns(0.2), 0.01, 0.06)), f_, -29, -0.3 + 0.3 * k)'''),
 # suck-outs: everything drops (door keeps its creak build: sfx not dipped there)
 ('''for k in ("mus", "amb"): BUS[k] = BUS[k] * dip[:, None]
for k in ("sfx", "amb", "mus", "ui"): BUS[k] = BUS[k] * gate[:, None]''',
  '''dip_all = np.ones(N)
for f_ in (931, 1175, 1331):
    t1_ = S_(f_) - 0.02; t0_ = t1_ - 0.26
    dip_all = np.minimum(dip_all, np.interp(tvec(N), [0, t0_ - 0.03, t0_, t1_, t1_ + 0.01, DUR], [1, 1, db(-22), db(-22), 1, 1]))
for k in ("mus", "amb"): BUS[k] = BUS[k] * dip[:, None]
for k in ("sfx", "ui"): BUS[k] = BUS[k] * dip_all[:, None]
for k in ("sfx", "amb", "mus", "ui", "hit"): BUS[k] = BUS[k] * gate[:, None]'''),
 ('''set_level("mus", LV - 10.0); set_level("sfx", LV - 9.0); set_level("amb", LV - 15.0); set_level("ui", LV - 17.0)''',
  '''set_level("mus", LV - 10.0); set_level("sfx", LV - 10.0); set_level("amb", LV - 15.0); set_level("ui", LV - 17.0); set_level("hit", LV - 12.0)'''),
 ('''U = duck2(BUS["ui"], -2.0 * act, -6.0 * act)
M, S, A, U = (x * gate[:, None] for x in (M, S, A, U))                            # re-assert the hard mute after zero-phase ducking
BED = M + S + A + U''',
  '''U = duck2(BUS["ui"], -2.0 * act, -6.0 * act)
H = duck2(BUS["hit"], -1.0 * act, -7.0 * act)
M, S, A, U, H = (x * gate[:, None] for x in (M, S, A, U, H))                      # re-assert the hard mute after zero-phase ducking
S = S + H                                                                            # hits ride in the SFX stem
BED = M + S + A + U'''),
]
for a, b in pairs:
    assert a in s, a[:70]; s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s); print("patched v2b")

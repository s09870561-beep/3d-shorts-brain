p = "D:/3d shorts/_temp/g7c_audio_v2.py"; s = open(p, encoding="utf-8").read()
pairs = [
 # outputs (v1 stays untouched for A/B)
 ('''OUTD = os.path.join(T, "g7c"); os.makedirs(OUTD, exist_ok=True)''',
  '''OUTD = os.path.join(T, "g7c_v2"); os.makedirs(OUTD, exist_ok=True)
BUS["ui"] = np.zeros((N, 2), np.float32)                 # v2: signature "fix complete" chime bus (lighter ducking)'''),
 ('''sf.write(os.path.join(D, "cave", "cave_mix_master.wav"), y.astype(np.float32), SR, subtype="PCM_24")''',
  '''sf.write(os.path.join(D, "cave", "cave_mix_master_v2.wav"), y.astype(np.float32), SR, subtype="PCM_24")'''),
 ('''json.dump(LOG, open(os.path.join(OUTD, "g7c_log.json"), "w"), indent=1)''', '''json.dump(LOG, open(os.path.join(OUTD, "g7c_v2_log.json"), "w"), indent=1)'''),
 # (1) phone-speaker translation: saturated 110-380 Hz harmonics on every low-end hit
 ('''def boulder_hit(big=1.0):''', '''def phone(x, drive=3.2, amt=0.6):
    """v2: phone-speaker translation -- saturate the sub (<160 Hz) and keep only its 110-380 Hz harmonics."""
    lo_ = lp(x, 160, 2); sat = np.tanh(drive * norm(lo_)); body = bp(sat, 110, 380, 2)
    return norm(norm(x) + amt * norm(body))
def boulder_hit(big=1.0):'''),
 ('''    sn = rock_snap(1.0); out[:len(sn)] += 0.5 * sn
    return norm(lp(out, 6000, 4))''', '''    sn = rock_snap(1.0); out[:len(sn)] += 0.5 * sn
    return phone(lp(out, 6000, 4), amt=0.7)'''),
 ('''        c = click(rng.uniform(2200, 3400), 0.03); j = ns(0.02 + 0.03 * i); out[j:j + len(c)] += 0.18 * c * 0.7 ** i
    return norm(out)''', '''        c = click(rng.uniform(2200, 3400), 0.03); j = ns(0.02 + 0.03 * i); out[j:j + len(c)] += 0.18 * c * 0.7 ** i
    return phone(out, amt=0.65)'''),
 ('''    n = ns(dec * 3); place("mus", norm(np.sin(2 * np.pi * np.cumsum(np.interp(tvec(n), [0, dec * 3], [f0, f1])) / SR) * env(n, 0.003, dec)) * db(gain), t0)''',
  '''    n = ns(dec * 3); x = np.sin(2 * np.pi * np.cumsum(np.interp(tvec(n), [0, dec * 3], [f0, f1])) / SR) * env(n, 0.003, dec)
    x[:ns(0.01)] += 0.25 * bp(wn(ns(0.01)), 1800, 4200) * env(ns(0.01), 0.0002, 0.002)     # attack click: readable on phones
    place("mus", phone(x, amt=0.55) * db(gain), t0)'''),
 ('''ev("sfx", norm(np.sin(2 * np.pi * np.cumsum(np.interp(tvec(ns(1.3)), [0, 1.3], [52, 28])) / SR) * env(ns(1.3), 0.004, 0.45)), 148, -4)''',
  '''ev("sfx", phone(np.sin(2 * np.pi * np.cumsum(np.interp(tvec(ns(1.3)), [0, 1.3], [52, 28])) / SR) * env(ns(1.3), 0.004, 0.45), amt=0.7), 148, -4)'''),
 # (2) cold open: a sharp hit in the first frames + a faster swoop; (3) loop bridge inhale
 ('''ev("sfx", whoosh(2.4, 180, 900, lpf=2600, a=1.2, r=0.9), 1, -10, -0.2)''',
  '''ev("sfx", whoosh(2.4, 180, 900, lpf=2600, a=0.6, r=0.9), 1, -11, -0.2)
cold = np.zeros(ns(1.6)); cs_ = rock_snap(0.9); cold[:len(cs_)] += cs_
gw = whoosh(0.7, 2400, 300, lpf=5200, a=0.012, r=0.6); cold[:len(gw)] += 0.8 * gw                 # wind slam
ish = ice_shimmer(0.9, 40); cold[ns(0.02):ns(0.02) + len(ish)] += 0.35 * ish
th_ = phone(thump(70, 34, 0.05, 0.25, 1.2, click=0.5, clp=1600), amt=0.7); cold[:len(th_)] += 0.9 * th_
place("sfx", st(norm(cold), 0.4), 0.015, -3)                                                     # v2 COLD OPEN hit (also the loop landing)
inh = whoosh(1.15, 220, 3400, lpf=6500, a=1.1, r=0.02); place("sfx", st(inh, 0.5), DUR - 1.15, -9)   # v2 loop bridge: reverse inhale into f1'''),
 # (5) signature 3-note "fix complete" chime replaces the generic peach glints
 ('''for p in TS["peach_terms"]: ev("sfx", glint(), p["frame_start"], -24, 0.0)''',
  '''def chime(final=False):
    notes = (81, 86, 90 if final else 89); n = ns(2.4 if final else 1.6); out = np.zeros((n, 2))
    for i, m in enumerate(notes):
        f = 440.0 * 2 ** ((m - 69) / 12); nn = n - ns(0.075 * i); tt_ = tvec(nn)
        x = (np.sin(2 * np.pi * f * tt_) + 0.35 * np.sin(2 * np.pi * f * 2.0 * tt_) * np.exp(-tt_ / 0.25) + 0.12 * np.sin(2 * np.pi * f * 3.01 * tt_) * np.exp(-tt_ / 0.12))
        x *= np.clip(tt_ / 0.003, 0, 1) * np.exp(-tt_ / (0.9 if final else 0.55))
        pan = (-0.25, 0.0, 0.25)[i]; a = (pan + 1) * np.pi / 4
        out[ns(0.075 * i):, 0] += x * math.cos(a); out[ns(0.075 * i):, 1] += x * math.sin(a)
    return out / (np.abs(out).max() + 1e-9)
for f_ in (265, 487, 796, 1187, 1628, 1693): place("ui", chime(), S_(f_), 0.0)
place("ui", chime(final=True), S_(1981), 1.5)'''),
 # (6) satisfying build Foley: +3.5 dB, crisper presence, wider image
 ('''BUS["sfx"] += BUS["sfx_in"] + 0.08 * wet / (np.abs(ir).sum(0).mean() ** 0.5)''',
  '''fol = BUS["sfx_in"] + 0.08 * wet / (np.abs(ir).sum(0).mean() ** 0.5)
fol = fol + 0.45 * bp(fol, 2000, 5200, 2)                                          # v2: crisper presence on the build Foley
mid_, side_ = (fol[:, 0] + fol[:, 1]) / 2, (fol[:, 0] - fol[:, 1]) / 2; side_ *= 1.45
fol = np.stack([mid_ + side_, mid_ - side_], 1)                                    # v2: wider
BUS["sfx"] += fol * db(3.5)'''),
 # (4) quarter-second suck-outs before the big hits
 ('''for k in ("sfx", "amb", "mus"): BUS[k] = BUS[k] * gate[:, None]''',
  '''dip = np.ones(N)
for f_ in (790, 931, 1175, 1331):
    t1_ = S_(f_) - 0.02; t0_ = t1_ - 0.26
    dip = np.minimum(dip, np.interp(tvec(N), [0, t0_ - 0.03, t0_, t1_, t1_ + 0.01, DUR], [1, 1, db(-22), db(-22), 1, 1]))
for k in ("mus", "amb"): BUS[k] = BUS[k] * dip[:, None]
for k in ("sfx", "amb", "mus", "ui"): BUS[k] = BUS[k] * gate[:, None]'''),
 ('''place("mus", st(norm(lp(pink(n_), 2500) * (tvec(n_) / tvec(n_)[-1]) ** 3), 0.5) * db(-34), S_(919))''',
  '''place("mus", st(norm(lp(pink(n_), 2500) * (tvec(n_) / tvec(n_)[-1]) ** 3), 0.5) * db(-34), S_(911))'''),
 # (7) short risers into each payoff (10-ft riser now ends before its suck-out)
 ('''sub_hit(S_(1175), -22, 62, 38, 0.4); riser(S_(1300), S_(1331), gain=-26)''',
  '''sub_hit(S_(1175), -22, 62, 38, 0.4); riser(S_(1300), S_(1323), gain=-26)
for f_ in (265, 481, 1161, 1600, 1981): riser(S_(f_) - 0.55, S_(f_) - 0.03, gain=-28)            # v2: half-second build into each payoff'''),
 # levels + chime bus ducking
 ('''set_level("mus", LV - 10.0); set_level("sfx", LV - 10.5); set_level("amb", LV - 15.0)''',
  '''set_level("mus", LV - 10.0); set_level("sfx", LV - 9.0); set_level("amb", LV - 15.0); set_level("ui", LV - 17.0)'''),
 ('''A = duck2(BUS["amb"], -5.0 * act, -11.0 * act)
M, S, A = (x * gate[:, None] for x in (M, S, A))                                  # re-assert the hard mute after zero-phase ducking
BED = M + S + A''',
  '''A = duck2(BUS["amb"], -5.0 * act, -11.0 * act)
U = duck2(BUS["ui"], -2.0 * act, -6.0 * act)
M, S, A, U = (x * gate[:, None] for x in (M, S, A, U))                            # re-assert the hard mute after zero-phase ducking
BED = M + S + A + U'''),
 ('''for k, x in (("music", M), ("sfx", S), ("amb", A), ("bed", BED)): sf.write''', '''for k, x in (("music", M), ("sfx", S), ("amb", A), ("ui", U), ("bed", BED)): sf.write'''),
]
for a, b in pairs:
    assert a in s, a[:70]; s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s); print("patched")

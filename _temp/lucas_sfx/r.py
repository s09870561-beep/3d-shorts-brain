# ---------------------------------------------------------------- report
bp = lambda x: sosfilt(butter(2, [600, 5000], "band", fs=SR, output="sos"), x, axis=0); ph = lambda x: sosfilt(butter(4, [300, 7000], "band", fs=SR, output="sos"), x, axis=0)
rms = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)
W = json.load(open(R + "vest/vest_timestamps.json", encoding="utf-8"))["words"]; V, Bd = bp(vo), bp(bed)
mg_ = [(rms(V[int(w["start"] * SR):int(w["end"] * SR)]) - rms(Bd[int(w["start"] * SR):int(w["end"] * SR)]), w["word"], w["frame_start"]) for w in W]
print("speech margin 600-5k: median %.1f dB" % np.median([x[0] for x in mg_]), "| worst", [(w, f, round(x, 1)) for x, w, f in sorted(mg_)[:10]])
P = ph(y.mean(1)); Pv = ph(vo.mean(1) * g); vpk = max(rms(Pv[at(w["frame_start"]):at(w["frame_start"]) + 9600]) for w in W)
print("voice phone-band peak (200 ms)", round(vpk, 1))
for f in sorted(HERO): a = at(f); print(f"{f:5d} full {rms(y[a:a + 9600]):6.1f} phoneMono {rms(P[a:a + 9600]):6.1f}")
Cm = B["cam"] * g
for f_, g_ in CAMQ: a = at(f_) - 3600; print(f"cam f{f_:5d} set {g_:6.1f}  whoosh-vs-mix {rms(Cm[max(0, a):a + 7200]) - rms(y[max(0, a):a + 7200]):6.1f} dB")
print("seam step", np.abs(y[0] - y[-1]).max().round(4), "typ", np.abs(np.diff(y[:4800], axis=0)).max().round(4))
mm = (y[:, 0] + y[:, 1]) / 2; print("mono fold-down vs stereo (dB):", round(rms(mm) - rms(y), 2))
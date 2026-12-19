# ---------------------------------------------------------------- hierarchy, wrap, duck, sum
TRIM = dict(hit=-4.5 + SFXG, fx=1. + SFXG, foley=-2. + SFXG, wh=-5. + SFXG, cam=float(os.environ.get("CAMG", "-4")) + SFXG, amb=0., air=0., mus=0.)
HERO = {35: 4.5, 95: 2, 179: 2, 292: 2, 357: 2.5, 409: 3, 549: 2, 629: 3, 716: 3, 969: 5, 1044: 3}
gain = np.zeros(X)
for f_, g_ in HERO.items(): i_ = at(f_) - int(.02 * SR); j_ = at(f_) + int(.4 * SR); gain[i_:j_] = np.maximum(gain[i_:j_], g_)
gain = uniform_filter1d(gain, int(.03 * SR)); hook = np.interp(1 + np.arange(X) / SR * 30, [1, 95, 105, 1e5], [1.5, 1.5, 0, 0])
for k_, v_ in TRIM.items(): BUS[k_] *= db(v_ + np.zeros(X) + (hook if k_ != "mus" else 0) + (gain if k_ == "hit" else gain * .4 if k_ in ("fx", "wh") else 0))[:, None]
for k in BUS: b = BUS[k]; e = b[L:2 * L]; b[:len(e)] += e; BUS[k] = b[:L]
v = subprocess.run(["ffmpeg", "-v", "error", "-i", R + "vest/vest_vo_LOCKED.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
vo = np.frombuffer(v, np.float32).reshape(-1, 2).astype(float); vo = np.pad(vo, ((0, max(0, L - len(vo))), (0, 0)))[:L]
ve = np.sqrt(uniform_filter1d((vo ** 2).mean(1), int(.03 * SR))); ve = maximum_filter1d(ve, int(.16 * SR)); ve = uniform_filter1d(ve, int(.07 * SR)); act = np.clip(ve / db(-24), 0, 1)
SOSL = butter(2, 280, "low", fs=SR, output="sos")
def duck(x, lo, hi, a=act): l = sosfiltfilt(SOSL, x, axis=0); return l * db(-lo * a)[:, None] + (x - l) * db(-hi * a)[:, None]
for k_, c_ in (("hit", db(-5.5)), ("cam", db(-7)), ("wh", db(-10)), ("foley", db(-12)), ("fx", db(-14))): BUS[k_] = np.tanh(BUS[k_] / c_) * c_
h = np.abs(BUS["hit"]).max(1); hs = uniform_filter1d(h, int(.004 * SR)); tr = hs > 2.2 * np.roll(uniform_filter1d(h, int(.12 * SR)), int(.07 * SR)) + db(-26)
gate = maximum_filter1d(tr.astype(float), int(.06 * SR)); gate = uniform_filter1d(gate, int(.012 * SR)); acth = act * (1 - .75 * gate)
CAMV = float(os.environ.get("CAMV", "16")); CAMB = float(os.environ.get("CAMB", "4"))
def carve(x, a=act):                               # voice band (600-5k) dips under speech, the body of the whoosh stays heard
    bnd = sosfiltfilt(butter(2, [600, 5000], "band", fs=SR, output="sos"), x, axis=0); return (x - bnd + bnd * db(-CAMV * a)[:, None]) * db(-CAMB * a)[:, None]
actc = uniform_filter1d(maximum_filter1d(np.clip(ve / db(-34), 0, 1), int(.06 * SR)), int(.03 * SR))   # cam carve: reacts to short, quiet words too
B = dict(hit=duck(BUS["hit"], 1.5, 10, acth), cam=carve(BUS["cam"], actc), fx=duck(BUS["fx"], 2, 9), foley=duck(BUS["foley"], 1.5, 8), wh=duck(BUS["wh"], 1, 4), mus=duck(BUS["mus"], 3, 11), amb=duck(BUS["amb"], 2, 8), air=duck(BUS["air"], 2, 7))
bed = sum(B.values()); mono_low = lambda x: np.stack([(x[:, 0] + x[:, 1]) / 2 + hp((x[:, 0] - x[:, 1]) / 2, 150), (x[:, 0] + x[:, 1]) / 2 - hp((x[:, 0] - x[:, 1]) / 2, 150)], -1)
bed = mono_low(bed); mix = vo + bed
def save(x, p): subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", p], input=x.astype(np.float32).tobytes(), check=True)
def meas(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], stderr=subprocess.PIPE, text=True, encoding="utf8", errors="ignore").stderr[-900:]
    return [float(re.search(k + r":\s+(-?[\d.]+)", e).group(1)) for k in (" I", "LRA", "Peak")]
def lim(x, c):
    pk_ = np.abs(x).max(1); w = int(.005 * SR); g = np.minimum(1, c / np.maximum(maximum_filter1d(pk_, 2 * w + 1, mode="wrap"), 1e-9)); a = np.exp(-1 / (.06 * SR)); y = np.empty_like(g); s = 1.
    for i in range(len(g)): s = g[i] if g[i] < s else 1 - (1 - s) * a if 1 - (1 - s) * a < g[i] else g[i]; y[i] = s
    return x * uniform_filter1d(y, w, mode="wrap")[:, None], y
g = 1.; OUT = O + f"vest_mix_{VER}.wav"
for q in range(8):
    y, gr = lim(mix * g, db(-3.0)); save(y, OUT); I, lra, tp = meas(OUT); print("I", I, "LRA", lra, "TP", tp, "maxGR", round(-20 * np.log10(gr.min()), 1))
    if abs(I + 14.5) < .12: break
    g *= db(-14.5 - I)
os.makedirs(O + "stems", exist_ok=True)
for k, b in B.items(): save(b * g, O + f"stems/{VER}_{k}.wav")
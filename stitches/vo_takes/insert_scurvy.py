# locked v1 read + "That's scurvy." (seed 23, same chain) dropped into the silence before "The fix is an orange."
import numpy as np, soundfile as sf, json, sys
L, SR = sf.read("../stitches_vo_LOCKED.wav"); X, _ = sf.read("sc_s23.wav"); FPS = 30
def runs(x, t0, t1, th=-50, mn=.12):
    h = 48; e = 20 * np.log10(np.sqrt(np.convolve(x * x, np.ones(480) / 480, "same"))[::h] + 1e-9); q = e < th; d = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); return [(a * h / SR, b * h / SR) for a, b in zip(d[::2], d[1::2]) if (b - a) * h / SR > mn and b * h / SR > t0 and a * h / SR < t1]
rl, rx = runs(L, 22.5, 26), runs(X, 22.5, 27.5); print("locked silences", np.round(rl, 3).tolist()); print("take silences  ", np.round(rx, 3).tolist())
SH = 1.2                                       # 36 whole frames
a = L[:int(23.95 * SR)].copy(); S0, S1 = rx[0][1] - .06, rx[1][0] + .10; s = X[int(S0 * SR):int(S1 * SR)].copy(); at = 24.15 - .06
N = 780 + int(SH * FPS); y = np.zeros(N * SR // FPS); f = int(.012 * SR); w = np.linspace(0, 1, f)
a[-f:] *= w[::-1]; y[:len(a)] += a; s[:f] *= w; s[-f:] *= w[::-1]; i = int(at * SR); y[i:i + len(s)] += s
b = L[int(24.12 * SR):].copy(); b[:f] *= w; j = int((24.12 + SH) * SR); y[j:j + len(b)] += b[:len(y) - j]
sf.write("v2_spliced.wav", y, SR, subtype="PCM_24"); print("N", N, N / FPS, "scurvy at", 24.15, "to", 24.15 + rx[1][0] - rx[0][1], "fix at", 24.226 + SH)
def lv(x, p, q): return round(20 * np.log10(np.sqrt(np.mean(x[int(p * SR):int(q * SR)] ** 2))), 1)
print("levels: open again", lv(y, 23.2, 23.8), "scurvy", lv(y, 24.15, 25.0), "fix..orange", lv(y, 25.43, 26.95))
import scipy.signal as ss
def bands(x): f, P = ss.welch(x, SR, nperseg=4096); return [round(10 * np.log10(P[(f >= a) & (f < b)].sum()), 1) for a, b in ((80, 250), (250, 800), (800, 2500), (2500, 6000), (6000, 12000))]
print("tone locked", bands(L), "\ntone full seed23", bands(X))

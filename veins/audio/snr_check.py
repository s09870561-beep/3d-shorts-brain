import soundfile as sf, numpy as np
from scipy.signal import butter, sosfiltfilt
SR = 48000
v, _ = sf.read("stem_vo_v3.wav"); m, _ = sf.read("stem_music_v3.wav"); s, _ = sf.read("stem_sfx_v3.wav")
bp = lambda x: sosfiltfilt(butter(2, [600, 5000], "band", fs=SR, output="sos"), x.mean(1), axis=0)
V, B = bp(v), bp(m + s)
w = int(.1 * SR); n = len(V) // w
ev = np.sqrt((V[:n * w].reshape(n, w) ** 2).mean(1) + 1e-12); eb = np.sqrt((B[:n * w].reshape(n, w) ** 2).mean(1) + 1e-12)
act = ev > ev.max() * .12
r = 20 * np.log10(ev / eb)
bad = [(round(i * .1 * 30 + 1), round(float(r[i]), 1)) for i in range(n) if act[i] and r[i] < 6]
print("voice windows", act.sum(), "SNR<6dB:", len(bad), "median", round(float(np.median(r[act])), 1)); print(bad)

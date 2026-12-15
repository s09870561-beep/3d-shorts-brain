import numpy as np, soundfile as sf
m, sr = sf.read(r"D:\3d shorts\_temp\basement_mix_master.wav"); vo, _ = sf.read(r"D:\3d shorts\basement\basement_vo.wav")
vo = np.pad(vo, (0, len(m) - len(vo))) * 10 ** (-2.99 / 20); res = m - np.stack([vo, vo], 1)
w0, w1 = int(55.97 * sr), int(56.32 * sr)
def dbfs(x): return 20 * np.log10(np.abs(x).max() + 1e-12)
print("SIL| non-VO residual in 55.970-56.320 s: peak %.1f dBFS | 0.5 s before: %.1f dBFS | 0.5 s after window end+0.9 s: %.1f dBFS" % (dbfs(res[w0:w1]), dbfs(res[w0 - int(0.5 * sr):w0 - int(0.02 * sr)]), dbfs(res[w1 + int(0.9 * sr):w1 + int(1.4 * sr)])))
print("SIL| VO words in window: 'lung' 56.00-56.26 s (f1681), 'cancer' 56.26-56.66 s (f1688) -> silence starts 30 ms before 'lung', lasts 0.350 s (frames %d-%d)" % (55.97 * 30 + 1, 56.32 * 30 + 1))

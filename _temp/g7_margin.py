import numpy as np, soundfile as sf, scipy.signal as ss, json
from scipy.ndimage import uniform_filter1d
SR = 48000
bed, _ = sf.read("g7/stem_bed.wav"); S, _ = sf.read("g7/stem_sfx.wav"); M, _ = sf.read("g7/stem_music.wav"); A, _ = sf.read("g7/stem_amb.wav")
vo, _ = sf.read("../basement/basement_vo.wav"); vo = np.pad(vo, (0, len(bed) - len(vo))); VO = np.stack([vo, vo], 1) * 10 ** (-3.01 / 20)
KB1, KA1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
KB2, KA2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
def mom(x):
    y = ss.lfilter(KB2, KA2, ss.lfilter(KB1, KA1, x, axis=0), axis=0); ms = uniform_filter1d((y ** 2).sum(1), int(0.4 * SR), mode="constant")
    c = np.arange(int(0.2 * SR), len(ms) - int(0.2 * SR), int(0.1 * SR)); return -0.691 + 10 * np.log10(ms[c] + 1e-12), c / SR
mv, t = mom(VO); mb, _ = mom(bed); msf, _ = mom(S); mm, _ = mom(M); ma, _ = mom(A)
sp = mv > (np.median(mv[mv > -50]) - 8)
low = np.where(sp & (mv - mb < 14))[0]
segs = []
for i in low:
    if segs and t[i] - segs[-1][1] <= 0.25: segs[-1][1] = t[i]; segs[-1][2] = min(segs[-1][2], mv[i] - mb[i]); segs[-1][3].append(i)
    else: segs.append([t[i], t[i], mv[i] - mb[i], [i]])
print("speech windows", sp.sum(), "| margin median %.1f p10 %.1f" % (np.median((mv - mb)[sp]), np.percentile((mv - mb)[sp], 10)))
for a, b, m, ii in segs:
    j = ii[int(np.argmin([(mv - mb)[k] for k in ii]))]
    print("  %6.2f-%6.2f s (f%4d-%4d) min margin %5.1f dB | VO %.1f sfx %.1f mus %.1f amb %.1f" % (a, b, a * 30 + 1, b * 30 + 1, m, mv[j], msf[j], mm[j], ma[j]))

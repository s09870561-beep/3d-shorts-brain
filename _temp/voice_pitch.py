"""Median F0 (pitch) and spread of a narration wav, via autocorrelation on voiced frames."""
import sys, wave, numpy as np
for path in sys.argv[1:]:
    w = wave.open(path); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    fl, hop = int(0.04 * sr), int(0.01 * sr); f0s = []
    for i in range(0, len(x) - fl, hop):
        f = x[i:i + fl] * np.hanning(fl)
        if np.sqrt((f ** 2).mean()) < 0.02: continue
        ac = np.correlate(f, f, "full")[fl - 1:]
        lo, hi = int(sr / 300), int(sr / 60)
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] / ac[0] > 0.45: f0s.append(sr / k)
    f0 = np.array(f0s)
    semis = 12 * np.log2(f0 / np.median(f0))
    print(f"{path.split(chr(92))[-1]}: median F0 {np.median(f0):.0f} Hz, p10-p90 {np.percentile(f0,10):.0f}-{np.percentile(f0,90):.0f} Hz, "
          f"pitch variation (sd) {semis.std():.1f} semitones, voiced frames {len(f0)}")

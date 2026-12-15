"""Final cinema audio pass, step 2: promote the chosen ElevenLabs takes (raw candidates stay in sfx_real/_orig/) to the slot files.
Light processing only, no synthesis:
  sfx_clay_pack      <- cand6 (heavy wet mud splat with low-mid body)                          as-is
  sfx_whoosh         <- cand5 (airy wind swoosh, 4-24 kHz air)                                 150 Hz high-pass (removes a sub thump)
  sfx_boom_hit       <- cand3 (warm 60-140 Hz chest punch)                                     as-is
  sfx_turbine_power  <- cand1 (smooth rising 80->106 Hz generator hum, natural fade, no buzz)  as-is
  sfx_lights_up      <- cascade of the two best real switch clicks (cand2 @0.279 s, cand1 @0.975 s) placed on the exact frames
                        dm_anim switches each cottage (8) and street lamp (5) on, slightly softer / darker toward the far end
python finish_sfx_takes.py   (overwrites only the five slot files; the archived _PREV_g5b takes and the candidates are untouched)"""
import os, numpy as np, soundfile as sf, scipy.signal as ss
from fractions import Fraction
D = r"D:\3d shorts\dam\audio\sfx_real"; O = os.path.join(D, "_orig"); SR = 48000; FPS = 30
rd = lambda n: sf.read(os.path.join(O, n + ".wav"), always_2d=True)[0]
wr = lambda slot, x: sf.write(os.path.join(D, slot + ".wav"), x, SR, subtype="PCM_24")

def lights_cascade():
    H = sorted(int(1505 + (0.02 + 0.92 * r / 7) * 40) for r in range(8))          # dm_anim: houses, HORD order
    L = sorted(int(1505 + (0.04 + 0.9 * r / 4) * 40) for r in range(5))           # dm_anim: street lamps
    ev = sorted([(f, "house") for f in H] + [(f, "lamp") for f in L])
    def cut(name, t):
        x = rd(name); p = int(t * SR); c = x[p - int(0.006 * SR):p + int(0.16 * SR)].copy()
        fi, fo = int(0.002 * SR), int(0.04 * SR)
        c[:fi] *= np.linspace(0, 1, fi)[:, None]; c[-fo:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo)))[:, None]
        return c / np.abs(c).max()
    clicks = [cut("sfx_lights_up_cand2", 0.279), cut("sfx_lights_up_cand1", 0.975)]
    rng = np.random.default_rng(1505); f0 = ev[0][0]
    out = np.zeros((int((ev[-1][0] - f0) / FPS * SR) + int(0.3 * SR), 2))
    for k, (f, kind) in enumerate(ev):
        c = clicks[0] if kind == "house" else clicks[1]
        st = rng.uniform(-1.0, 1.0) + (0.0 if kind == "house" else -1.5)             # lamps a touch lower; every click a little different
        fr = Fraction(2 ** (-st / 12)).limit_denominator(300); c = ss.resample_poly(c, fr.numerator, fr.denominator, axis=0)
        d = k / (len(ev) - 1)                                                          # 0 = first (nearest the line end) ... 1 = last
        cut_hz = 14000 - 7000 * d; c = ss.sosfilt(ss.butter(2, cut_hz, "low", fs=SR, output="sos"), c, axis=0)
        g = 10 ** ((-5.0 * d + rng.uniform(-0.8, 0.4) - (0 if kind == "house" else 1.5)) / 20)
        i = int(round((f - f0) / FPS * SR)); out[i:i + len(c)] += c * g
    return out * (10 ** (-1 / 20) / np.abs(out).max()), ev

def main():
    wr("sfx_clay_pack", rd("sfx_clay_pack_cand6"))
    wr("sfx_whoosh", ss.sosfiltfilt(ss.butter(4, 150, "high", fs=SR, output="sos"), rd("sfx_whoosh_cand5"), axis=0))
    wr("sfx_boom_hit", rd("sfx_boom_hit_cand3"))
    wr("sfx_turbine_power", rd("sfx_turbine_power_cand1"))
    lc, ev = lights_cascade(); wr("sfx_lights_up", lc)
    print("lights cascade:", len(ev), "clicks on frames", [f for f, _ in ev], "%.2f s" % (len(lc) / SR))

if __name__ == "__main__":
    main()

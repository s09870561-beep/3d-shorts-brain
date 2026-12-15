"""A/B check of the cave mix v1 vs v2: phone-speaker translation, cold open, loop seam, suck-outs, Foley, speech-band clarity."""
import numpy as np, soundfile as sf, scipy.signal as ss
from scipy.ndimage import uniform_filter1d
SR = 48000; T = "D:/3d shorts/_temp"
def S_(f): return (f - 1) / 30.0
def rd(p): return sf.read(p, dtype="float64")[0]
V = {"v1": {"mix": rd("D:/3d shorts/cave/cave_mix_master.wav"), "bed": rd(f"{T}/g7c/stem_bed.wav"), "sfx": rd(f"{T}/g7c/stem_sfx.wav")},
     "v2": {"mix": rd("D:/3d shorts/cave/cave_mix_master_v2.wav"), "bed": rd(f"{T}/g7c_v2/stem_bed.wav"), "sfx": rd(f"{T}/g7c_v2/stem_sfx.wav")}}
phone = ss.butter(4, [220, 8000], "band", fs=SR, output="sos")               # small phone speaker: nothing under ~200 Hz
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
def pk_db(x): return 20 * np.log10(np.abs(x).max() + 1e-12)
def seg(x, a, b): return x[int(a * SR):int(b * SR)]
def ph(x): return ss.sosfilt(phone, x.sum(1) / 2)
print("1) PHONE-SPEAKER impact punch (peak of the bed through a 220 Hz-8 kHz phone filter, 0.25 s after the hit):")
for name, f in (("hero boulder f148", 148), ("door slam f790", 790), ("Big mistake f931", 931), ("flue break f1175", 1175), ("10 FEET f1331", 1331)):
    r = [pk_db(seg(ph(V[k]["bed"]), S_(f), S_(f) + 0.25)) for k in ("v1", "v2")]
    print(f"   {name:20s} v1 {r[0]:6.1f} dBFS  v2 {r[1]:6.1f} dBFS  ({r[1] - r[0]:+.1f} dB)")
print("2) COLD OPEN, first 0.30 s of the BED (phone):", "  ".join(f"{k} {pk_db(seg(ph(V[k]['bed']), 0, 0.30)):.1f} dBFS peak" for k in ("v1", "v2")))
print("3) LOOP BRIDGE, bed in the last 0.30 s vs first 0.30 s:", "  ".join(f"{k} end {rms_db(seg(V[k]['bed'], 66.33, 66.63)):.1f} / start {rms_db(seg(V[k]['bed'], 0, 0.3)):.1f} dBFS" for k in ("v1", "v2")))
print("4) SUCK-OUTS (music+amb+sfx bed RMS in the 0.25 s gap before the hit vs the 0.5 s before that):")
for f in (790, 931, 1175, 1331):
    t = S_(f); r = [(rms_db(seg(V[k]["bed"], t - 0.26, t - 0.03)), rms_db(seg(V[k]["bed"], t - 0.8, t - 0.3))) for k in ("v1", "v2")]
    print(f"   f{f}: v1 gap {r[0][0]:.1f} vs lead-in {r[0][1]:.1f} | v2 gap {r[1][0]:.1f} vs lead-in {r[1][1]:.1f} dBFS")
print("6) BUILD FOLEY level (sfx stem RMS, phone):")
for name, a, b in (("arch stones", 214, 245), ("trench chisel", 450, 490), ("wall courses", 715, 790), ("hearth+fire", 855, 895), ("flue bites", 1134, 1180), ("floorboards", 1520, 1565), ("shelf dressing", 1594, 1615)):
    r = [rms_db(seg(ph(V[k]["sfx"]), S_(a), S_(b))) for k in ("v1", "v2")]
    print(f"   {name:15s} v1 {r[0]:6.1f}  v2 {r[1]:6.1f}  ({r[1] - r[0]:+.1f} dB)")
sos = ss.butter(4, [600, 5000], "band", fs=SR, output="sos")
def bandlev(x):
    y = ss.sosfilt(sos, x.sum(1)); ms = uniform_filter1d(y ** 2, int(0.4 * SR), mode="constant"); c = np.arange(int(0.2 * SR), len(ms) - int(0.2 * SR), int(0.1 * SR))
    return 10 * np.log10(ms[c] + 1e-14), c / SR
print("7) SPEECH-BAND (600 Hz-5 kHz) VO-over-bed margin:")
for k in ("v1", "v2"):
    vo = V[k]["mix"] - V[k]["bed"]; v, t = bandlev(vo); b, _ = bandlev(V[k]["bed"]); sp = v > v.max() - 30; m = (v - b)[sp]
    low = [f"f{int(tt * 30) + 1}:{vv - bb:.0f}" for tt, vv, bb, s_ in zip(t, v, b, sp) if s_ and vv - bb < 6]
    print(f"   {k}: median {np.median(m):.1f} dB, p10 {np.percentile(m, 10):.1f} dB, windows < 6 dB: {len(low)} {low[:12]}")

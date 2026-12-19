# ---------------------------------------------------------------- v3-style camera-move whooshes (peak frame = fastest frame of each move, cam_motion.json)
for args, kw in CAMW:
    mwhoosh(*args, **kw)
# ---------------------------------------------------------------- music: Paul Yudin "Discovery Epic" (~143.5 BPM); every re-entry follows a silence or a whip
MU = load(A + "derinkuyu/audio/paulyudin-discovery-epic-162477.mp3")
def norm(m): lv = np.sqrt(uniform_filter1d((m ** 2).mean(1), 3 * SR))[:, None] + 1e-4; m = m / lv ** .5; return m / np.sqrt((m[SR * 30:SR * 100] ** 2).mean())
MU = norm(MU); fm = int(.012 * SR)
def mseg(pos, a, b, fi=fm, fo=fm, g=1.):
    i, j = at(a), (at(b) if b <= N else L); k = int(pos * SR); y = MU[k:k + j - i].copy(); n1, n2 = max(fi, 1), max(fo, 1)
    y[:n1] *= np.sin(np.linspace(0, 1, n1) * np.pi / 2)[:, None]; y[-n2:] *= np.cos(np.linspace(0, 1, n2) * np.pi / 2)[:, None]; BUS["mus"][i:i + len(y)] += y * g
TA = 52.0
mseg(TA, 1, 281, 1, int(.03 * SR))                                   # hook drive -> hard cut 0.2 s before the blast
mseg(.9, 370, 578, int(.45 * SR), int(.08 * SR))                     # "The other never goes off": the track's quiet opening, lifts on "He lives"
mseg(26.0, 576, 742, int(.06 * SR), int(.03 * SR))                   # through the whip into the sky: 1961, the door, the fall; cut 0.3 s before the impact
mseg(60.0, 784, 1006, int(.25 * SR), int(.12 * SR))                  # relief on "and lives again" -> the South Lawn; out before "Sir," (comic pause)
mseg(TA - (L - at(1050)) / SR, 1050, N + 1, int(.25 * SR), 1)        # pre-roll of the bars that open f1: seamless loop
MV = {1: 1., 30: 1., 49: .85, 140: .85, 146: .9, 250: .95, 280: 1., 281: 0, 369: 0, 370: .35, 440: .4, 456: .55, 470: .75, 566: .8, 576: .9, 640: 1., 700: 1., 741: 1.05,
      742: 0, 783: 0, 784: .7, 822: .7, 840: .55, 980: .55, 1005: .5, 1006: 0, 1049: 0, 1050: .5, 1062: 1.}
BUS["mus"][:L] *= env(MV)[:, None] * db(-21 + MUSG)

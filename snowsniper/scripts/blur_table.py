"""python blur_table.py overlay_state.json blur_table.json [PX_PER_SAMPLE] [KMAX]
Blur samples per frame from the measured camera path: the 3 x 5 grid of scene points seen at frame f is projected with
the cameras of f-1 and f+1; screen motion over the 180-degree shutter (half a frame) = |p(f+1) - p(f-1)| / 4.
K = ceil(motion / PX_PER_SAMPLE), 1..KMAX, plus minimums where objects move fast (recoil, impact, pages)."""
import sys, json, math
import numpy as np

S = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
PXS = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
KMAX = int(sys.argv[4]) if len(sys.argv) > 4 else 10
W, H = 1080, 1920
N = 1053
# object motion the camera grid cannot see: (first, last, min K)
EVENTS = [(232, 238, 4), (375, 380, 3), (669, 675, 4),          # recoil + flash
          (833, 860, 4),                                        # impact burst, crumbs, roll + shake
          (893, 916, 4),                                        # calendar pages flying off
          (806, 833, 2)]                                        # the bullet (slow motion, spinning)


def proj(st, P):
    M = np.array(st['cam_m'])
    I = np.linalg.inv(M)
    k = st['lens'] / st['sensor'][0] * max(W, H)
    c = np.c_[P, np.ones(len(P))] @ I.T
    z = -c[:, 2]
    ok = z > 0.05
    z = np.where(ok, z, 1)
    return np.c_[W / 2 + c[:, 0] / z * k, H / 2 - c[:, 1] / z * k], ok


tab, vs, lost = {}, {}, []
for f in range(1, N + 1):
    st = S[str(f)]
    P = np.array(st['pts'])
    fa, fb = max(1, f - 1), min(N, f + 1)              # never difference across a shot change
    if S[str(fa)]['shot'] != st['shot']: fa = f
    if S[str(fb)]['shot'] != st['shot']: fb = f
    if fa == fb: fb = f                                  # one-frame shot: no camera motion known
    a, oka = proj(S[str(fa)], P)
    b, okb = proj(S[str(fb)], P)
    span = max(1, fb - fa)
    m = oka & okb
    if m.sum() < 3:
        lost.append(f)                                   # motion unknown here: take the neighbours' K below
    d = np.hypot(*(b - a).T)[m] if m.any() else np.array([0.0])
    v = float(np.percentile(d, 90)) / span * 0.5         # px over half a frame
    K = max(1, min(KMAX, math.ceil(v / PXS)))
    for a0, a1, kmin in EVENTS:
        if a0 <= f <= a1:
            K = max(K, kmin)
    tab[f] = K
    vs[f] = round(v, 1)
for f in lost:                                           # QC: K=1 on lost-grid frames left them sharp
    nb = [tab[g] for g in (f - 1, f + 1) if 1 <= g <= N and S[str(g)]['shot'] == S[str(f)]['shot'] and g not in lost]
    if nb:
        tab[f] = max(tab[f], max(nb))
print('lost-grid frames', len(lost))
json.dump({'K': tab, 'v': vs, 'px_per_sample': PXS}, open(OUT, 'w'), indent=0)
Ks = np.array(list(tab.values()))
print('frames', len(Ks), 'samples', int(Ks.sum()), 'mean K %.2f' % Ks.mean(),
      'hist', {int(k): int((Ks == k).sum()) for k in np.unique(Ks)})
top = sorted(vs.items(), key=lambda x: -x[1])[:12]
print('fastest (frame, px/half-frame):', top)

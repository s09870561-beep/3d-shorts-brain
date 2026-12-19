"""python snowsniper/audio/cam_motion_ss.py overlay_state.json cam_motion.json   (project root)
Camera speed per frame for the whoosh engine, from the measured camera path in the state dump: the 3 x 5 grid of scene
points seen at frame f is projected with the cameras of f-1 and f+1 (parallax-correct). speed = 90th-percentile screen
travel in % of frame height per frame, scaled so the blister thresholds (peaks > .75, mid > 1.8, top > 3, heavy > 5)
mean the same; az = horizontal travel (negative = world slides left); zoom = log change of the point spread."""
import sys, json
import numpy as np

S = json.load(open(sys.argv[1]))
W, H, N = 1080, 1920, 1053
SCALE = 0.5           # px-measured travel reads about 2x the blister key-table proxy for the same visible move


def proj(st, P):
    M = np.array(st['cam_m'])
    c = np.c_[P, np.ones(len(P))] @ np.linalg.inv(M).T
    z = -c[:, 2]
    ok = z > 0.05
    z = np.where(ok, z, 1)
    k = st['lens'] / st['sensor'][0] * max(W, H)
    return np.c_[W / 2 + c[:, 0] / z * k, H / 2 - c[:, 1] / z * k], ok


sp, az, zm = [], [], []
for f in range(1, N + 1):
    P = np.array(S[str(f)]['pts'])
    fa, fb = max(1, f - 1), min(N, f + 1)
    a, oa = proj(S[str(fa)], P)
    b, ob = proj(S[str(fb)], P)
    m = oa & ob
    span = fb - fa
    if m.sum() < 3:
        sp.append(0.0); az.append(0.0); zm.append(0.0); continue
    d = (b - a)[m] / span
    sp.append(float(np.percentile(np.hypot(d[:, 0], d[:, 1]), 90)) / H * 100 * SCALE)
    az.append(float(-np.median(d[:, 0])) / W * 100)
    ra = np.std(a[m], 0).sum() + 1e-6
    rb = np.std(b[m], 0).sum() + 1e-6
    zm.append(float(np.log(ra / rb)) / span)
sp = np.array(sp)
# the loop: f1053 -> f1 is the same camera, so the last/first frames carry no move
json.dump(dict(speed=sp.tolist(), az=az, zoom=zm), open(sys.argv[2], 'w'))
print('frames', N, 'median %.2f p90 %.2f max %.2f at f%d' % (np.median(sp), np.percentile(sp, 90), sp.max(), sp.argmax() + 1))

import json, numpy as np
from scipy.ndimage import uniform_filter1d
P = json.load(open(r"D:\3d shorts\lucas\audio\cam_path.json")); f = np.array([p["f"] for p in P])
L = np.array([p["loc"] for p in P]); D = np.array([p["d"] for p in P]); U = np.array([p["u"] for p in P]); lens = np.array([p["lens"] for p in P]); fd = np.array([p["fd"] for p in P])
dt = .25 / 30
ang = np.arccos(np.clip((D[1:] * D[:-1]).sum(1), -1, 1)); roll = np.arccos(np.clip((U[1:] * U[:-1]).sum(1), -1, 1)) * .5
dist = np.where(fd[1:] > .005, fd[1:], .5); dl = L[1:] - L[:-1]; perp = dl - (dl * D[1:]).sum(1)[:, None] * D[1:]; along = np.abs((dl * D[1:]).sum(1))
tr = np.linalg.norm(perp, axis=1) / dist + .5 * along / dist
hfov = 2 * np.arctan(18 / lens[1:]); zoom = np.abs(np.log(lens[1:] / lens[:-1]))
M = ((ang + roll + tr) / hfov + .6 * zoom) / dt            # screen widths per second
M = np.concatenate([[M[0]], M]); M = np.minimum(M, 60)
Mf = uniform_filter1d(M, 3)
fr = np.arange(1, 1063); MF = np.interp(fr, f, Mf)
json.dump(dict(f=fr.tolist(), m=MF.tolist()), open(r"D:\3d shorts\lucas\audio\cam_motion.json", "w"))
# segment into moves
th = .35; on = MF > th; segs = []; i = 0
while i < len(on):
    if on[i]:
        j = i
        while j < len(on) and on[j]: j += 1
        segs.append((fr[i], fr[j - 1], fr[i + int(np.argmax(MF[i:j]))], MF[i:j].max())); i = j
    else: i += 1
nm = {int(p["f"]): p["nm"] for p in P if p["f"] == int(p["f"])}
for a, b, p, pk in segs: print(f"{a:5d}-{b:5d} peak f{p:5d} {pk:5.2f} sw/s  {nm[a]:>10s} -> {nm[b]}")

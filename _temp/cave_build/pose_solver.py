"""Fit CAM_RIG_MASTER poses to screen targets (pinhole model identical to cv_cam rig:
camera = T + D*(-sin(yaw)cos(p), -cos(yaw)cos(p), sin(p)), looks at T, no roll; 9:16, AUTO fit -> 36 mm on the long (vertical) side).
Unknowns per pose: T.x, T.z, D, lens (T.y fixed). Prints POSES dict lines + projected checks."""
import numpy as np, math, json, sys

AR = 1080 / 1920


def cam_basis(T, yaw, pitch, D):
    y, p = math.radians(yaw), math.radians(pitch)
    d = np.array([-math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)])
    C = T + D * d; f = -d
    r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
    return C, f, r, u


def proj(P, T, yaw, pitch, D, lens):
    C, f, r, u = cam_basis(np.asarray(T, float), yaw, pitch, D)
    v = np.asarray(P, float) - C
    z = v @ f; th = 18.0 / lens
    return 0.5 + (v @ r / z) / (2 * th * AR), 0.5 - (v @ u / z) / (2 * th)


def solve(spec):
    yaw, pitch, ty = spec["yaw"], spec["pitch"], spec["ty"]
    lens_fixed = spec.get("lens")
    x = np.array([spec.get("tx0", 0.0), spec.get("tz0", 2.0), spec.get("d0", 10.0), lens_fixed or 35.0])
    def resid(x):
        T = (x[0], ty, x[1]); res = []
        for P, su, sv, w in spec["targets"]:
            u, v = proj(P, T, yaw, pitch, x[2], x[3])
            if su is not None: res.append(w * (u - su))
            if sv is not None: res.append(w * (v - sv))
        if lens_fixed: res.append(10 * (x[3] - lens_fixed) / 50)
        return np.array(res)
    for _ in range(200):                       # Gauss-Newton with numeric Jacobian + damping
        r0 = resid(x); J = np.zeros((len(r0), 4))
        for k in range(4):
            dx = np.zeros(4); dx[k] = 1e-4 * max(1, abs(x[k])); J[:, k] = (resid(x + dx) - r0) / dx[k]
        step = np.linalg.lstsq(J.T @ J + 1e-3 * np.eye(4), -J.T @ r0, rcond=None)[0]
        x = x + step
        x[2] = max(x[2], 2.0); x[3] = min(max(x[3], 18.0), 85.0)
        if np.linalg.norm(step) < 1e-7: break
    return x, resid(x)


SPECS = json.load(open(sys.argv[1]))
out = {}
for name, sp in SPECS.items():
    x, r = solve(sp)
    T = (round(x[0], 3), sp["ty"], round(x[1], 3))
    out[name] = (T, sp["yaw"], sp["pitch"], round(x[2], 3), round(x[3], 2))
    print(f'    "{name}": ({T}, {sp["yaw"]}, {sp["pitch"]}, {round(x[2], 3)}, {round(x[3], 2)}),   # max resid {np.abs(r).max():.3f}')
    for P, su, sv, w in sp["targets"]:
        u, v = proj(P, T, sp["yaw"], sp["pitch"], x[2], x[3])
        print(f"        {str(P):28s} -> ({u:.3f}, {v:.3f})  want ({su}, {sv})")
json.dump(out, open(sys.argv[2], "w"), indent=1)

# exec'd at the end of v2_midfx: (1) the plateau's far cliff becomes a wide slope (the coarse outer grid drew it as stair-steps), only in S03 and S05; (2) warm bounce on the hill face in S02
_s = open(r"D:\3d shorts\sniper\scripts\b2_world.py", encoding="utf8").read(); _g = {"np": np, "math": math, "SX": SX, "H": H}
exec(_s[_s.index("sst=lambda"):_s.index("def axis(")], _g)
_src = _s[_s.index("def hgt("):_s.index("def axis(")]; assert "sst(0,9,x-e)" in _src
_g2 = dict(_g); exec(_src.replace("sst(0,9,x-e)", "sst(0,9+.9*np.maximum(0,np.abs(y)-30),x-e)"), _g2)
_me = TER.data; _n = len(_me.vertices); _c = np.empty(_n * 3, np.float32); _me.vertices.foreach_get("co", _c); _c = _c.reshape(-1, 3); _z0 = _g["hgt"](_c[:, 0], _c[:, 1]); _dz = _g2["hgt"](_c[:, 0], _c[:, 1]) - _z0
print("MIDFX terrain match", round(float(np.abs(_c[:, 2] - _z0).max()), 3), "moved", int((np.abs(_dz) > .05).sum()), "of", _n, "max", round(float(np.abs(_dz).max()), 1), "near y<30", round(float(np.abs(_dz[np.abs(_c[:, 1]) < 30]).max()), 4))
if not _me.shape_keys: TER.shape_key_add(name="Basis", from_mix=False)
_k = TER.shape_key_add(name="SOFTCLIFF", from_mix=False); _q = _c.copy(); _q[:, 2] += _dz; _k.data.foreach_set("co", _q.ravel().astype(np.float32))
key(_me.shape_keys, 'key_blocks["SOFTCLIFF"].value', [1, 186.5, 265.5, 423.5, 525.5], [0, 1, 0, 1, 0], "CONSTANT")
_b2 = D.lights.new("BOUNCE_S02", "SUN"); _b2.color = (1, .80, .62); _b2.use_shadow = False; _b2.angle = .5; _b2.specular_factor = .25; _o2 = D.objects.new("BOUNCE_S02", _b2); col("07_Camera_Light").objects.link(_o2); _o2.rotation_mode = "QUATERNION"; _o2.rotation_quaternion = V((-.95, .10, -.16)).to_track_quat('-Z', 'Y')
key(_b2, "energy", [1, 130.5, 140, 169, 175, 186.4, 186.5], [0, 0, 2.2, 2.2, 0, 0, 0])

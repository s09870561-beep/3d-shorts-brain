# check renders for v3: blender -b veins_world.blend --python chk_v3.py -- <outdir> <pct> <spp> <frames comma list> [cand.json]
# cand.json = {"name": {"base": "<pose global>", "mod": {...pmod kwargs}} | {"pose": [t, az, el, dist, roll, lens, shy, fst]}}
import bpy, sys, os, time, json
argv = sys.argv[sys.argv.index("--") + 1:]
OUT, pct, spp, frames = argv[0], int(argv[1]), int(argv[2]), [float(x) for x in argv[3].split(",")]
cand = json.load(open(argv[4])) if len(argv) > 4 else None
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
g = {"__name__": "vbg"}
exec(open("D:/3d shorts/veins/scripts/world/bg_init.py", encoding="utf-8").read(), g)
exec(open("D:/3d shorts/veins/scripts/world/v3.py", encoding="utf-8").read(), g)
for k, v in json.loads(os.environ.get("V3_SET", "{}")).items(): g[k] = v
print("init", time.time() - t0, flush=True)
sc = bpy.context.scene; r = sc.render
r.resolution_percentage = pct; sc.eevee.taa_render_samples = spp; r.use_motion_blur = False
r.image_settings.color_management = "FOLLOW_SCENE"
for f in frames:
    g["state"](f)
    names = [None] if cand is None else list(cand)
    for nm in names:
        tag = f"{f:07.2f}".replace(".", "_")
        if nm is not None:
            c = cand[nm]
            if "pose" in c:
                t, az, el, dist, roll, lens, shy, fst = c["pose"]; p = g["pose"](tuple(t), az, el, dist, roll, lens, shy, fst, sp=c.get("sp", "W"))
            else:
                p = g["pmod"](g[c["base"]], **{k: (tuple(v) if isinstance(v, list) else v) for k, v in c.get("mod", {}).items()})
            g["apply_pose"](p); bpy.context.view_layer.update(); tag = nm + "_" + tag
        r.filepath = os.path.join(OUT, f"f_{tag}.png")
        t1 = time.time(); bpy.ops.render.render(write_still=True)
        print("frame", f, nm, round(time.time() - t1, 1), flush=True)
print("CHK DONE", round(time.time() - t0, 1))

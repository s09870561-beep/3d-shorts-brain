"""Two-phase DDS conversion of the packed glTF textures inside dam_assets.blend.
blender -b dam_assets.blend --python dds_assets.py -- dump    -> writes source files + manifest
blender -b dam_assets.blend --python dds_assets.py -- apply   -> repoints images to .dds, unpacks, saves"""
import bpy, json, os, sys
OUTD = "D:/3d shorts/assets/polyhaven/dam/model_tex"
MAN = OUTD + "/manifest.json"
mode = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUTD, exist_ok=True)
safe = lambda n: "".join(c if c.isalnum() or c in "-_." else "_" for c in n)
if mode == "dump":
    E = []
    for im in bpy.data.images:
        if im.source != 'FILE': continue
        ext = (im.file_format or "PNG").lower().replace("jpeg", "jpg")
        if ext not in ("png", "jpg"): ext = "png"
        src = f"{OUTD}/{safe(im.name)}.{ext}"
        if im.packed_file:
            open(src, "wb").write(im.packed_file.data)
        else:
            fp = bpy.path.abspath(im.filepath)
            if not os.path.exists(fp): print("MISSING", im.name, fp); continue
            src = fp
        E.append(dict(name=im.name, src=src, dst=f"{OUTD}/{safe(im.name)}.dds",
                      srgb=im.colorspace_settings.name.lower().startswith("srgb"),
                      normal="nor" in im.name.lower() and "nor" in im.name.lower()))
    json.dump(E, open(MAN, "w", encoding="utf-8"), indent=1)
    print("DUMPED", len(E))
else:
    E = {e["name"]: e for e in json.load(open(MAN, encoding="utf-8"))}
    n = 0
    for im in list(bpy.data.images):
        e = E.get(im.name)
        if not e or not os.path.exists(e["dst"]): continue
        new = bpy.data.images.load(e["dst"], check_existing=False)
        new.colorspace_settings.name = im.colorspace_settings.name
        new.alpha_mode = im.alpha_mode
        nm = im.name; im.user_remap(new); bpy.data.images.remove(im); new.name = nm
        n += 1
    print("REPOINTED", n, "packed left", sum(1 for i in bpy.data.images if i.packed_file))
    bpy.ops.wm.save_mainfile(compress=True)
    print("SAVED")

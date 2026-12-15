# Render candidate cameras (window space az/el/dist/target/roll/lens) at low res into _temp, for a contact sheet.
# set CANDS = {name: (az, el, dist, (tx,ty,tz), roll, lens)} before exec.
exec(open(r"D:\3d shorts\veins\scripts\world\common_w.py").read())
import os
OUT = "D:/3d shorts/_temp/veins_camtest/"; os.makedirs(OUT, exist_ok=True)
fr = D.objects['WIN_FRAME'].matrix_world
def W(p): return fr @ V(p)
saved = (r.resolution_percentage, sc.eevee.taa_render_samples, r.filepath)
r.resolution_percentage = 30; sc.eevee.taa_render_samples = 16
for nm, cv in CANDS.items():
    az, el, dist, t, roll, lens = cv[:6]; shy = cv[6] if len(cv) > 6 else 0.0
    tgt = W(t); e = R(el); a = R(az)
    pos = W((t[0] + dist * math.cos(e) * math.cos(a), t[1] + dist * math.cos(e) * math.sin(a), t[2] + dist * math.sin(e)))
    cam(pos, tgt, lens, 0, 8, roll=roll); D.objects['Camera'].data.shift_y = shy
    r.filepath = OUT + nm + ".png"; bpy.ops.render.render(write_still=True)
r.resolution_percentage, sc.eevee.taa_render_samples, r.filepath = saved
D.objects['Camera'].data.shift_y = 0.0
print("rendered", list(CANDS))

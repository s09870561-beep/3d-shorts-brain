src=open(r"D:\3d shorts\sniper\scripts\bench.py").read().split('r.resolution_percentage=50')[0]
exec(src)
r.resolution_percentage=50
for spp in (8,12):
    ev.taa_render_samples=spp
    for s in (60,170,600,800,1064): run(f"n{spp}_{s}",s,3)

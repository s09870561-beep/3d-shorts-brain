# blender -b dragon.blend --python render_fast.py -- <outdir> <deadline epoch> <max frames this process>
exec(open("D:/3d shorts/dragon/scripts/rlib.py").read()); a=sys.argv[sys.argv.index("--")+1:]; out,dead,mx=a[0],float(a[1]),int(a[2]); os.makedirs(out,exist_ok=True); info=json.load(open(ROOT+"dragon/scripts/frames.json")); r=sc.render; e=sc.eevee
r.use_sequencer=False; r.use_persistent_data=True; r.resolution_percentage=50; r.use_motion_blur=False; e.use_raytracing=False; e.taa_render_samples=3; e.volumetric_tile_size="8"; e.volumetric_samples=48; e.shadow_resolution_scale=.25; r.image_settings.compression=5
ext=lambda f:info[str(f)]["set"]=="EXT"; N=range(1,1192); FAST=list(range(103,152))+list(range(194,240))+list(range(333,343))+list(range(364,386))+list(range(976,984))+list(range(1028,1066))+list(range(1174,1185))
order=[f for f in N if f%2==1]+[f for f in N if f%2==0 and not ext(f)]+[f for f in FAST if f%2==0]+[f for f in N if f%2==0]
toggles=set(); [toggles.update(v["hide"]) for v in info.values()]; toggles-={"B_INNER*"}; BIN=[o for o in O if o.name.startswith("BI_")]; n=0
for f in order:
    p=f"{out}/f_{f:04d}.png"
    if os.path.exists(p) and os.path.getsize(p)>5000: continue
    if time.time()>dead or n>=mx: break
    i=info[str(f)]; useset(i["set"],i["wide"]); hs=set(i["hide"]); [setattr(O[q],"hide_render",q in hs) for q in toggles if q in O]; [setattr(o,"hide_render","B_INNER*" in hs) for o in BIN]; vol(*i["vol"]); cd.dof.use_dof=i["foc"]
    if i["blast"] is not None: O["FX_BLAST"].data.filepath=K["GAS"][int(min(len(K["GAS"])-1,max(0,round(i["blast"]))))]
    sc.frame_set(f); r.filepath=p; t=time.time(); bpy.ops.render.render(write_still=True); n+=1; print("FRAME",f,round(time.time()-t,1),flush=True)

exec(open("D:/3d shorts/dragon/scripts/rlib.py").read()); info=json.load(open(ROOT+"dragon/scripts/frames.json")); r=sc.render; r.use_sequencer=False; r.use_persistent_data=True; r.resolution_percentage=50; e=sc.eevee; OUT=ROOT+"_temp/dragon/bench/"; os.makedirs(OUT,exist_ok=True)
toggles=set(); [toggles.update(v["hide"]) for v in info.values()]; toggles-={"B_INNER*"}; BIN=[o for o in O if o.name.startswith("BI_")]; print("DEF rt",e.use_raytracing,"mbsteps",r.motion_blur_shutter,getattr(e,"motion_blur_steps",None),"shadow",e.use_shadows,"vol",e.volumetric_tile_size,e.volumetric_samples,"simp",r.use_simplify,"tris body",len(body.data.polygons))
def go(f,tag):
    i=info[str(f)]; useset(i["set"],i["wide"]); hs=set(i["hide"]); [setattr(O[n],"hide_render",n in hs) for n in toggles if n in O]; [setattr(o,"hide_render","B_INNER*" in hs) for o in BIN]; vol(*i["vol"]); cd.dof.use_dof=i["foc"]
    if i["blast"] is not None: O["FX_BLAST"].data.filepath=K["GAS"][int(min(len(K["GAS"])-1,max(0,round(i["blast"]))))]
    t=time.time(); sc.frame_set(f); a=time.time()-t; r.filepath=OUT+f"{tag}_{f:04d}.png"; t=time.time(); bpy.ops.render.render(write_still=True); print("BENCH",tag,f,"set",round(a,2),"render",round(time.time()-t,2),flush=True)
F=[40,41,990,1080]
r.use_motion_blur=False; e.use_raytracing=False; e.taa_render_samples=4; e.volumetric_tile_size="8"; e.volumetric_samples=48
[go(f,"w") for f in F[:1]]
def A(): D.collections["01_Grass"].hide_render=True
_u=useset
def useset(s,w=False): _u(s,w); A() if NG else None
NG=True; [go(f,"D_nograss") for f in F]
NG=False; e.shadow_resolution_scale=.25; [go(f,"E_shadow") for f in F]
r.image_settings.compression=0; e.taa_render_samples=2; [go(f,"G_2spp") for f in F]

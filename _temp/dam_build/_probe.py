import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_states as ST, dm_cam as CM
a = sys.argv[sys.argv.index("--") + 1:]
out, variant = a[0], a[1]
sc = bpy.context.scene
_st = os.environ.get("PSTATE", "river_valley"); ST.apply(_st, flow=1.3); CM.set_pose(_st)
sc.render.resolution_percentage = 25; sc.eevee.taa_render_samples = 4
for tok in variant.split(","):
    if tok.startswith("hide:"):
        pre = tok[5:]
        for o in sc.objects:
            if o.name.startswith(pre): o.hide_render = True
    elif tok.startswith("shadow:"): sc.eevee.shadow_pool_size = tok[7:]
    elif tok == "novol":
        if sc.world.node_tree:
            for n in sc.world.node_tree.nodes:
                if n.type == "OUTPUT_WORLD" and n.inputs["Volume"].is_linked:
                    sc.world.node_tree.links.remove(n.inputs["Volume"].links[0])
    elif tok.startswith("pct:"): sc.render.resolution_percentage = int(tok[4:])
    elif tok.startswith("spp:"): sc.eevee.taa_render_samples = int(tok[4:])
    elif tok == "nocomp": sc.render.use_compositing = False
    elif tok == "nolook": sc.view_settings.look = "None"; sc.view_settings.exposure = 0
    elif tok in ("plainworld", "skyonly"):
        nt = sc.world.node_tree; o = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
        bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs[1].default_value = 1.0
        if tok == "plainworld": bg.inputs[0].default_value = (0.5, 0.6, 0.8, 1)
        else: nt.links.new(next(n for n in nt.nodes if n.type == "TEX_SKY").outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.3
        nt.links.new(bg.outputs[0], o.inputs["Surface"])
    elif tok == "vol0":
        pv = next(n for n in sc.world.node_tree.nodes if n.bl_idname == "ShaderNodeVolumePrincipled")
        for l in list(pv.inputs["Density"].links): sc.world.node_tree.links.remove(l)
        pv.inputs["Density"].default_value = 0.0
    elif tok == "volfix":
        pv = next(n for n in sc.world.node_tree.nodes if n.bl_idname == "ShaderNodeVolumePrincipled")
        for l in list(pv.inputs["Density"].links): sc.world.node_tree.links.remove(l)
        pv.inputs["Density"].default_value = 0.0022
    elif tok.startswith("workers:"): bpy.context.preferences.system.gpu_shader_workers = int(tok[8:])
    elif tok.startswith("show:"):
        for o in sc.objects:
            if o.name.startswith(tok[5:]): o.hide_render = False
    elif tok.startswith("noalpha:"):
        m = bpy.data.materials[tok[8:]]; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        for l in list(b.inputs["Alpha"].links): m.node_tree.links.remove(l)
    elif tok.startswith("opaque:"):
        m = bpy.data.materials[tok[7:]]; m.surface_render_method = "DEFERRED"
    elif tok.startswith("noshadowalpha:"):
        bpy.data.materials[tok[14:]].use_transparent_shadow = False
    elif tok == "nort": sc.eevee.use_raytracing = False
    elif tok == "notex":
        for im in bpy.data.images: im.filepath = "//nonexistent.png"
sc.render.use_overwrite = True; sc.render.filepath = out
sc.render.image_settings.color_management = "FOLLOW_SCENE"
t = time.time(); bpy.ops.render.render(write_still=True); print("PROBE", variant, time.time() - t)

"""Run once: turn the open session into ripcurrent.blend (the old file on disk is not touched) and empty it."""
import bpy,os
P=r"D:\3d shorts\ripcurrent\ripcurrent.blend";assert not os.path.exists(P),"exists"
assert not bpy.data.is_dirty
bpy.ops.wm.save_as_mainfile(filepath=P)
for h in(bpy.app.handlers.frame_change_pre,bpy.app.handlers.frame_change_post):
    for q in list(h):
        if not getattr(q,"__module__","").startswith(("bl_ext","blender")):h.remove(q)
S=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
for m in list(S.timeline_markers):S.timeline_markers.remove(m)
if S.sequence_editor:S.sequence_editor_clear()
S.animation_data_clear();S.world=None
if getattr(S,"compositing_node_group",None):S.compositing_node_group=None
for k in list(S.keys()):
    try:del S[k]
    except Exception:pass
for _ in range(6):bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for A in("actions","materials","images","node_groups","meshes","texts","worlds","sounds","movieclips"):
    for d in list(getattr(bpy.data,A)):
        if A=="images" and d.name in("Render Result","Viewer Node"):continue
        try:getattr(bpy.data,A).remove(d)
        except Exception:pass
S.name="Ripcurrent"
for n in("01_Terrain","02_Water","03_Characters","04_Beach_Props","05_Cutaway","06_FX","07_Lights_Cam","08_Asset_Anchors"):
    S.collection.children.link(bpy.data.collections.new(n))
R=S.render;R.engine="BLENDER_EEVEE";R.resolution_x,R.resolution_y,R.resolution_percentage=1080,1920,100;R.fps=30;R.fps_base=1;S.frame_start,S.frame_end=1,1117;S.frame_set(1)
R.image_settings.media_type="IMAGE";R.image_settings.file_format="PNG";R.image_settings.color_management="FOLLOW_SCENE"
V=S.view_settings;V.view_transform="AgX";V.look="AgX - Medium High Contrast";V.exposure=0;V.gamma=1
col=bpy.data.collections["07_Lights_Cam"]
rig=bpy.data.objects.new("CAM_RIG_MASTER",None);cam=bpy.data.objects.new("CAM_Main",bpy.data.cameras.new("CAM_Main"));cam.parent=rig;col.objects.link(rig);col.objects.link(cam);S.camera=cam;cam.data.clip_end=6000;cam.data.clip_start=.02
S.sequence_editor_create();st=S.sequence_editor.strips.new_sound("VO",r"D:\3d shorts\ripcurrent\ripcurrent_vo_LOCKED.wav",1,1);S.sync_mode="AUDIO_SYNC"
import json
for b in json.load(open(r"D:\3d shorts\ripcurrent\ripcurrent_timestamps.json",encoding="utf8"))["beats"]:S.timeline_markers.new(b["id"],frame=b["frame_start"])
bpy.ops.wm.save_mainfile();print("saved",P,len(bpy.data.objects),"objects",len(bpy.data.images),"images",os.path.getsize(P)//1024,"KB")

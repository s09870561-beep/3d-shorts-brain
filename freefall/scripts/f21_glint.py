"""Hook dive (f73-101): the roof glint flared on the lap. Smaller, and on the far ridge of the roof ahead of the boots. Run after the bake."""
import bpy
g=bpy.data.objects['W_Glint']
for f,l,s in ((0,(0,0,40),420.),(72.6,(1.,29.,17.),GS if 'GS' in globals() else 120.),(101.6,(0,0,40),420.)):
    g.location=l; g.scale=(s,s,1); g.keyframe_insert('location',frame=f); g.keyframe_insert('scale',frame=f)
for layer in g.animation_data.action.layers:
    for st in layer.strips:
        for cb in st.channelbags:
            for fc in cb.fcurves:
                if fc.data_path in('location','scale'):
                    for k in fc.keyframe_points: k.interpolation='CONSTANT'

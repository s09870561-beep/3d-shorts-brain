"""Snow sniper: rifles as clean empties with anchors.
RIFLE_S = Simo's plain iron-sight Mosin (variant MNStock_Low), RIFLE_SCOPE = issued scoped rifle lying beside him
(variant MNStock_Low.002), RIFLE_E = enemy's scoped Mosin with sling (variant MNStock_Low.001).
Rifle local frame: origin at the muzzle on the bore axis, +Y forward, +Z up.
Source frame (Sketchfab pack, world, untouched): muzzle (x=0.175, y=-0.70, z=-0.142), forward -Y.
"""
import bpy, math, sys
from mathutils import Matrix, Vector
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import importlib, layout
importlib.reload(layout)

C = {c.name: c for c in bpy.data.collections}
ANCH = {   # rifle-local anchor points
    'FRONT_POST': (0, -0.012, 0.017),
    'REAR_NOTCH': (0, -0.700, 0.017),
    'L_HAND': (0, -0.43, -0.045),
    'R_GRIP': (0, -0.99, -0.075),
    'TRIGGER': (0, -0.90, -0.07),
    'CHEEK': (0.03, -1.10, -0.02),
    'EYE': (0, -1.08, 0.022),
    'BUTT': (0, -1.30, -0.07),
    'SCOPE_LENS': (0, -0.52, 0.075),   # used on scoped variants (objective end, approx.)
    'SCOPE_EYEPIECE': (0, -0.82, 0.075),
}


def world(o):
    # matrix_world of objects in the excluded 09_SRC collection is not evaluated in background
    # Blender (it reads identity): rebuild it from the parent chain
    if o.parent is None:
        return o.matrix_basis.copy()
    return world(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis


def offset(var, src_tip):
    # Rz(180) about the muzzle point: source -> rifle local (tip x/z measured per variant:
    # the scoped variants sit 0.34 m higher in the source file than the plain one)
    M0 = Vector((src_tip[0], -0.70, src_tip[1]))
    return Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation(-M0)


def build(name, variant, src_x):
    root = bpy.data.objects.get(name)
    if root is None:
        root = bpy.data.objects.new(name, None)
        C['04_Props'].objects.link(root)
        root.empty_display_type = 'SINGLE_ARROW'
        root.empty_display_size = 0.3
    for ch in list(root.children):
        bpy.data.objects.remove(ch)
    L = offset(variant, src_x)
    parent = bpy.data.objects[variant]
    for src in parent.children:
        if src.type != 'MESH':
            continue
        ob = bpy.data.objects.new(name + '_' + ('BODY' if 'Main' in src.name else 'PARTS'), src.data)
        C['04_Props'].objects.link(ob)
        ob.parent = root
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.matrix_basis = L @ world(src)
    for k, p in ANCH.items():
        a = bpy.data.objects.new(name + '_' + k, None)
        C['08_Asset_Anchors'].objects.link(a)
        a.parent = root
        a.location = OVERRIDE.get(name, {}).get(k, p)
        a.empty_display_size = 0.02
        # hide_viewport would stop evaluation (stale matrix_world): hide per view layer instead
        a.hide_viewport = False
        a.hide_render = True
        a.hide_set(True)
    return root


def src_x(variant):
    # (x centre, z centre) of the muzzle tip (last 4 cm toward source -Y)
    o = bpy.data.objects[variant + '_Main_0']
    Mw = world(o)
    vs = [Mw @ v.co for v in o.data.vertices]
    ymin = min(v.y for v in vs)
    tip = [v for v in vs if v.y < ymin + 0.04]
    return (0.5 * (min(v.x for v in tip) + max(v.x for v in tip)),
            0.5 * (min(v.z for v in tip) + max(v.z for v in tip)))


# scoped rifles: eye behind the scope eyepiece; the enemy's support hand further back
OVERRIDE = {'RIFLE_SCOPE': {'EYE': (0, -0.93, 0.078)},
            'RIFLE_E': {'EYE': (0, -0.93, 0.078), 'L_HAND': (0, -0.74, -0.06)}}


for n in [o.name for o in bpy.data.objects if o.name.startswith(('RIFLE_S_', 'RIFLE_E_', 'RIFLE_SCOPE_'))]:
    o = bpy.data.objects.get(n)
    if o and o.type == 'EMPTY' and o.parent and o.parent.name in ('RIFLE_S', 'RIFLE_E', 'RIFLE_SCOPE'):
        bpy.data.objects.remove(o)
rs = build('RIFLE_S', 'MNStock_Low', src_x('MNStock_Low'))
rsc = build('RIFLE_SCOPE', 'MNStock_Low.002', src_x('MNStock_Low.002'))
re_ = build('RIFLE_E', 'MNStock_Low.001', src_x('MNStock_Low.001'))

# Simo's rifle: fore-end on the mound crest, aimed at the enemy's spot
E = layout.ENEMY.copy()
E.z = layout.ground_z(E.x, E.y) + 0.45
crest = Vector((0.0, layout.MOUND_Y, layout.height(0.0, layout.MOUND_Y)))
muzzle = Vector((0.0, layout.MOUND_Y + 0.40, 0.0))
fwd = (E - muzzle).normalized()
# place so the fore-end underside (local y -0.40, z -0.035) touches the crest
q = fwd.to_track_quat('Y', 'Z')
Mrot = q.to_matrix().to_4x4()
under = Mrot @ Vector((0, -0.40, -0.035))
rs.matrix_world = Matrix.Translation(crest - under) @ Mrot
bpy.context.view_layer.update()
print('RIFLE_S muzzle', tuple(round(v, 3) for v in rs.matrix_world.translation),
      'eye', tuple(round(v, 3) for v in bpy.data.objects['RIFLE_S_EYE'].matrix_world.translation))
# parked rifles (placed per shot later)
# lying on its left side in the snow to his right, scope facing him and the low sun (-X), objective forward
rsc.location = (0.78, -0.05, layout.height(0.78, -0.05) + 0.035)
rsc.rotation_euler = (0, math.radians(-84), math.radians(6))
re_.location = (100, 100, -50)

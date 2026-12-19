"""Background build/check runner (the 4 GB GPU can't hold GUI + render; see project-render-stability).

blender -b snowsniper.blend --python run_bg.py -- [--pre b3_rifles.py,b8_enemy.py] [--save]
        [--render FRAMES --pct 50 --spp 16 --out DIR [--skip] [--engine E]] [--shots]
FRAMES like "1,16,54,70-76:2" (a-b:step). Renders stills through s_shots.go() (no motion blur) as fNNNN.png.
--shots loads s_load.py (the frame handler) first, which --render always does.
"""
import bpy, sys, os, time
S = r'D:/3d shorts/snowsniper/scripts/'
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(k, d=None):
    return a[a.index(k) + 1] if k in a else d


t0 = time.time()
for p in (arg('--pre', '') or '').split(','):
    if p:
        print('PRE', p, flush=True)
        exec(compile(open(S + p, encoding='utf-8').read(), S + p, 'exec'), {'__name__': '__main__'})
if '--save' in a:
    bpy.ops.wm.save_mainfile()
    print('SAVED', bpy.data.filepath, flush=True)
fr = arg('--render')
if fr or '--shots' in a:
    exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
if fr:
    F = []
    for part in fr.split(','):
        rng, _, st = part.partition(':')
        lo, _, hi = rng.partition('-')
        F += list(range(int(lo), int(hi or lo) + 1, int(st or 1)))
    sc = bpy.context.scene
    sc.render.resolution_percentage = int(arg('--pct', 50))
    sc.eevee.taa_render_samples = int(arg('--spp', 16))
    sc.render.use_motion_blur = False
    sc.render.image_settings.file_format = 'PNG'
    out = os.path.abspath(arg('--out', r'D:/3d shorts/snowsniper/_check'))
    os.makedirs(out, exist_ok=True)
    if arg('--engine'):
        sc.render.engine = arg('--engine')
    for f in F:
        t1 = time.time()
        if '--skip' in a and os.path.exists(os.path.join(out, 'f%04d.png' % f)):
            continue
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, 'f%04d.png' % f)
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, round(time.time() - t1, 1), 's', flush=True)
print('DONE', round(time.time() - t0, 1), 's', flush=True)

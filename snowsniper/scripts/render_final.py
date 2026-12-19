"""blender -b snowsniper.blend --python render_final.py -- OUT_DIR RANGE [PCT] [SPP] [TABLE]
True sub-frame motion blur: frame f is rendered K times (K from blur_table.json) at f + ((k + .5) / K - .5) * 0.5
(180-degree shutter), each sample with ceil(SPP / K) TAA samples (min 4); post.py merges fNNNN_k.png in linear light.
Sample times are clamped to the frame's own shot (never across a cut) and to 1..1053. Resumable: a finished frame leaves fNNNN.ok.
RANGE like "1-1053" or "1-200,400-500"."""
import bpy, sys, os, math, time, json

a = sys.argv[sys.argv.index('--') + 1:]
OUT, RNG = a[0], a[1]
PCT = int(a[2]) if len(a) > 2 else 100
SPP = int(a[3]) if len(a) > 3 else 24
TAB = a[4] if len(a) > 4 else r'D:/3d shorts/snowsniper/blur_table.json'
S = r'D:/3d shorts/snowsniper/scripts/'
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
K = {int(k): v for k, v in json.load(open(TAB))['K'].items()}
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = PCT
sc.render.use_motion_blur = False
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.image_settings.color_depth = '8'
sc.render.image_settings.compression = 15
os.makedirs(OUT, exist_ok=True)
F = []
for part in RNG.split(','):
    lo, _, hi = part.partition('-')
    F += list(range(int(lo), int(hi or lo) + 1))
SHUT, N = 0.5, 1053
SNOW = bpy.app.driver_namespace['snow']
FLASH_F = {233, 376, 670, 833}          # muzzle flashes + impact: shutter opens at the event
t0 = time.time()
done = 0
for i, f in enumerate(F):
    ok = os.path.join(OUT, 'f%04d.ok' % f)
    if os.path.exists(ok):
        continue
    n = K.get(f, 1)
    sc.eevee.taa_render_samples = max(4, math.ceil(SPP / n))
    # the shutter never crosses a shot change (QC 2026-12-19: samples before a cut rendered the previous shot = double
    # exposure), and flash/impact frames open the shutter AT the event so the flash peaks on its sync frame
    a0, b0 = next(((a_, b_) for a_, b_, _ in SNOW.SHOTS if a_ <= f < b_), (1, N + 1))
    lo, hi = max(f - SHUT / 2, a0, 1.0), min(f + SHUT / 2, b0 - 1e-3, float(N))
    if f in FLASH_F:
        lo = float(f)
    for k in range(n):
        t = lo + (k + 0.5) / n * (hi - lo) if n > 1 else float(f)
        fi = int(math.floor(t))
        sc.frame_set(fi, subframe=t - fi)
        sc.render.filepath = os.path.join(OUT, 'f%04d_%d.png' % (f, k))
        bpy.ops.render.render(write_still=True)
    for k in range(n, 24):
        p = os.path.join(OUT, 'f%04d_%d.png' % (f, k))
        if os.path.exists(p):
            os.remove(p)
    open(ok, 'w').write(str(n))
    done += 1
    el = time.time() - t0
    print('PROG f%d %d/%d K=%d %.1fs/frame avg, ~%.0f min left' % (f, i + 1, len(F), n, el / done,
          (len(F) - i - 1) * el / done / 60), flush=True)
print('ALLDONE', round((time.time() - t0) / 60, 1), 'min', flush=True)
open(os.path.join(OUT, 'DONE.txt'), 'w').write('done %s\n' % RNG)

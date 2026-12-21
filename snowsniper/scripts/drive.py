"""python drive.py MODE OUT FRAMES [CHUNK] -- extra args
Runs background Blender in short chunks until every frame exists (EEVEE on the 4 GB GPU segfaults in
SphereProbeModule::ensure_atlas after a few dozen renders in one process). A frame that kills Blender 3 times is
reported and skipped.
MODE preview: run_bg.py --render <chunk> --skip (output fNNNN.png); extra args e.g. --pct 25 --spp 4
MODE final  : render_final.py OUT <chunk> [PCT SPP TABLE]  (done marker fNNNN.ok)
FRAMES like 1-1053:2 or 1-1053."""
import sys, os, subprocess, time, collections, glob

# Blender 5.3 on either team PC (installed on one, portable in D:/blender on the other)
# GPU (render) PC: Blender 5.3.1 draws NO geometry on its Quadro M1200 (only the sky; default cube too), so it renders
# with 5.2.4, which matches the 5.3 frames (f1 46.9 dB, f250 40.5 dB vs the other PC's renders, 2026-12-21).
BL = next(p for p in (r'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe',
                      r'D:/blender/blender-5.2.4-windows-x64/blender.exe') if os.path.exists(p))
BLEND = r'D:/3d shorts/snowsniper/snowsniper.blend'
S = r'D:/3d shorts/snowsniper/scripts/'
a = sys.argv[1:]
extra = a[a.index('--') + 1:] if '--' in a else []
a = a[:a.index('--')] if '--' in a else a
MODE, OUT, FR = a[0], a[1], a[2]
CHUNK = int(a[3]) if len(a) > 3 else 24
F = []
for part in FR.split(','):
    rng, _, st = part.partition(':')
    lo, _, hi = rng.partition('-')
    F += list(range(int(lo), int(hi or lo) + 1, int(st or 1)))
os.makedirs(OUT, exist_ok=True)
import json, hashlib
_st = json.load(open(r'D:/3d shorts/snowsniper/overlay_state.json'))
# a repeat only means a stale render when the camera moved between the two frames (real holds render bit-identical)
CAM_MOVED = {f for f in range(2, 1054) if _st[str(f)]['cam_m'] != _st[str(f - 1)]['cam_m']}
KT = {int(k): v for k, v in json.load(open(r'D:/3d shorts/snowsniper/blur_table.json'))['K'].items()}
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
mark = (lambda f: os.path.join(OUT, 'f%04d.png' % f)) if MODE == 'preview' else (lambda f: os.path.join(OUT, 'f%04d.ok' % f))
fails = collections.Counter()
blackrun = collections.Counter()
spell = []
bad = set()
low = set()   # frames that came back black once: retried alone with SS_PRE=pre_lowshadow.py (heavy views)
t0 = time.time()
log = open(os.path.join(OUT, 'drive_log.txt'), 'a')
while True:
    todo = [f for f in F if not os.path.exists(mark(f)) and f not in bad]
    if not todo:
        break
    if todo[0] in low:
        ch, tot = [todo[0]], KT.get(todo[0], 1)
    elif MODE == 'final':                      # CHUNK = renders per process (one K=10 frame is 10 renders)
        ch, tot = [], 0
        for f in todo:
            if ch and tot + KT.get(f, 1) > CHUNK:
                break
            ch.append(f); tot += KT.get(f, 1)
    else:
        ch = todo[:CHUNK]
    spec = ','.join(str(f) for f in ch)
    if MODE == 'preview':
        cmd = [BL, '-b', BLEND, '--python', S + 'run_bg.py', '--', '--render', spec, '--skip', '--out', OUT] + extra
    else:
        cmd = [BL, '-b', BLEND, '--python', S + 'render_final.py', '--', OUT, spec] + extra
    t1 = time.time()
    # stall guard: the lessons record silent 40-105 min GPU stalls; a hung chunk is killed and retried
    tmo = (1500 + 300 * tot) if MODE == 'final' else (1500 + 120 * len(ch))
    try:
        env = dict(os.environ)
        if ch[0] in low:
            env['SS_PRE'] = 'pre_lowshadow.py'
            if MODE == 'preview' and '--pre' not in cmd:
                cmd = cmd + ['--pre', 'pre_lowshadow.py']
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='ignore', timeout=tmo, env=env)
    except subprocess.TimeoutExpired as e:
        out_ = e.stdout.decode('utf-8', 'ignore') if isinstance(e.stdout, bytes) else (e.stdout or '')
        r = subprocess.CompletedProcess(cmd, -9, out_)
        log.write('%s chunk %s: TIMEOUT after %d s, killed\n' % (time.strftime('%H:%M:%S'), ch[0], tmo)); log.flush()
        print('TIMEOUT chunk', ch[0], flush=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith(('FRAME', 'PROG', 'Error', 'ALLDONE', 'DONE', 'Traceback'))]
    # a GPU failure can also come out as silent all-black frames (one whole chunk did): treat them as not rendered
    import cv2, glob
    nblack = 0
    for f in ch:
        outs = [os.path.join(OUT, 'f%04d.png' % f)] if MODE == 'preview' else glob.glob(os.path.join(OUT, 'f%04d_*.png' % f))
        if any(os.path.exists(o) and cv2.imread(o, cv2.IMREAD_REDUCED_COLOR_4).mean() < 1.5 for o in outs):
            for o in outs + [mark(f)]:
                if os.path.exists(o):
                    os.remove(o)
            print('BLACK frame', f, 'removed', flush=True)
            nblack += 1
    # ...or as the previous image returned again for every later render (whole chunks froze on their first frame):
    # an exact repeat of the previous frame in a moving shot means a failed render -> drop it and the rest of the chunk
    prev = None
    for j, f in enumerate(ch):
        o = os.path.join(OUT, 'f%04d.png' % f) if MODE == 'preview' else os.path.join(OUT, 'f%04d_0.png' % f)
        if not os.path.exists(o):
            prev = None; continue
        im = cv2.imread(o, cv2.IMREAD_REDUCED_COLOR_4).astype('float32')
        stale_in = False
        if MODE == 'final' and KT.get(f, 1) > 1:
            hs = [md5(q) for q in sorted(glob.glob(os.path.join(OUT, 'f%04d_*.png' % f)))]
            stale_in = len(hs) != len(set(hs))
        if stale_in or (prev is not None and f in CAM_MOVED and abs(im - prev).mean() < 0.02):
            for g in ch[j:]:
                outs = [os.path.join(OUT, 'f%04d.png' % g)] if MODE == 'preview' else glob.glob(os.path.join(OUT, 'f%04d_*.png' % g))
                for q in outs + [mark(g)]:
                    if os.path.exists(q):
                        os.remove(q)
            print('FROZEN from frame', f, '- removed the rest of the chunk', flush=True)
            break
        prev = im
    done_now = [f for f in ch if os.path.exists(mark(f))]
    msg = '%s chunk %d-%d: %d/%d done in %.0fs, rc %s; %d left' % (time.strftime('%H:%M:%S'), ch[0], ch[-1], len(done_now),
                                                                len(ch), time.time() - t1, r.returncode, len(todo) - len(done_now))
    print(msg, flush=True)
    log.write(msg + '\n')
    log.flush()
    if nblack and ch[0] not in low and not os.path.exists(mark(ch[0])):
        # 2026-12-21: the "10 h black spell" f239-261 was a run of heavy views ("Shadow buffer full" -> black), each
        # fine with half-res shadows (no visible change next to full-res neighbours): retry alone with pre_lowshadow first
        low.add(ch[0])
        log.write('black %d -> retry alone with pre_lowshadow\n' % ch[0]); log.flush()
        continue
    if nblack == len(ch):
        # the GPU driver can stay in a bad state for minutes (every render black, even in a new process):
        # that is not the frame's fault, so wait it out instead of counting a crash
        blackrun[ch[0]] += 1
        spell.append(ch[0])
        # 2026-12-20: f71-77 were all skipped in one GPU spell (each rendered fine alone 30 min later). Black runs on
        # DIFFERENT frames in a row = the GPU, not the frame: wait 10 min and never count them towards a skip
        if len(set(spell[-4:])) >= 2:
            for g in set(spell[-4:]):
                blackrun[g] = 0
            log.write('GPU black spell (frames %s): cool-down 600 s\n' % sorted(set(spell[-4:]))); log.flush()
            time.sleep(600)
            continue
        log.write('all-black chunk: GPU cool-down 90 s\n'); log.flush()
        if blackrun[ch[0]] >= 3:     # the same chunk black 3x: a view too heavy for this mode, not a bad GPU spell
            bad.add(ch[0])
            log.write('skip %d after 3 all-black runs (heavy view: render it with pre_lowshadow, CHUNK 1)\n' % ch[0]); log.flush()
        time.sleep(90)
        continue
    spell.clear()
    if len(done_now) < len(ch):
        first = next(f for f in ch if not os.path.exists(mark(f)))
        fails[first] += 1
        if fails[first] >= 3:
            bad.add(first)
            print('SKIP frame', first, 'after 3 crashes', flush=True)
            log.write('SKIP %d\n' % first)
        if 'Traceback' in r.stdout:
            print('\n'.join(r.stdout.splitlines()[-25:]), flush=True)
dups = collections.defaultdict(list)
for q in glob.glob(os.path.join(OUT, 'f*.png')):
    dups[md5(q)].append(os.path.basename(q))
bad_dup = []
for h, fl in dups.items():
    if len(fl) > 1:
        fr = sorted({int(x[1:5]) for x in fl})
        if len(fr) == 1 or any(g in CAM_MOVED for g in fr[1:]):
            bad_dup.append(fl)
print('DUPLICATE CHECK:', 'clean' if not bad_dup else bad_dup[:40], flush=True)
log.write('DUPLICATE CHECK: %s\n' % ('clean' if not bad_dup else bad_dup))
print('DRIVE DONE in %.1f min; skipped %s' % ((time.time() - t0) / 60, sorted(bad)), flush=True)
log.write('DRIVE DONE skipped %s\n' % sorted(bad))

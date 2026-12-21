"""Pack everything the snow sniper render needs into ONE zip, for moving to the render PC.

Run on the PC that built the reel (after `git pull`):
    python "D:\\3d shorts\\_tools\\pack_snowsniper.py"
or double-click this file.

It does not change the original .blend: it saves a PACKED COPY (all textures inside),
then zips that copy + assets\\snowsniper\\ + the snow sniper .wav files into
    <project>\\_transfer\\snowsniper_transfer.zip
_transfer is shared with the render PC by Syncthing, so the zip arrives there by itself.
"""
import glob, os, subprocess, sys, zipfile, json, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the project folder
BLEND = os.path.join(ROOT, 'snowsniper', 'snowsniper.blend')
OUTD = os.path.join(ROOT, '_transfer')
STAGE = os.path.join(ROOT, '_temp', 'snowsniper_pack')  # outside _transfer, so Syncthing only sees the finished zip
ZIP = os.path.join(OUTD, 'snowsniper_transfer.zip')
PART = os.path.join(STAGE, 'snowsniper_transfer.zip.part')


def find_blender():
    c = sorted(glob.glob(r'C:/Program Files/Blender Foundation/*/blender.exe')) or \
        sorted(glob.glob(r'D:/blender/*/blender.exe'))
    if not c:
        sys.exit('Blender not found. Edit find_blender() with your blender.exe path.')
    return c[-1]


def main():
    if not os.path.exists(BLEND):
        sys.exit('Not found: ' + BLEND)
    os.makedirs(STAGE, exist_ok=True)
    os.makedirs(OUTD, exist_ok=True)
    packed = os.path.join(STAGE, 'snowsniper.blend')
    report = os.path.join(STAGE, 'pack_report.json')
    expr = (
        "import bpy, json, os\n"
        "missing=[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]\n"
        "failed=[]\n"
        "try:\n bpy.ops.file.pack_all()\n"
        "except Exception:\n"
        " for coll in (bpy.data.images, bpy.data.sounds, bpy.data.fonts, bpy.data.volumes):\n"
        "  for it in coll:\n"
        "   if getattr(it,'packed_file',None) or not getattr(it,'filepath',''): continue\n"
        "   try: it.pack()\n"
        "   except Exception as e: failed.append(it.filepath)\n"
        "libs=[bpy.path.abspath(l.filepath) for l in bpy.data.libraries]\n"
        "json.dump({'missing_before_pack':missing,'not_packed':failed,'linked_libraries':libs,'blender':bpy.app.version_string,'file_version':'.'.join(map(str,bpy.data.version))}, open(r'%s','w'), indent=1)\n"
        "bpy.ops.wm.save_as_mainfile(filepath=r'%s', copy=True, compress=True)\n"
    ) % (report, packed)
    bl = find_blender()
    print('Blender:', bl)
    print('Packing a copy of the scene (the original is not changed)...')
    r = subprocess.run([bl, '-b', BLEND, '--python-expr', expr], capture_output=True, text=True, errors='ignore')
    if not os.path.exists(packed):
        print(r.stdout[-3000:], r.stderr[-2000:])
        sys.exit('Packing failed, see the output above.')
    rep = json.load(open(report))

    files = [(packed, 'snowsniper/snowsniper.blend'), (report, 'snowsniper/pack_report.json')]
    for p in glob.glob(os.path.join(ROOT, 'assets', 'snowsniper', '**', '*'), recursive=True):
        if os.path.isfile(p):
            files.append((p, os.path.relpath(p, ROOT)))
    for pat in ('snowsniper/*.wav', 'snowsniper/vo_takes/**/*.wav', 'snowsniper/audio/**/*.wav'):
        for p in glob.glob(os.path.join(ROOT, pat), recursive=True):
            files.append((p, os.path.relpath(p, ROOT)))
    # linked .blend libraries inside the project travel too (same relative path)
    for lib in rep['linked_libraries']:
        lib = os.path.normpath(lib)
        if os.path.isfile(lib) and lib.lower().startswith(ROOT.lower()):
            files.append((lib, os.path.relpath(lib, ROOT)))
        elif lib:
            print('WARNING: linked library outside the project, copy it by hand:', lib)

    seen, n, size = set(), 0, 0
    print('Zipping', len(files), 'files...')
    with zipfile.ZipFile(PART, 'w', zipfile.ZIP_STORED, allowZip64=True) as z:
        for src, arc in files:
            arc = arc.replace('\\', '/')
            if arc in seen:
                continue
            seen.add(arc)
            z.write(src, arc)
            n += 1
            size += os.path.getsize(src)
    os.replace(PART, ZIP)  # appears in _transfer only when complete
    print('\nDONE: %s\n%d files, %.2f GB' % (ZIP, n, size / 1e9))
    if rep.get('not_packed'):
        print('WARNING: could not pack (file missing), the render PC will lack these:', *rep['not_packed'], sep='\n  ')
    if rep['missing_before_pack']:
        print('WARNING: these textures were already missing on this PC:', *rep['missing_before_pack'], sep='\n  ')
    print('\nNext: Syncthing sends it to the render PC by itself (watch the 3d shorts transfer folder at http://127.0.0.1:8384).')
    if os.name == 'nt':
        os.startfile(OUTD)
    time.sleep(2)
    input('\nPress Enter to close.')


if __name__ == '__main__':
    main()

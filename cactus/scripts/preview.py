# Quick 9:16 preview stills (30% res, 12 spp) + contact sheet. exec in the cactus namespace after anim.py.
import os, time, subprocess
PREV = "D:/3d shorts/_temp/cactus_prev/"

def prev(frames, pct=30, spp=12, sheet="sheet.jpg", cols=11):
    os.makedirs(PREV, exist_ok=True)
    for f_ in os.listdir(PREV):
        if f_.startswith("f") and f_.endswith(".png"): os.remove(PREV + f_)
    r_ = sc.render; keep = (r_.resolution_percentage, sc.eevee.taa_render_samples, r_.filepath)
    r_.resolution_percentage = pct; sc.eevee.taa_render_samples = spp
    t0 = time.time()
    try:
        for f_ in frames:
            sc.frame_set(f_); r_.filepath = PREV + "f%03d.png" % f_
            bpy.ops.render.render(write_still=True)
    finally:
        r_.resolution_percentage, r_.filepath = keep[0], keep[2]; sc.eevee.taa_render_samples = keep[1]
    code = ("import cv2,glob,numpy as np\n"
            "fs=sorted(glob.glob(r'%s'+'f*.png'));ims=[]\n"
            "for f in fs:\n im=cv2.imread(f);cv2.putText(im,f[-7:-4],(8,28),cv2.FONT_HERSHEY_SIMPLEX,.9,(255,255,255),2);ims.append(im)\n"
            "w=%d;rows=[np.hstack(ims[i:i+w]+[np.zeros_like(ims[0])]*(w-len(ims[i:i+w]))) for i in range(0,len(ims),w)]\n"
            "cv2.imwrite(r'%s',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])\n") % (PREV, cols, PREV + sheet)
    subprocess.run(["python", "-c", code], check=True)
    return round(time.time() - t0, 1)

PB = "D:/3d shorts/_temp/cactus_pb/"

def pb_range(a, b, pct=30, spp=10):
    """Playblast chunk: frames a..b (inclusive) -> PB/NNNN.png; skips frames already written."""
    os.makedirs(PB, exist_ok=True)
    r_ = sc.render; keep = (r_.resolution_percentage, sc.eevee.taa_render_samples, r_.filepath)
    r_.resolution_percentage = pct; sc.eevee.taa_render_samples = spp
    t0 = time.time(); n = 0
    try:
        for f_ in range(a, b + 1):
            fp = PB + "%04d.png" % f_
            if os.path.exists(fp): continue
            sc.frame_set(f_); r_.filepath = fp
            bpy.ops.render.render(write_still=True); n += 1
    finally:
        r_.resolution_percentage, r_.filepath = keep[0], keep[2]; sc.eevee.taa_render_samples = keep[1]
    return n, round(time.time() - t0, 1)

print("preview loaded")

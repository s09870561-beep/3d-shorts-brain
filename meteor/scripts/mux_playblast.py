# burn HUD clock, pops and one-word captions into the playblast frames and mux the locked VO
#   python mux_playblast.py <frames dir> <out.mp4>
import sys, os, json, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
src, dst = sys.argv[1], sys.argv[2]; R = r"D:\3d shorts\meteor"
W, H = 540, 960; tmp = src + "_hud"; os.makedirs(tmp, exist_ok=True)
import glob
font = sorted(glob.glob(r"D:\3d shorts\assets\fonts\montserrat\**\*.ttf", recursive=True)); fp = next((f for f in font if 'ExtraBold' in f and 'Italic' not in f), next((f for f in font if 'Bold' in f and 'Italic' not in f), font[0]))
F = lambda s: ImageFont.truetype(fp, s)
words = json.load(open(R + r"\meteor_v3_timestamps.json", encoding='utf-8'))['words']
YEL, WHT, RED = (255, 212, 40), (255, 255, 255), (255, 60, 48)
POPS = [(158, 189, '20×', 92), (470, 505, '44', 110), (818, 850, '258', 100), (979, 997, '0 HURT', 78), (1013, 1060, 'CHELYABINSK', 52), (1035, 1060, '2013', 52)]
STAND = [(131, 189, 'rock: stand-in'), (536, 597, 'teacher: stand-in'), (895, 936, 'teacher: stand-in')]
# dramatised countdown: (frame, seconds left)
CK = [(87, 180), (447, 121), (448, 120), (535, 62), (536, 60), (635, 11), (636, 10), (679, 0)]
def clock(f):
    if f >= 1075: return '3:00', YEL if f < 1081 else WHT
    if not 87 <= f <= 684: return None
    for (a, va), (b, vb) in zip(CK, CK[1:]):
        if a <= f <= b: s = va + (vb - va) * (f - a) / (b - a); break
    else: s = 0
    s = int(s + .999); return f"{s // 60}:{s % 60:02d}", RED if f >= 636 else WHT
def txt(d, x, y, t, f, c, sw=3): d.text((x, y), t, font=f, fill=c, anchor='mm', stroke_width=sw, stroke_fill=(0, 0, 0))
INT = [(1, 123), (448, 709), (854, 1013), (1061, 1143)]       # unlit interiors: lift for legibility, preview only
for f in range(1, 1144):
    p = f"{src}/f{f:04d}.jpg"
    if not os.path.exists(p): continue
    im = Image.open(p).convert('RGB')
    if any(a <= f <= b for a, b in INT): im = im.point([min(255, int(255 * (i / 255) ** 0.72)) for i in range(256)] * 3)
    d = ImageDraw.Draw(im); c = clock(f)
    if c: s = 62 + (max(0, 6 - (f - 87)) * 7 if 87 <= f < 93 else 0); txt(d, W / 2, H * .20, c[0], F(s), c[1], 4)
    for a, b, t, s in POPS:
        if a <= f <= b: txt(d, W / 2, H * (.36 if t != 'CHELYABINSK' else .30), t, F(int(s * (1 + .25 * max(0, 4 - (f - a)) / 4))), YEL, 5)
    if 762 <= f <= 809: txt(d, W / 2, H * .36, f"{int(1491 * min(1, (f - 762) / 35)):,}", F(96), YEL, 5)
    w = [x for x in words if x['frame_start'] <= f]
    if w:
        w = w[-1]; nx = words[w['i'] + 1]['frame_start'] if w['i'] + 1 < len(words) else w['frame_end'] + 6
        if f < min(nx, w['frame_end'] + 10): txt(d, W / 2, H * .52, w['word'].strip(), F(46), WHT, 4)
    d.text((8, H - 22), f"{f:04d}", font=F(13), fill=(200, 200, 200))
    for a, b, t in STAND:
        if a <= f <= b: d.text((W - 8, H - 22), t, font=F(13), fill=(255, 170, 90), anchor='ra')
    im.save(f"{tmp}/f{f:04d}.jpg", quality=92)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-start_number', '1', '-i', f"{tmp}/f%04d.jpg", '-i', R + r"\meteor_vo_v3_LOCKED.wav",
                '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', dst], check=True); print('ok', dst)

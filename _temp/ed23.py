d=r'D:\3d shorts\freefall\scripts\\'
def ed(n,*P):
    s=open(d+n,encoding='utf-8').read()
    for a,b in P: assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
    open(d+n,'w',encoding='utf-8').write(s)
ed('f12_shots.py',("PL=(4,5); YL=0","PL=(-35,5); YL=0"),("('Y',6+30*curl)","('Y',6+23*curl)"),("1.055+.022*curl","1.055+.040*curl"),("('R',1.058)","('R',1.066)"))
ed('f15_render.py',("def rs_start(frames,out,w=540,h=960,samples=20):","FAST=[(28,36),(64,73),(102,104),(128,141),(486,490),(1083,1095)]\ndef steps(f): return 8 if 917<=f<=949 else 6 if any(a<=f<=b for a,b in FAST) else 1\ndef rs_start(frames,out,w=540,h=960,samples=20,ext='jpg'):"),
("r.image_settings.file_format='JPEG'; r.image_settings.quality=93;","r.image_settings.file_format='JPEG' if ext=='jpg' else 'PNG'; r.image_settings.color_mode='RGB'; r.image_settings.quality=93; r.image_settings.compression=40;"),
("f'{out}/f{f:04d}.jpg')],out=out","f'{out}/f{f:04d}.{ext}')],out=out"),("8 if 917<=f<=949 else 1; sc.frame_set(f); r.filepath=f'{out}/tmp.jpg'","steps(f); sc.frame_set(f); r.filepath=f'{out}/tmp.{ext}'"),("os.replace(f'{out}/tmp.jpg',f'{out}/f{f:04d}.jpg')","os.replace(f'{out}/tmp.{ext}',f'{out}/f{f:04d}.{ext}')"))

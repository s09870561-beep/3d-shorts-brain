# sup3.py <outdir> <percent> <samples> [frame list] : keeps a fresh Blender rendering until every frame exists; restarts on crash or a 420 s hang
import subprocess,time,os,sys,glob,ctypes
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # keep the PC awake while this runs (ends with the script)
OUT,PCT,SPP=sys.argv[1:4]; LST=sys.argv[4:5]; os.makedirs(OUT,exist_ok=True); log=open(OUT.rstrip("/")+".log","a"); cnt=lambda:len(glob.glob(OUT+"/[fx]_*.png")); want=[int(x) for x in open(LST[0]).read().split()] if LST else range(1,1192); XS=[f"x_{f:04d}_{b if f<J else a}" for J,(a,b,n) in {145:("A","M",3),203:("M","B",3),963:("B","T",2),1047:("W","N",3)}.items() for f in range(J-n,J+n) if f in want]; left=lambda:sum(not os.path.exists(f"{OUT}/{q}.png") for q in [f"f_{f:04d}" for f in want]+XS); bad=0
while left() and bad<6:
    print("== start, left",left(),time.strftime("%H:%M:%S"),file=log,flush=True); c0=last=cnt(); t=time.time()
    p=subprocess.Popen(["D:/blender/blender-5.2.4-windows-x64/blender.exe","-b","--factory-startup","D:/3d shorts/dragon/dragon_v3_rig.blend","--python","D:/3d shorts/dragon/scripts/v3/render3.py","--",OUT,PCT,SPP,"300"]+LST,stdout=log,stderr=subprocess.STDOUT)
    while p.poll() is None:
        time.sleep(3); c=cnt()
        if c!=last: last=c; t=time.time()
        if time.time()-t>420: print("== hang, restarting",file=log,flush=True); p.kill(); p.wait()
    bad=bad+1 if cnt()==c0 else 0
print("FINISHED left",left(),time.strftime("%H:%M:%S"),file=log,flush=True); print("FINISHED left",left())

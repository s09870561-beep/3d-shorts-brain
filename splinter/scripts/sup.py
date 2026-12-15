# sup.py <outdir> <percent> <samples> [frame list] : keeps a fresh Blender rendering until every frame exists; restarts on crash or a 240 s hang
import subprocess,time,os,sys,glob,ctypes
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
OUT,PCT,SPP=sys.argv[1:4]; LST=sys.argv[4:5]; os.makedirs(OUT,exist_ok=True); log=open(OUT.rstrip("/")+".log","a"); want=[int(x) for x in open(LST[0]).read().split()] if LST else range(1,1079)
cnt=lambda:len(glob.glob(OUT+"/f_*.png")); left=lambda:(lambda h:sum(f not in h for f in want))({int(os.path.basename(p)[2:6]) for p in glob.glob(OUT+"/f_*.png")}); bad=0; last_run=False
while bad<5:
    c0=last=cnt(); t=time.time(); p=subprocess.Popen(["D:/blender/blender-5.2.4-windows-x64/blender.exe","-b","--factory-startup","--python","D:/3d shorts/splinter/scripts/render.py","--",OUT,PCT,SPP,"400"]+LST,stdout=log,stderr=subprocess.STDOUT)
    while p.poll() is None:
        time.sleep(2); c=cnt()
        if c!=last: last=c; t=time.time()
        if time.time()-t>240: print("== hang",file=log,flush=True); p.kill(); p.wait()
    if cnt()==c0:
        if left()==0: break
        bad+=1
    else: bad=0
print("FINISHED left",left(),time.strftime("%H:%M:%S"))

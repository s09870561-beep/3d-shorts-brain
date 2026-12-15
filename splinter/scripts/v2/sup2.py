# sup2.py <outdir> <pct> <spp> <groups> : runs one Blender per group at the same time, restarts on crash or a 200 s hang, until every frame exists
import subprocess,time,os,sys,glob,threading,ctypes
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001); OUT,PCT,SPP,GRS=sys.argv[1:5]; os.makedirs(OUT,exist_ok=True); RG=dict(A=list(range(1,194))+list(range(702,956))+list(range(1063,1079)),C=list(range(194,702)),D=list(range(956,1063)))
def left(g): return sum(not os.path.exists(f"{OUT}/f_{f:04d}.png") for f in RG[g])
def run(g):
    bad=0; log=open(f"{OUT.rstrip('/')}_{g}.log","a")
    while left(g) and bad<4:
        l0=last=left(g); t=time.time(); p=subprocess.Popen(["D:/blender/blender-5.2.4-windows-x64/blender.exe","-b","--factory-startup","--python","D:/3d shorts/splinter/scripts/v2/render2.py","--",OUT,PCT,SPP,g],stdout=log,stderr=subprocess.STDOUT)
        while p.poll() is None:
            time.sleep(2); l=left(g)
            if l!=last: last=l; t=time.time()
            if time.time()-t>200: p.kill(); p.wait()
        bad=bad+1 if left(g)==l0 else 0
    print(g,"left",left(g),time.strftime("%H:%M:%S"),flush=True)
T=[threading.Thread(target=run,args=(g,)) for g in GRS]; [t.start() for t in T]; [t.join() for t in T]; print("FINISHED")

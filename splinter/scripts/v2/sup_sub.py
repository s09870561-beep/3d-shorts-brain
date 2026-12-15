# sup_sub.py <outdir> <plan.json> : runs the true motion blur renders, restarts on crash or a 200 s hang. C from both ends, A then D
import subprocess,time,os,sys,threading,ctypes,json
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001); OUT,PLAN=sys.argv[1:3]; os.makedirs(OUT,exist_ok=True); P=json.load(open(PLAN)); gr=lambda f:"C" if 194<=f<=701 else "D" if 956<=f<=1062 else "A"; N={g:[(int(f),K) for f,(K,_) in P.items() if gr(int(f))==g] for g in "ACD"}; subs=lambda f,K:[f"{OUT}/s_{f:04d}_{K:02d}_{i:02d}.png" for i in range(K)]; import merge_sub
def left(g): return sum(0 if os.path.exists(f"{OUT}/f_{f:04d}.png") else sum(not os.path.exists(x) for x in subs(f,K)) for f,K in N[g])
def merger():
    """as soon as all moments of a frame exist, merge them and free the space"""
    while 1:
        todo=[(f,K) for g in N for f,K in N[g] if not os.path.exists(f"{OUT}/f_{f:04d}.png")]
        if not todo: return
        r=[(f,K) for f,K in todo if all(os.path.exists(x) for x in subs(f,K))]
        for f,K in r:
            time.sleep(.5)
            try: merge_sub.job((subs(f,K),f"{OUT}/f_{f:04d}.png"))
            except Exception as e: print("merge",f,e,flush=True); time.sleep(3)
        if not r:
            if not any(t.is_alive() for t in T): print("not merged",todo); return
            time.sleep(3)
def run(gs,rev):
    for g in gs:
        bad=0; log=open(f"{OUT}_{g}{len(rev)}.log","a")
        while left(g) and bad<4:
            l0=last=left(g); t=time.time(); p=subprocess.Popen(["D:/blender/blender-5.2.4-windows-x64/blender.exe","-b","--factory-startup","--python","D:/3d shorts/splinter/scripts/v2/render_sub.py","--",OUT,g,PLAN,*rev],stdout=log,stderr=subprocess.STDOUT)
            while p.poll() is None:
                time.sleep(2); l=left(g)
                if l!=last: last=l; t=time.time()
                if time.time()-t>200 or not l: p.kill(); p.wait()
            bad=bad+1 if left(g)==l0 else 0
        print(g,rev,"left",left(g),time.strftime("%H:%M:%S"),flush=True)
T=[threading.Thread(target=run,args=a) for a in(("C",[]),("C",["rev"]),("AD",[]))]; [t.start() for t in T]; merger(); [t.join() for t in T]; print("FINISHED",{g:left(g) for g in N})

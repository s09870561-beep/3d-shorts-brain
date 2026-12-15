# persistent background Blender: runs job files dropped as job_*.py, writes job_*.log
import bpy,os,time,glob,traceback,sys,io,contextlib
W="D:/3d shorts/_temp/dragon/st/"; G={"__name__":"job"}; t0=time.time(); last=time.time()
exec(open("D:/3d shorts/dragon/scripts/v2/base2.py").read(),G); print("READY",flush=True); open(W+"ready","w").write("1")
while time.time()-last<5400 and not os.path.exists(W+"stop"):
    for p in sorted(glob.glob(W+"job_*.py")):
        s=io.StringIO(); t=time.time()
        try:
            with contextlib.redirect_stdout(s): exec(compile(open(p).read(),p,"exec"),G)
        except Exception: s.write(traceback.format_exc())
        os.replace(p,p[:-3]+".done"); open(p[:-3]+".log","w").write(s.getvalue()+f"\nJOB {time.time()-t:.1f}s\n"); last=time.time()
    time.sleep(.4)

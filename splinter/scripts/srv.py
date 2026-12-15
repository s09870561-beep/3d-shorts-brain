# persistent background Blender: runs job files dropped as job_*.py in _temp/splinter/st, writes job_*.log
import bpy,os,time,glob,traceback,io,contextlib
W="D:/3d shorts/_temp/splinter/st/"; SCR="D:/3d shorts/splinter/scripts/"; G={"__name__":"job"}; last=time.time()
def load(*names):
    for n in names: exec(compile(open(SCR+n+".py").read(),n,"exec"),G)
G["load"]=load; open(W+"ready","w").write("1")
while time.time()-last<7200 and not os.path.exists(W+"stop"):
    for p in sorted(glob.glob(W+"job_*.py")):
        s=io.StringIO(); t=time.time()
        try:
            with contextlib.redirect_stdout(s): exec(compile(open(p).read(),p,"exec"),G)
        except Exception: s.write(traceback.format_exc())
        os.replace(p,p[:-3]+".done"); open(p[:-3]+".tmp","w").write(s.getvalue()+f"\nJOB {time.time()-t:.1f}s\n"); os.replace(p[:-3]+".tmp",p[:-3]+".log"); last=time.time()
    time.sleep(.3)

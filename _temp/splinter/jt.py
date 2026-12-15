load("common","set_a","set_b","set_c","set_d","anim")
import os,shutil
d=TMP+"t1"; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
for f in (1,20,34,42,50,60,86,95,104,110,122,150,176,184,192,196,206,220,236,254): t=time.time(); render_frame(f,f"{d}/f_{f:04d}",28,8); print(f,round(time.time()-t,1),end=" ")

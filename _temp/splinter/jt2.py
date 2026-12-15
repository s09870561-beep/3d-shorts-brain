import os,shutil
d=TMP+"t2"; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
for f in FL_: t=time.time(); render_frame(f,f"{d}/f_{f:04d}",28,8); print(f,round(time.time()-t,1),end=" ")


import subprocess
def sheet(frs,name,w=405,h=720):
    t=time.time()
    for f in frs: show(f); snap(f't{f:04d}.jpg',w,h,False)

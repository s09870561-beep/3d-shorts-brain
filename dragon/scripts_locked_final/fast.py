# supervisor: restarts my own Blender on crash, kills it when no frame appears for 75 s, stops at the deadline
import subprocess,time,os,sys,glob
OUT="D:/3d shorts/_temp/dragon/fast1"; os.makedirs(OUT,exist_ok=True); dead=float(sys.argv[1]); log=open("D:/3d shorts/_temp/dragon/fast.log","a"); cnt=lambda:len(glob.glob(OUT+"/f_*.png"))
while time.time()<dead and cnt()<1191:
    print("== start",cnt(),time.strftime("%H:%M:%S"),file=log,flush=True); p=subprocess.Popen(["D:/blender/blender-5.2.4-windows-x64/blender.exe","-b","--factory-startup","D:/3d shorts/dragon/dragon.blend","--python","D:/3d shorts/dragon/scripts/render_fast.py","--",OUT,str(dead),"400"],stdout=log,stderr=subprocess.STDOUT); last=cnt(); t=time.time()
    while p.poll() is None:
        time.sleep(3); c=cnt()
        if c!=last: last=c; t=time.time()
        if time.time()-t>75: print("== hang, restarting",file=log,flush=True); p.kill(); p.wait()
print("FINISHED",cnt(),time.strftime("%H:%M:%S"),file=log,flush=True); print("FINISHED",cnt(),time.strftime("%H:%M:%S"))

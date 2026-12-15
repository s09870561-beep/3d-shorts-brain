import json, numpy as np, soundfile as sf, scipy.signal as ss, subprocess
SR=48000; R=json.load(open(r"D:\3d shorts\_temp\g5d\music_edit_report.json"))
y,_=sf.read(r"D:\3d shorts\dam\audio\sfx_real\music_score.wav")
raw=subprocess.run([r"D:\ffmpeg\bin\ffmpeg.exe","-v","error","-i",r"D:\3d shorts\dam\audio\sfx_real\music_raw.mp3","-ar","48000","-ac","2","-f","f32le","-"],capture_output=True).stdout
x=np.frombuffer(raw,"<f4").reshape(-1,2).astype(float)*10**(R["gain_db"]/20)
print("len",len(y),"=%.4f s"%(len(y)/SR),"peak %.2f dBFS at %.3f s"%(20*np.log10(np.abs(y).max()),np.argmax(np.abs(y).max(1))/SR))
hp=lambda z: ss.sosfilt(ss.butter(4,5000,"high",fs=SR,output="sos"),z.mean(1))
Hy,Hx=hp(y),hp(x); dy=np.abs(np.diff(y.mean(1))); dx=np.abs(np.diff(x.mean(1)))
w=int(0.002*SR)
def hfwin(H,i): return np.array([np.sqrt((H[i+k:i+k+w]**2).mean()) for k in range(-int(.1*SR),int(.1*SR),w)])
def rms(z,i,a,b): return 20*np.log10(np.sqrt((z[i+int(a*SR):i+int(b*SR)]**2).mean())+1e-9)
J=[(j["out_s"],j["to_src"]) for j in R["joints"]]+[(R["events"]["washout_reentry"]["s"],None)]
for o,s in J:
    i=int(round(o*SR)); hy=hfwin(Hy,i); core=hy[45:55].max(); ctx=np.median(hy)
    line="joint %6.3f s (f%6.1f): HF max in +-10ms / median = %+5.1f dB, max |dy| %.4f (file p99.99 %.4f)"%(o,o*30+1,20*np.log10(core/ctx),dy[i-480:i+480].max(),np.percentile(dy,99.99))
    if s is not None:
        k=int(round(s*SR)); hx=hfwin(Hx,k)
        line+=" | source same downbeat HF %+5.1f dB"%(20*np.log10(hx[45:55].max()/np.median(hx)))
        line+=" | env out/src [-150,-70]ms %.1f/%.1f  [-68,-8] %.1f/%.1f  [0,150] %.1f/%.1f"%(rms(y,i,-.15,-.07),rms(x,k,-.15,-.07),rms(y,i,-.068,-.008),rms(x,k,-.068,-.008),rms(y,i,0,.15),rms(x,k,0,.15))
    print(line)
# continuity: 10 ms short-term level jumps anywhere outside the planned f444 drop
L=20*np.log10(np.sqrt(np.convolve((y**2).mean(1),np.ones(480)/480,"same")[::480])+1e-9)
dj=np.abs(np.diff(L)); t=np.arange(len(dj))*0.01
m=(L[:-1]>-50)&(L[1:]>-50)&~((t>14.3)&(t<14.85))
print("largest 10ms level steps (non-drop):",[(round(t[k],2),round(dj[k],1)) for k in np.argsort(np.where(m,dj,0))[-6:][::-1]])
xs=20*np.log10(np.sqrt(np.convolve((x**2).mean(1),np.ones(480)/480,"same")[::480])+1e-9); dxs=np.abs(np.diff(xs)); ms=(xs[:-1]>-50)&(xs[1:]>-50)
print("source reference: p99.9 of 10ms steps %.1f dB, max %.1f dB"%(np.percentile(dxs[ms],99.9),dxs[ms].max()))

# contact sheet: waveform dB envelope + spectrogram + mono check per file.  python inspect_sfx.py out.png f1 f2 ...
import sys,subprocess,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fs=sys.argv[2:]; SR=32000; fig,ax=plt.subplots(len(fs),1,figsize=(17,1.75*len(fs)))
for a,p in zip(np.atleast_1d(ax),fs):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE).stdout,np.float32).reshape(-1,2)
    c=np.corrcoef(x[:,0],x[:,1])[0,1] if x.std()>0 else 0; m=x.mean(1); d=len(m)/SR; m=m[:int(60*SR)]
    a.specgram(m+1e-9,NFFT=1024,Fs=SR,noverlap=512,cmap='magma',vmin=-130,vmax=-40); a.set_ylim(0,12000); n=int(.01*SR); e=np.abs(m[:len(m)//n*n]).reshape(-1,n).max(1); b=a.twinx(); b.plot(np.arange(len(e))*.01,20*np.log10(e+1e-5),c='cyan',lw=.6); b.set_ylim(-70,0); a.set_xlim(0,len(m)/SR)
    a.set_title(f"{p.split('/')[-1]}  {d:.1f}s corr {c:.2f} peak {20*np.log10(np.abs(x).max()+1e-9):.0f}",fontsize=8,pad=2); a.set_xticks(np.arange(0,len(m)/SR,max(.1 if d<3 else .5 if d<15 else 2,1e-3))); a.tick_params(labelsize=6)
plt.tight_layout(h_pad=.3); plt.savefig(sys.argv[1],dpi=75)

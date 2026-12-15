import numpy as np,subprocess,glob
from scipy.signal import butter,sosfilt
from scipy.ndimage import uniform_filter1d
SR=22050
for p in ['leberch-suspense-mystery-375354','leberch-motions-to-dark-mystery-611753','leberch-darkness-mystery-355606','paulyudin-discovery-162491','The_Sunken_Path']:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'assets/derinkuyu/audio/{p}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE).stdout,np.float32)
    n=512; F=np.abs(np.lib.stride_tricks.sliding_window_view(x,1024)[::n]*np.hanning(1024)); 
    S=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,1024)[::n]*np.hanning(1024),axis=1)); L=np.log1p(S*10); fl=np.maximum(0,np.diff(L,axis=0)).sum(1); fl=fl-uniform_filter1d(fl,40); fl=np.maximum(fl,0)
    ac=np.correlate(fl,fl,'full')[len(fl)-1:]; fr=SR/n; lag=np.arange(len(ac))/fr; m=(lag>.3)&(lag<4.5); idx=np.where(m)[0]; pk=[i for i in idx if ac[i]==ac[max(0,i-5):i+6].max()]; pk=sorted(pk,key=lambda i:-ac[i])[:7]
    e=20*np.log10(np.sqrt(uniform_filter1d(x**2,SR*4)[SR*2::SR*4])+1e-6)
    print(p,round(len(x)/SR),'s lags',[(round(lag[i],3),round(ac[i]/ac[0],2)) for i in pk]); print('   4s dB',' '.join(f'{v:.0f}' for v in e))

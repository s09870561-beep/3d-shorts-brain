import subprocess, numpy as np, sys
SR=48000
def load(n):
    raw=subprocess.run(["ffmpeg","-v","error","-i",rf"D:\3d shorts\elevator\vo\{n}.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32)
for n in ["hook","main","ending"]:
    a=load(n); hop=SR//100; fr=a[:len(a)//hop*hop].reshape(-1,hop); db=20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)
    sil=db<-45; gaps=[]; i=0
    while i<len(sil):
        if sil[i]:
            j=i
            while j<len(sil) and sil[j]: j+=1
            if j-i>=15: gaps.append((i/100,(j-i)/100))
            i=j
        else: i+=1
    print(n, round(len(a)/SR,2), [(s,d) for s,d in gaps])

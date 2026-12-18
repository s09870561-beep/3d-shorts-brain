python beesting/audio/mix_beesting_v3.py beesting/audio/v3/mix_$1.wav beesting/audio/v3/stems 2>&1 | tail -12; python _temp/bs_sd/measure.py beesting/audio/v3/mix_$1.wav | tail -14; python _temp/bs_sd/audit.py
python - $1 <<'P'
import soundfile as sf,numpy as np,sys
from scipy.ndimage import uniform_filter1d
d="beesting/audio/v3/stems/";x=sum(sf.read(d+k+".wav")[0] for k in("fx","whoosh","hero","bee","clock","space","amb"));sf.write("_temp/bs_sd/sfx.wav",x,48000)
m=sf.read(f"beesting/audio/v3/mix_{sys.argv[1]}.wav")[0];r=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);print("seam: last/first 100 ms dB",round(r(m[-4800:]),1),round(r(m[:4800]),1),"step",float(abs(m[-1]-m[0]).max()))
e=np.sqrt(uniform_filter1d((x**2).mean(1),240)+1e-12)
for f in(5,41,362,458,515,677,749,811,851,882,929,962,996,1021):
    c=int((f-1)/30*48000);a=c-3200;w=e[a:c+4800];print(f"f{f} {((a+int(w.argmax()))/48000-(f-1)/30)*30:+.1f}",end=" fr; ")
print()
P

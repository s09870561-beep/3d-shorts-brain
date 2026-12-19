import subprocess, numpy as np, json, os, sys
D = 'assets/snowsniper/sfx/'; SR = 48000
J = json.load(open(D + 'sources.json', encoding='utf8'))
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
for i in J:
    x = rd(D + i + '.mp3'); n = len(x) / SR
    e = np.sqrt(np.convolve((x**2).mean(1), np.ones(480)/480, 'same'))
    pk = e.argmax() / SR
    c = np.corrcoef(x[:,0], x[:,1])[0,1] if x[:,0].std() > 0 else 1
    spec = np.abs(np.fft.rfft(x[:min(len(x), SR*8),0])); fq = np.fft.rfftfreq(min(len(x), SR*8), 1/SR)
    cen = (spec*fq).sum()/spec.sum()
    tempo = ''
    if n > 15:
        env = e[::480]; env = env - env.mean(); ac = np.correlate(env[:6000], env[:6000], 'full')[len(env[:6000])-1:]
        lags = np.arange(len(ac)) / 100.0; m = (lags > 0.33) & (lags < 1.5); bpm = 60 / lags[m][ac[m].argmax()]
        tempo = 'bpm~%.0f' % bpm
    print('%7s %6.2fs peak@%5.2fs  pkdB %5.1f  corr %+.2f  cen %5.0fHz %s | %s' % (i, n, pk, 20*np.log10(e.max()+1e-9), c, cen, tempo, J[i]['title'][:40]))

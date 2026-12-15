import json,re,numpy as np,soundfile as sf,stable_whisper,sys
sys.stdout.reconfigure(encoding='utf-8')
T=' '.join(open(r'D:/3d shorts/sniper/vo_draft_v2.txt',encoding='utf-8').read().split()).replace('2017','twenty seventeen')
m=stable_whisper.load_model('medium',device='cpu',download_root=r'D:\3d shorts\_temp\whisper_models')
out={}
for n in ('tight','full'):
    r=m.align(n+'.wav',T,language='en',verbose=None);out[n]=[dict(word=w.word.strip(),start=w.start,end=w.end,prob=w.probability) for w in r.all_words()]
json.dump(out,open('align.json','w'),indent=0)
meta=json.load(open('tight_meta.json'))
# raw->tight mapping cross-check: both aligned independently
def mp(t): return t-sum(c for a,b,c,c0 in meta['edits'] if t>c0)
d=np.array([w['start']-mp(v['start']) for w,v in zip(out['tight'],out['full'])]);print('words',len(out['tight']),len(T.split()),'| align disagreement tight vs mapped full: median',np.median(abs(d)).round(3),'max',abs(d).max().round(3))
for w,v,e in zip(out['tight'],out['full'],d):
    if abs(e)>.04:print('  ',w['word'],round(w['start'],2),round(e,3))
x,sr=sf.read('tight.wav');cum=0;print('edit joins (level +-10 ms, max sample step)')
for a,b,c,c0 in meta['edits']:
    t=c0-cum;cum+=c;s=x[int((t-.012)*sr):int((t+.012)*sr)];print(f'{t:.2f}s {20*np.log10(np.sqrt((s**2).mean())+1e-9):.0f}dB step {abs(np.diff(s)).max():.1e}',end=' | ')
print();print('head ms dB',[round(20*np.log10(np.sqrt((x[i*480:(i+1)*480]**2).mean())+1e-9)) for i in range(8)],'peak',abs(x).max(),'frames',len(x)/1600)

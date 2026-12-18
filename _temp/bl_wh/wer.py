import whisper,json,re,sys,subprocess,numpy as np
ref=[w['word'] if isinstance(w,dict) else w[0] for w in json.load(open('blister/blister_timestamps.json'))['words']] if isinstance(json.load(open('blister/blister_timestamps.json')),dict) else None
norm=lambda t:re.sub(r"[^a-z0-9' ]"," ",t.lower().replace('-',' ')).split()
R=norm(' '.join(ref));m=whisper.load_model('small')
def wer(a,b):
    d=np.arange(len(b)+1)
    for i,x in enumerate(a,1):
        p=d.copy();d[0]=i
        for j,y in enumerate(b,1): d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(x!=y))
    return d[-1]/len(a)
for f in sys.argv[1:]:
    ph=f.replace('.wav','_phone.wav');subprocess.run(['ffmpeg','-y','-v','error','-i',f,'-af','pan=mono|c0=.5*c0+.5*c1,highpass=300,lowpass=7000',ph],check=True)
    for x in (f,ph): t=m.transcribe(x,language='en',fp16=False)['text'];print(x.split('/')[-1],f'WER {100*wer(R,norm(t)):.1f}%')

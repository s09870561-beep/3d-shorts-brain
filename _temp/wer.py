import whisper,json,re,difflib,subprocess,torch
torch.set_num_threads(3); m=whisper.load_model('small',device='cpu',download_root='_temp/whisper_models')
W=[w['word'] for w in json.load(open('freefall/freefall_timestamps.json',encoding='utf-8'))['words']]; n=lambda s:re.sub(r"[^a-z' ]",' ',s.lower().replace('-',' ')).split()
ref=n(' '.join(W))
for name,src,af in (('vo','freefall/freefall_vo_LOCKED.wav','anull'),('mix','freefall/audio/freefall_mix_v1.wav','anull'),('phone','freefall/audio/freefall_mix_v1.wav','pan=mono|c0=.5*c0+.5*c1,highpass=f=300:p=2,lowpass=f=7000')):
    subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-af',af,'-ar','16000','-ac','1','_temp/w.wav']); t=m.transcribe('_temp/w.wav',language='en',fp16=False,temperature=0)['text']; h=n(t)
    print(name,[(' '.join(ref[a:b]),' '.join(h[c:d])) for k,a,b,c,d in difflib.SequenceMatcher(None,ref,h).get_opcodes() if k!='equal'])

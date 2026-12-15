import json,math,re,numpy as np,soundfile as sf,sys
sys.stdout.reconfigure(encoding='utf-8')
A=json.load(open('align.json'));M=json.load(open('tight_meta.json'));W=A['tight'];V=A['full']
R=[w for s in json.load(open('tight_whisper.json',encoding='utf-8'))['segments'] for w in s['words']]
# split year token in the free transcription
R2=[]
for w in R:
    if re.sub(r'\W','',w['word'])=='2017':
        m=(w['start']+w['end'])/2;R2+=[dict(start=w['start'],end=m,word='twenty'),dict(start=m,end=w['end'],word='seventeen')]
    elif re.sub(r'\W','',w['word'])=='200':
        m=(w['start']+w['end'])/2;R2+=[dict(start=w['start'],end=m,word='two'),dict(start=m,end=w['end'],word='hundred')]
    else:R2.append(w)
print(len(W),len(V),len(R2));assert len(W)==len(V)==len(R2)
out=[dict(word=w['word'],start=max(0,r['start']-.04),end=r['end']-.04) for w,r in zip(W,R2)]
K="""This .025 bullet .27 hits .56 nine 1.13 seconds 1.43 do 2.59 one 2.86 tiny 3.21 thing 3.62 fired 4.46 two 5.22 miles 5.50 faster 6.22 than 6.67 sound 6.86 hear 7.80 nothing 8.00 rifle 9.00 never 9.53 aimed 9.85 aimed 11.12 empty 11.54 sky 11.80 higher 12.50 great 13.10 pyramid 13.43 gravity 14.37 drag 14.91 bullet 15.44 down 15.68 two 16.33 hundred 16.55 meters 16.92 seconds 18.02 gentle 19.19 breeze 19.63 shoves 19.96 ten 20.46 sideways 20.97 seconds 22.30 earth 23.14 itself 23.40 is 24.00 turning 24.20 another 25.60 meter 25.90 to 26.71 miss 26.93 in 28.455 twenty 28.57 seventeen 28.80 a 29.62 canadian 29.71 sniper 30.16 in 30.49 target 31.33 from 31.67 this 32.00 far 32.25 away 32.50 second 33.45 planet 37.43 solve 39.98 you 40.32 take 41.34 one 41.58 step 41.82 misses 42.78 finally 44.25 hear 44.80 shot 45.10 the 45.93 sniper 46.01 already 46.83 fired 47.18 again 47.50""".split()
nm=lambda s:re.sub(r'\W','',s).lower();c=0
for kw,t in zip(K[::2],K[1::2]):
    t=float(t);k=min((i for i in range(len(out)) if nm(out[i]['word'])==kw.lower()),key=lambda i:abs(out[i]['start']-t));assert abs(out[k]['start']-t)<.5 and k>=c,(kw,t,out[k]);c=k
    out[k]['start']=t
    if k: out[k-1]['end']=min(out[k-1]['end'],t) if out[k-1]['end']<t-.12 else t
x,sr=sf.read('tight.wav');h=240;n=len(x)//h;db=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9);q=db<-42
P=[];i=0
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]:j+=1
        if (j-i)*.005>=.11:P.append((i*.005,j*.005))
        i=j
    else:i+=1
used=0
for a,b in P:
    if b>n*.005-.02: out[-1]['end']=a;continue
    k=min(range(1,len(out)),key=lambda k:abs(out[k]['start']-b)+abs(out[k-1]['end']-a));d=abs(out[k]['start']-b)
    assert d<.3,(a,b,out[k]);out[k-1]['end']=a;out[k]['start']=b;used+=1;print(f"{a:.2f}-{b:.2f} {out[k-1]['word']}|{out[k]['word']}",end='  ')
print(chr(10)+'snapped',used,'of',len(P)-1)
for k in range(len(out)-1):
    out[k]['end']=min(out[k]['end'],out[k+1]['start'])
    assert out[k]['start']<out[k]['end'],(k,out[k])
    if not .05<=out[k]['end']-out[k]['start']<=.9:print('odd len',out[k])
fr=lambda t:int(math.floor(t*30+1e-9))+1;N=M['N'];key=[re.sub(r'\W','',w['word']).lower() for w in out]
B=[('B01','Threat: bullet, nine seconds, one tiny thing','this bullet hits'),('B02','Two miles away, faster than sound','it was fired'),('B03','Aimed at empty sky / Great Pyramid','but the rifle'),('B04','Gravity drop 200+ m','because gravity'),('B05','SIX seconds: wind 10 m','six seconds'),('B06','FOUR seconds: Earth turns, 1 m','four seconds'),('B07','Impossible? Iraq 2017','impossible'),('B08','ONE second: solved x3','one second'),('B09','Nobody can solve YOU (quiet)','but nobody'),('B10','One step, it misses','you take one'),('B11','You hear the shot','then you finally'),('B12','Already fired again (loop)','and the sniper')]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(out);fs=1 if z==0 else fr(out[i]['start']);fe=fr(out[j]['start'])-1 if j<len(out) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(out[j-1]['end']),text=' '.join(w['word'] for w in out[i:j])));print(f"{b[0]} f{fs}-{fe} ({(fe-fs+1)/30:.2f}s) {beats[-1]['text']}")
D=dict(audio=r'D:\3d shorts\sniper\sniper_vo_LOCKED.wav',fps=30,frame_rule='frame = floor(t*30)+1',N=N,duration_s=M['duration_s'],speech_end_s=M['speech_end_s'],speech_end_frame=fr(M['speech_end_s']),loudness=dict(I_LUFS=M['I'],TP_dBTP=M['TP'],LRA_LU=M['LRA']),tempo=1.0,word_count=len(out),
 words=[dict(i=k,word=w['word'],start=round(w['start'],3),end=round(w['end'],3),frame_start=fr(w['start']),frame_end=fr(w['end'])) for k,w in enumerate(out)],beats=beats,silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P if b-a>=.15])
json.dump(D,open('stamps.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)

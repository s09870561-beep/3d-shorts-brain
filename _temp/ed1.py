p='scripts/overlay_final.py'; s=open(p,encoding='utf-8').read()
s=s.replace("H*cy(f),tx","H*capy(f),tx").replace("def cy(f): return CY","def capy(f): return CY")
a=s.index("out=[]; cur=[]\n"); b=s.index("        open(B+r\"\\freefall_captions.srt\"")
s=s[:a]+'''out=[]; sent=[[]]
        for w in words:
            sent[-1].append(w)
            if w['word'][-1]=='.': sent.append([])
        for S_ in [x for x in sent if x]:
            tot=' '.join(x['word'] for x in S_); n=-(-len(tot)//34); parts=[S_]
            if n>1:                                # split into n even lines, commas preferred
                import itertools
                best=min(itertools.combinations(range(1,len(S_)),n-1),key=lambda c:sum((len(' '.join(x['word'] for x in S_[i:j]))-len(tot)/n)**2-(60 if j<len(S_) and S_[j-1]['word'][-1]==',' else 0) for i,j in zip((0,)+c,c+(len(S_),))))
                parts=[S_[i:j] for i,j in zip((0,)+best,best+(len(S_),))]
            for q in parts: i=words.index(q[-1]); nx=words[i+1]['frame_start'] if i+1<len(words) else N; out.append((q[0]['frame_start'],min(q[-1]['frame_end']+8,nx),' '.join(x['word'] for x in q)))
'''+s[b:]
open(p,'w',encoding='utf-8').write(s)

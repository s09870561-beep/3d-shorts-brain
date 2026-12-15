import sys,re,json,subprocess,urllib.request,concurrent.futures as cf
R=[l.rstrip('\n').split('\t') for l in open(sys.argv[1],encoding='utf8',errors='replace')]
uni={x[0]:'uniform' for x in R[200::len(R)//110]}
pat=r'stitch|scar\b|scars\b|wound|blister|scurvy|vitamin|splinter|pirate|sailor|\bheal|skin|bruise'
body=[x[0] for x in R if re.search(pat,x[2],re.I)]
print(len(R),'body matches',len(body))
for i in body[::max(1,len(body)//60)]: uni.setdefault(i,'body')
def go(i):
    try:
        p=subprocess.run([sys.executable,'-m','yt_dlp','--js-runtimes','node','--no-warnings','--skip-download','-J','https://www.youtube.com/shorts/'+i],capture_output=True,timeout=90)
        d=json.loads(p.stdout); txt=''
        for k in('en','en-orig'):
            f=(d.get('subtitles') or {}).get(k) or (d.get('automatic_captions') or {}).get(k)
            if f:
                u=[q['url'] for q in f if q['ext']=='json3']
                if u:
                    try:
                        s=json.loads(urllib.request.urlopen(u[0],timeout=30).read())
                        txt=' '.join(''.join(g['utf8'] for g in e.get('segs',[])) for e in s['events']); txt=' '.join(txt.split())
                    except Exception as e: txt='ERR '+str(e)[:40]
                break
        return dict(id=i,src=uni[i],views=d.get('view_count'),date=d.get('upload_date'),dur=d.get('duration'),title=d['title'],text=txt)
    except Exception as e: return dict(id=i,src=uni[i],err=str(e)[:80])
out=[]
with cf.ThreadPoolExecutor(5) as ex:
    for r in ex.map(go,list(uni)): out.append(r)
json.dump(out,open(sys.argv[2],'w',encoding='utf8'))
print(len(out),'errors',sum('err' in r for r in out),'notext',sum(not r.get('text') for r in out))

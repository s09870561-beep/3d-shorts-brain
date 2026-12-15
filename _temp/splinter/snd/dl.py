import re,subprocess,sys,time,os,html,json
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36"; O="D:/3d shorts/assets/splinter/sfx/"
def get(u): return subprocess.run(["curl","-s","-L","-m","40","-A",UA,u],capture_output=True).stdout.decode("utf-8","ignore")
R=json.load(open(O+"sources.json")) if os.path.exists(O+"sources.json") else {}
for i in sys.argv[1:]:
    if i in R: continue
    s=get(f"https://freesound.org/s/{i}/"); lic=set(re.findall(r'creativecommons\.org/(publicdomain/zero|licenses/[a-z\-]+)/',s)); m=re.search(r'(https://cdn\.freesound\.org/previews/\d+/'+i+r'_\d+)-[lh]q\.mp3',s); t=html.unescape((re.search(r"<title>(.*?)</title>",s,re.S) or [0,"?"])[1]).strip(); time.sleep(1)
    if lic!={"publicdomain/zero"} or not m: print("SKIP",i,lic,t[:60]); continue
    f=O+f"fs_{i}.mp3"; subprocess.run(["curl","-s","-L","-m","90","-A",UA,m.group(1)+"-hq.mp3","-o",f]); R[i]=dict(title=t,url=f"https://freesound.org/s/{i}/",licence="CC0 1.0 (checked on the sound's page 2026-12-08)"); print("ok",i,os.path.getsize(f),t[:70])
json.dump(R,open(O+"sources.json","w"),indent=1)

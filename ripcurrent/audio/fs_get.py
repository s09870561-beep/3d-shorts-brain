import urllib.request,re,json,os,html,sys
O="D:/3d shorts/assets/ripcurrent/sfx/"; J=O+"sources.json"; D=json.load(open(J,encoding='utf8')) if os.path.exists(J) else {}
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read()
for a in sys.argv[1:]:
    i,u=a.split('_')
    try:
        fin=urllib.request.urlopen(urllib.request.Request(f"https://freesound.org/s/{i}/",headers={"User-Agent":"Mozilla/5.0"}),timeout=60); h=fin.read().decode('utf8','ignore')
        lic=re.findall(r'creativecommons\.org/(publicdomain/zero|licenses/[a-z-]+)',h); t=html.unescape(re.search(r'<title>(.*?)</title>',h,re.S).group(1)).strip()
        if not lic or any('zero' not in x for x in lic): print(i,'REJECT licence',set(lic),t); continue
        p=O+f"fs_{i}.mp3"
        if not os.path.exists(p): open(p,'wb').write(g(f"https://cdn.freesound.org/previews/{int(i)//1000}/{i}_{u}-hq.mp3"))
        D[i]=dict(title=t,url=f"https://freesound.org/s/{i}/",licence="CC0 1.0 (checked on the sound's page 2026-12-16)"); print(i,'ok',os.path.getsize(p)//1024,'KB',t)
    except Exception as e: print(i,'ERR',e)
json.dump(D,open(J,'w',encoding='utf8'),indent=1,ensure_ascii=False)

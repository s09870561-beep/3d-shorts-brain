import sys,re,html,urllib.request,json,os
D='assets/snowsniper/sfx/';J=D+'sources.json';S=json.load(open(J,encoding='utf8')) if os.path.exists(J) else {}
G=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60)
for i in sys.argv[1:]:
    try:
        h=G('https://freesound.org/s/%s/'%i).read().decode('utf8','ignore');lic=re.search(r'creativecommons\.org/(publicdomain/zero|licenses/[\w-]+)',h);m=re.search(r'data-mp3="([^"]+)"',h);t=html.unescape(re.search(r'data-title="([^"]*)"',h).group(1));au=re.search(r'/people/([^/"]+)/sounds/%s'%i,h)
        L=lic.group(1) if lic else '?'
        if 'zero' not in L: print(i,'NOT CC0',L);continue
        u=m.group(1).replace('-lq.mp3','-hq.mp3');open(D+i+'.mp3','wb').write(G(u).read());S[i]=dict(title=t,author=au.group(1) if au else '?',licence='CC0',page='https://freesound.org/s/%s/'%i);print(i,t,'|',S[i]['author'],os.path.getsize(D+i+'.mp3')//1024,'KB')
    except Exception as e: print(i,'ERR',e)
json.dump(S,open(J,'w',encoding='utf8'),indent=1,ensure_ascii=False)

import sys,re,html,urllib.parse,urllib.request,time
for q in sys.argv[1:]:
    u='https://freesound.org/search/?q='+urllib.parse.quote(q)+'&f='+urllib.parse.quote('license:"Creative Commons 0"')+'&s='+urllib.parse.quote('Downloads (most first)')
    try: h=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode('utf8','ignore')
    except Exception as e: print(q,e);continue
    print('==',q)
    for m in re.finditer(r'<div[^>]*class="bw-player"[^>]*>|<div[^>]*data-sound-id="\d+"[^>]*>',h):
        d=dict(re.findall(r'data-([\w-]+)="([^"]*)"',m.group(0)))
        if 'mp3' in d: print(d.get('sound-id'),html.unescape(d.get('title','')),d.get('duration','')[:6],'|',d['mp3'].split('/')[-1])
    time.sleep(1)

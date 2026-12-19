import urllib.request,urllib.parse,re,sys,html
for q in sys.argv[1:]:
    u="https://freesound.org/search/?q="+urllib.parse.quote(q)+"&f="+urllib.parse.quote('license:"Creative Commons 0"')+"&s="+urllib.parse.quote("Rating (highest first)")
    try: h=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=40).read().decode('utf8','ignore')
    except Exception as e: print(q,'ERR',e); continue
    print('##',q)
    for m in re.finditer(r'<div[^>]*class="bw-player[^"]*"[^>]*>|<div[^>]*data-sound-id="[^>]*>',h):
        t=m.group(0); g=lambda k:(re.search(k+r'="([^"]*)"',t) or [0,''])[1]
        if g('data-mp3'): print('  ',g('data-sound-id'),html.unescape(g('data-title'))[:70],g('data-duration')[:6],g('data-mp3').split('/')[-1], 'dl',g('data-num-downloads'))

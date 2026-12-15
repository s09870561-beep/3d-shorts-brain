import re,html,subprocess,sys,time,os
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36"
def get(u): return subprocess.run(["curl","-s","-L","-m","30","-A",UA,u],capture_output=True).stdout.decode("utf-8","ignore")
for q in sys.argv[1:]:
    s=get("https://freesound.org/search/?q="+q.replace(" ","+")+"&f=license%3A%22Creative+Commons+0%22&s=Rating+highest+first"); print("==",q); seen=set()
    for m in re.finditer(r'data-sound-id="(\d+)"(.*?)>',s,re.S):
        i=m.group(1)
        if i in seen: continue
        seen.add(i); a=m.group(2); g=lambda k:(re.search(k+r'="([^"]*)"',a) or [0,""])[1]; print(" ",i,html.unescape(g("data-title"))[:60],g("data-duration")[:5])
        if len(seen)>=9: break
    time.sleep(1)

import sys,re,html,subprocess,urllib.parse
for q in sys.argv[1:]:
    u="https://freesound.org/search/?"+urllib.parse.urlencode({"q":q,"f":'license:"Creative Commons 0"',"s":"Rating (highest first)" if 0 else "Automatic by relevance"})
    s=subprocess.run(["curl","-sL","-A","Mozilla/5.0",u],stdout=subprocess.PIPE).stdout.decode("utf8","ignore")
    blocks=re.split(r'class="bw-player"',s)[1:]
    print("##",q,len(blocks),len(s))
    for b in blocks[:15]:
        g=lambda k:(re.search(k+r'="([^"]*)"',b) or [None,""])[1]
        print("  ",g("data-sound-id"),html.unescape(g("data-title"))[:70],"|",g("data-duration")[:5],"s |dl",g("data-num-downloads"),"|",g("data-mp3"))

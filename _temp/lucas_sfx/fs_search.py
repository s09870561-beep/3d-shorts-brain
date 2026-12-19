import urllib.request, urllib.parse, re, html, sys
q = sys.argv[1]
u = "https://freesound.org/search/?" + urllib.parse.urlencode({"q": q, "f": 'license:"Creative Commons 0"', "s": "Downloads"})
h = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode("utf8", "ignore")
seen = set()
for m in re.finditer(r'previews/\d+/(\d+)_(\d+)-lq\.mp3', h):
    i, us = m.groups()
    if i in seen: continue
    seen.add(i)
    t = re.search(r'href="/people/[^/]+/sounds/%s/"[^>]*>(.*?)</a>' % i, h, re.S)
    d = re.search(r'data-duration="([\d.]+)"[^>]*?%s' % i, h)
    print(f"{i}_{us}", html.unescape(t.group(1)).strip()[:70] if t else "")
    if len(seen) >= 8: break

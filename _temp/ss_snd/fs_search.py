import sys, re, html, urllib.request, urllib.parse
G = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf8', 'ignore')
for q in sys.argv[1:]:
    u = 'https://freesound.org/search/?q=%s&f=license:%%22Creative+Commons+0%%22&s=Downloads+(most+first)' % urllib.parse.quote_plus(q)
    h = G(u)
    ids = re.findall(r'data-sound-id="(\d+)"', h)
    seen = []
    for i in ids:
        if i in seen: continue
        seen.append(i)
    out = []
    for i in seen[:10]:
        m = re.search(r'/sounds/%s/"[^>]*>([^<]{2,80})<' % i, h)
        d = re.search(r'data-sound-id="%s".{0,3000}?(\d+:\d\d(?:\.\d+)?)' % i, h, re.S)
        out.append('%s %s %s' % (i, html.unescape(m.group(1)).strip() if m else '?', d.group(1) if d else ''))
    print('##', q); print('\n'.join(out))

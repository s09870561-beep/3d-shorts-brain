import json, re, sys
sys_ = __import__("sys"); sys_.stdout.reconfigure(encoding="utf-8")
for fn in sys.argv[1:]:
    s=open(fn,encoding='utf-8',errors='ignore').read()
    m=re.search(r'var ytInitialData = (\{.*?\});</script>', s)
    if not m: print(fn,"no data"); continue
    d=json.loads(m.group(1))
    out=[]
    def walk(o):
        if isinstance(o,dict):
            if 'shortsLockupViewModel' in o:
                v=o['shortsLockupViewModel']; ov=v.get('overlayMetadata',{})
                out.append((ov.get('primaryText',{}).get('content'), ov.get('secondaryText',{}).get('content')))
            if 'videoRenderer' in o:
                v=o['videoRenderer']
                out.append((''.join(r.get('text','') for r in v.get('title',{}).get('runs',[])), v.get('viewCountText',{}).get('simpleText')))
            for x in o.values(): walk(x)
        elif isinstance(o,list):
            for x in o: walk(x)
    walk(d)
    hdr=re.findall(r'"(\d[\d.,]*[KM]? subscribers)"',s)[:1]
    desc=re.findall(r'"description":"([^"]{20,400})"',s)[:1]
    print("==",fn,hdr,desc)
    for t in out: print(t)

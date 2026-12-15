import json,sys,re
for f in sys.argv[1:]:
    A=json.load(open(f))["alignment"];c=A["characters"];s=A["character_start_times_seconds"];e=A["character_end_times_seconds"]
    t="".join(c);print(f, "end %.2f"%e[-1])
    # gaps between words longer than .12s
    out=[]
    for m in re.finditer(r"[.,?]\s+",t):
        i=m.start();j=m.end()
        if j<len(s): out.append((t[max(0,i-14):i+1].replace("\n"," "),round(s[j]-e[i],2)))
    print("  ",out)

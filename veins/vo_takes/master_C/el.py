import json,re
M=json.load(open("v2_meta.json"));al=json.load(open("../natural_v2/v2script_lawrence_s75_seed27.json"))["alignment"]
t="".join(al["characters"]);st=al["character_start_times_seconds"];T=open("../../vo_clean_v2.txt",encoding="utf8").read().split()
p=t.index("]")+1 if "]" in t else 0;o=[]
for w in T:
    i=t.index(w,p);p=i+len(w);s=st[i];o.append(dict(w=w,s=round(s-.035-sum(d for a,b,d,c in M["edits"] if s>(a+b)/2),3)))
json.dump(o,open("v2_eleven.json","w"));print(len(o)," ".join(f"{i}:{w['w']}@{w['s']}" for i,w in enumerate(o)))

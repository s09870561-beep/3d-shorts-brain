import json,re
M=json.load(open("m1_meta.json"));al=json.load(open("../natural/lawrence_talk_s75_seed11.json"))["alignment"]
t="".join(al["characters"]);st=al["character_start_times_seconds"];T=open("../../vo_clean.txt",encoding="utf8").read().split()
p=t.index("]")+1 if "]" in t else 0;o=[]
for w in T:
    i=t.index(w,p);p=i+len(w);s=st[i];o.append(dict(w=w,s=round(s-.04-sum(d for a,b,d,c in M["edits"] if s>(a+b)/2),3)))
json.dump(o,open("m1_eleven.json","w"));print(len(o)," ".join(f"{i}:{w['w']}@{w['s']}" for i,w in enumerate(o)))

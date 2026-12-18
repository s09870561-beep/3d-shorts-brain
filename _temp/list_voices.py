import sys,json,urllib.request
sys.path.insert(0,r"D:\3d shorts\_temp\dam_build")
import gen_sfx_elevenlabs as G
K=''.join(G.api_key().split())
def get(u):
    return json.loads(urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io/v1/"+u,headers={"xi-api-key":K}),timeout=60).read())
try:
    s=get("user/subscription");print("tier",s.get("tier"),"used",s.get("character_count"),"of",s.get("character_limit"))
except Exception as e:print("sub",type(e).__name__,getattr(e,"code",""))
for v in get("voices")["voices"]:
    l=v.get("labels") or {}
    if l.get("gender")!="female":print(v["voice_id"],v["category"],"|",v["name"],"|",l.get("age"),l.get("accent"),l.get("descriptive") or l.get("description"),l.get("use_case"))

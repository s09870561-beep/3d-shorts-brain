import sys, json, urllib.request, urllib.error
sys.path.insert(0, r"D:\3d shorts\_temp\dam_build")
import gen_sfx_elevenlabs as G
def get(p):
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io"+p, headers={"xi-api-key":G.api_key()}), timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {"ERR":e.code,"m":e.read()[:300].decode("utf8","replace")}
s=get("/v1/user/subscription"); print({k:s.get(k) for k in ("tier","status","character_count","character_limit","ERR","m")})
m=get("/v1/models")
if isinstance(m,list):
    for x in m: print(x["model_id"],"|",x["name"],"| tts",x.get("can_do_text_to_speech"),"| style",x.get("can_use_style"),"|",x.get("model_rates"))
else: print(m)
v=get("/v1/voices/ktkP7Nsj67dw2zcplQYt"); print({k:v.get(k) for k in ("name","category","settings","high_quality_base_model_ids","ERR","m")})

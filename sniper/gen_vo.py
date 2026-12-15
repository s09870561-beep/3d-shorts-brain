"""python gen_vo.py <take> <stability> <seed> [textfile]  -> vo_takes/lawrence_v4_<take>.mp3 (never overwrites)"""
import sys, os, json, urllib.request, urllib.error
sys.path.insert(0, r"D:\3d shorts\_temp\dam_build")
import gen_sfx_elevenlabs as G
H = os.path.dirname(os.path.abspath(__file__))
take, stab, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
txt = open(os.path.join(H, sys.argv[4] if len(sys.argv) > 4 else "vo_tts_v4.txt"), encoding="utf8").read().strip()
dst = os.path.join(H, "vo_takes", f"lawrence_v4_{take}.mp3")
if os.path.exists(dst): sys.exit("exists: " + dst)
body = {"text": txt, "model_id": "eleven_v4", "seed": seed, "voice_settings": {"stability": stab, "similarity_boost": 0.75}}
for fmt in ("mp3_44100_192", "mp3_44100_128"):
    r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/ktkP7Nsj67dw2zcplQYt?output_format={fmt}",
        data=json.dumps(body).encode(), headers={"xi-api-key": G.api_key(), "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(r, timeout=240) as x:
            data = x.read(); cost = x.headers.get("character-cost")
        open(dst, "wb").write(data)
        json.dump({**body, "format": fmt, "cost": cost}, open(dst[:-4] + ".json", "w"), indent=1)
        print("ok", dst, fmt, len(data), "cost", cost); break
    except urllib.error.HTTPError as e:
        m = e.read()[:400].decode("utf8", "replace"); print("ERR", fmt, e.code, m)
        if "output_format" not in m and "format" not in m.lower(): break

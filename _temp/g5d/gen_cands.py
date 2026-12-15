import sys, os, subprocess
sys.path.insert(0, r"D:\3d shorts\_temp\dam_build")
import gen_sfx_elevenlabs as G
key = G.api_key()
for slot in sys.argv[1:]:
    prompt, dur, infl, loop = G.SLOTS[slot]
    for k in [int(a) for a in os.environ.get("CANDS", "1 2").split()]:
        dst = os.path.join(G.ORIG, f"{slot}_cand{k}.wav")
        if os.path.exists(dst): print("[skip]", dst); continue
        body = {"text": prompt, "duration_seconds": dur, "prompt_influence": infl, "model_id": "eleven_text_to_sound_v2"}
        try:
            data = G.post(key, body, "pcm_48000")
        except Exception as e:
            print("[FAIL]", slot, k, getattr(e, "code", ""), (e.read()[:200].decode("utf-8", "replace") if hasattr(e, "read") else repr(e))); continue
        src = os.path.join(G.ORIG, f"{slot}_cand{k}.pcm"); open(src, "wb").write(data)
        subprocess.run([G.FF, "-v", "error", "-y", "-f", "s16le", "-ar", "48000", "-ac", "2", "-i", src, "-c:a", "pcm_s24le", dst], check=True)
        print("[ok]", slot, k, "%.0f KiB" % (len(data) / 1024))

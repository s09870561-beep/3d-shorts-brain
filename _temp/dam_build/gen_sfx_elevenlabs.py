"""Gate 5b: generate the real studio SFX slots via the ElevenLabs Sound Effects API -> D:/3d shorts/dam/audio/sfx_real/<slot>.wav
(48 kHz / 24-bit stereo, converted with ffmpeg; the provider's original download is kept next to it in sfx_real/_orig/).
Key: ELEVENLABS_API_KEY from the process env or the Windows User environment (read in-process, never printed).
python gen_sfx_elevenlabs.py [slot ...]   (no args = every slot that is still missing; existing files are never overwritten)"""
import os, sys, json, time, subprocess, urllib.request, urllib.error
OUT = r"D:\3d shorts\dam\audio\sfx_real"; ORIG = os.path.join(OUT, "_orig"); os.makedirs(ORIG, exist_ok=True)
FF = r"D:\ffmpeg\bin\ffmpeg.exe"; API = "https://api.elevenlabs.io/v1/sound-generation"

def api_key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k and os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h: k = winreg.QueryValueEx(h, "ELEVENLABS_API_KEY")[0]
    if not k: sys.exit("ELEVENLABS_API_KEY not found")
    return k

# slot -> (prompt, duration s, prompt_influence, loop)
SLOTS = {
    "amb_river": ("Crisp natural alpine mountain river flowing over rocks, steady babbling water, close stereo field recording, no birds, no wind, no music", 30.0, 0.45, True),
    "sfx_boulder_splash": ("A single heavy boulder plunging into a shallow rushing river, deep watery impact with a stone knock on the riverbed and crisp splash droplets falling back, close foley", 2.5, 0.5, False),
    "sfx_jet_rush": ("Pressurized water blasting violently through narrow gaps between stones, fierce hissing high-pressure water jets building in intensity, realistic", 4.0, 0.5, False),
    "sfx_clay_pack": ("A heavy wet lump of thick mud thrown and packed down hard onto wet stones, deep heavy wet splat with a thick muddy body and a sticky wet squelch, dense and weighty, close foley, no knock, no tap", 1.2, 0.7, False),
    "sfx_washout_avalanche": ("A dam bursting: massive crashing water surge sweeping away a wall, tumbling boulders and rocks avalanche in roaring floodwater, cinematic and realistic", 4.0, 0.45, False),
    "sfx_stone_slide": ("Heavy stone and concrete block rising and grinding into place, deep scraping stone slide, then a heavy stone gate sliding open", 2.5, 0.5, False),
    "sfx_pressure_tick": ("A single crisp mechanical click of a heavy metal ratchet or pressure gauge needle snapping one notch, sharp bright transient with a short glassy metallic ring, close-up foley, no bass, no beep", 0.8, 0.6, False),
    "sfx_concrete_crack": ("A sharp violent concrete wall cracking and shattering, bone-rattling fracture snap followed by a burst of pressurized water spraying out of the crack", 3.0, 0.5, False),
    "sfx_concrete_lock": ("A massive heavy concrete block slamming and locking into place, huge deep thud with a short rumble and settling debris, cinematic weight", 2.5, 0.5, False),
    "sfx_metal_gate": ("Heavy industrial steel pipe sections clanking together during assembly, then an iron handwheel being cranked with ratchet clicks and a heavy sluice gate lifting with a metal groan", 4.0, 0.45, False),
    "sfx_roaring_jet": ("A thunderous high-pressure hydroelectric water jet blasting out of a steel nozzle and hammering into the buckets of a spinning steel turbine wheel, churning tailrace water splashing, sustained roar", 8.0, 0.45, False),
    "sfx_turbine_power": ("A large hydroelectric turbine and generator smoothly spinning up, a deep warm rising hum that swells gradually in pitch and power, inspiring and steady, then gently sustaining, smooth and clean, no electric buzz, no crackle, no zap, no clunk", 5.0, 0.55, False),
    "sfx_lights_up": ("Crisp warm vintage cottage light switches clicking on one after another in a quick gentle cascade across a village, soft and satisfying clicks, warm and cozy, clean, no buzz, no hum, no heavy clunk at the end", 2.2, 0.55, False),
    "sfx_whoosh": ("A smooth fast air whoosh pass-by, a gust of wind swooshing quickly past the ear, hissing breathy high frequency air noise with a soft swell and fade, clean, no water, no rumble, no impact", 1.4, 0.75, False),
    "sfx_boom_hit": ("Short warm punchy cinematic boom hit, a deep floor tom and bass drum struck together, round warm thump with mid-bass body, felt in the chest, tight short decay, no sub rumble, no wood knock, no click", 1.5, 0.65, False),
}

def post(key, body, fmt):
    req = urllib.request.Request(f"{API}?output_format={fmt}", data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=180) as r: return r.read()

def gen(key, slot):
    prompt, dur, infl, loop = SLOTS[slot]
    dst = os.path.join(OUT, slot + ".wav")
    if os.path.exists(dst): print(f"[skip] {slot}: exists"); return True
    body = {"text": prompt, "duration_seconds": dur, "prompt_influence": infl, "model_id": "eleven_text_to_sound_v2"}
    if loop: body["loop"] = True
    last = None
    for fmt, ext in (("pcm_48000", "pcm"), ("mp3_44100_192", "mp3"), ("mp3_44100_128", "mp3")):
        try:
            data = post(key, body, fmt); src = os.path.join(ORIG, f"{slot}.{ext}"); open(src, "wb").write(data)
            inp = ["-f", "s16le", "-ar", "48000", "-ac", "2", "-i", src] if ext == "pcm" else ["-i", src]
            subprocess.run([FF, "-v", "error", "-y", *inp, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", dst], check=True)
            print(f"[ok] {slot}: {dur:.1f} s requested, format {fmt}, {len(data) / 1024:.0f} KiB")
            return True
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read()[:300].decode('utf-8', 'replace')}"
            if e.code in (401, 402, 429) and "output_format" not in last: break
        except Exception as e:
            last = repr(e)
    print(f"[FAIL] {slot}: {last}"); return False

if __name__ == "__main__":
    key = api_key(); slots = sys.argv[1:] or list(SLOTS)
    res = {s: gen(key, s) for s in slots}
    print("GEN|", sum(res.values()), "of", len(res), "ok |", [s for s, v in res.items() if not v] or "no failures")

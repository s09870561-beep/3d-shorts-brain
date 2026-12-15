"""Cactus: story-specific foley from the ElevenLabs Sound Effects API -> cactus/audio/sfx_el/<slot>.wav (48 kHz 24-bit stereo).
Never overwrites. python gen_sfx_cactus.py [slot ...]
Re-used from the approved veins library (not regenerated): whoosh_fast, whoosh_deep, whoosh_in, tape_rewind, shimmer, glass_note."""
import os, sys, subprocess, urllib.error
sys.path.insert(0, r"D:\3d shorts\_temp\dam_build")
import gen_sfx_elevenlabs as G
OUT = r"D:\3d shorts\cactus\audio\sfx_el"; ORIG = os.path.join(OUT, "_orig"); os.makedirs(ORIG, exist_ok=True)
FF = r"D:\ffmpeg\bin\ffmpeg.exe"
N = ", close-up foley, clean, dry, no music, no voice"
SLOTS = {
 # S01 the lift
 "meat_pierce":  ("A thin sharp cactus spine stabbing into a slab of raw pork: one short firm wet fleshy thunk" + N, .7, .65),
 "tweezer_tick": ("Fine steel tweezers clicking shut on a thin spine: a tiny crisp metallic tick" + N, .5, .7),
 "rind_creak":   ("Raw pork skin stretching under tension as it is lifted: a slow tight rubbery fleshy creak" + N, 1.4, .6),
 "meat_lift":    ("A heavy slab of raw meat lifted off a wooden cutting board: a wet sticky peel-off suck, then a fleshy wobble" + N, 1.3, .6),
 "meat_swing":   ("A raw slab of meat hanging and swinging slightly: soft wet fleshy creak and a small wobble" + N, 1.5, .55),
 "stat_pop":     ("A bold satisfying pop for a big number appearing on screen: a punchy round bubble pop with a short bright click", .6, .6),
 # S02 barbs
 "barb_zip":     ("Dozens of tiny stiff barbs catching one after another along a shaft: a fast crisp ratcheting zip of little ticks" + N, 1.2, .6),
 "hook_ting":    ("A small steel fish hook flicked with a fingernail: one bright tiny metallic ting with a short ring" + N, 1.0, .65),
 # S03 rip / snap
 "flesh_strain": ("A barbed thorn being pulled slowly against skin: a tight squeaky rubbery fleshy strain with small catches" + N, 1.3, .6),
 "flesh_rip":    ("A barbed thorn ripped out of raw flesh: a short wet fleshy rip with stringy tearing" + N, .9, .65),
 "tip_snap":     ("A tiny dry brittle thorn tip snapping off: one crisp woody snap with a muted wet click" + N, .6, .7),
 # S04 prickly pear
 "pad_brush":    ("A hand brushing against a prickly pear cactus pad: a soft scratchy bristly rustle" + N, 1.0, .6),
 "bristle_fizz": ("Hundreds of tiny dry hair-thin bristles springing up: a fine crackly fizzy rustle like soft static" + N, 1.5, .55),
 "skin_prick":   ("A palm pressed onto many tiny sharp bristles: a soft fleshy press with a fine prickly crackle" + N, .8, .6),
 # S05 tape
 "tape_slap":    ("A strip of clear packing tape slapped onto a palm and pressed down: one sticky smack with a small crinkle" + N, .8, .65),
 "tape_rip":     ("Clear adhesive tape ripped off skin in one quick pull: a sharp loud sticky rip" + N, .8, .65),
 "sting":        ("Irritated skin flaring up: a short low fleshy throb with a soft sizzling prickle" + N, 1.0, .5),
 # S06 tweezers, glue, gauze
 "pluck":        ("A small thorn plucked out of skin with tweezers: a tiny wet tick and a soft fleshy pop" + N, .5, .7),
 "glue_squeeze": ("A plastic glue bottle squeezed: a soft squishy plastic crackle and a sticky glug of thick white glue" + N, 1.2, .6),
 "glue_spread":  ("Thick wet white glue spread smoothly over skin with a fingertip: a soft sticky smear" + N, 1.6, .55),
 "gauze_pat":    ("A soft cotton gauze pad laid onto wet glue and patted down: soft fibrous pats" + N, 1.2, .6),
 "glue_dry":     ("Glue drying and tightening on skin: a very quiet fine crackle and tiny tacky ticks" + N, 1.5, .5),
 # S07 the peel
 "peel_long":    ("A dried layer of glue and gauze peeled off skin in one slow smooth pull: a long satisfying sticky crackling peel" + N, 3.2, .6),
 "peel_snap":    ("The last edge of a sticky layer coming off skin: one crisp sticky snap release" + N, .5, .65),
 # S08 payoff
 "counter_roll": ("A fast mechanical counter rolling up: rapid soft plastic clicks speeding up, then one firm click to stop", 1.0, .55),
 "sparkle":      ("One bright tiny sparkle twinkle: a single crisp glassy ting with a short airy shimmer, clean, no music", .7, .65),
 "shine_sweep":  ("A soft airy shimmering swipe, like a glint of light sweeping across clean glass, clean, no music", 1.0, .55),
 "spine_fall":   ("A thin light object falling fast through the air: a short rising whistling whoosh, no impact", .7, .6),
 # world
 "air_bed":      ("Calm bright outdoor air on a still day: very soft gentle breeze, faint distant warm air, no birds, no traffic, no music", 15.0, .45),
}
LOOP = {"air_bed"}
def gen(key, slot):
    prompt, dur, infl = SLOTS[slot]
    dst = os.path.join(OUT, slot + ".wav")
    if os.path.exists(dst): print("[skip]", slot); return True
    body = {"text": prompt, "duration_seconds": dur, "prompt_influence": infl, "model_id": "eleven_text_to_sound_v2"}
    if slot in LOOP: body["loop"] = True
    for fmt, ext in (("pcm_48000", "pcm"), ("mp3_44100_192", "mp3")):
        try:
            data = G.post(key, body, fmt); src = os.path.join(ORIG, f"{slot}.{ext}"); open(src, "wb").write(data)
            inp = ["-f", "s16le", "-ar", "48000", "-ac", "2", "-i", src] if ext == "pcm" else ["-i", src]
            subprocess.run([FF, "-v", "error", "-y", *inp, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", dst], check=True)
            print("[ok]", slot, fmt); return True
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode("utf-8", "replace"); print("[http]", slot, fmt, e.code, msg)
            if e.code in (401, 402, 429): return False
        except Exception as e:
            print("[err]", slot, repr(e))
    return False
if __name__ == "__main__":
    key = G.api_key(); sl = sys.argv[1:] or list(SLOTS)
    res = {s: gen(key, s) for s in sl}
    print("DONE", sum(res.values()), "/", len(res), [s for s, v in res.items() if not v])

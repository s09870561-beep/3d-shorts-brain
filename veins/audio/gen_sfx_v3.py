"""Veins v3: story-specific SFX from the ElevenLabs Sound Effects API -> veins/audio/sfx_el/<slot>.wav (48 kHz 24-bit stereo).
Never overwrites. python gen_sfx_v3.py [slot ...]"""
import os, sys, json, subprocess, urllib.request, urllib.error
sys.path.insert(0, r"D:\3d shorts\_temp\dam_build")
import gen_sfx_elevenlabs as G
OUT = r"D:\3d shorts\veins\audio\sfx_el"; ORIG = os.path.join(OUT, "_orig"); os.makedirs(ORIG, exist_ok=True)
FF = r"D:\ffmpeg\bin\ffmpeg.exe"
N = ", close-up foley, clean, no music, no voice"
SLOTS = {
 "needle_pop":   ("A sharp hypodermic needle punching through a taut rubbery membrane: a crisp tight wet pop with a tiny squelch" + N, 1.0, .6),
 "latex_snap":   ("A blue latex tourniquet band pulled tight around an arm: short rubber stretch creak then a crisp elastic slap" + N, 1.2, .6),
 "needle_out":   ("A thin steel needle pulled quickly out of rubber: a short squeaky metallic slide with a tiny wet suck at the end" + N, 1.0, .6),
 "blood_squirt": ("A short pulse of thick dark blood squirting out of a tiny hole: one soft viscous wet spurt, no splash" + N, .8, .55),
 "ooze":         ("Thick viscous liquid slowly oozing and spreading through soft wet tissue: quiet sticky creeping squelches" + N, 4.0, .5),
 "wet_tear":     ("A wet sticky membrane tearing open: a fleshy rubbery rip with stringy snaps, gross but not violent" + N, 1.2, .6),
 "fibrin_weave": ("Many thin sticky strands stretching and zipping tight one after another: rubbery stringy creaks ending in a soft zip" + N, 2.5, .55),
 "clot_seal":    ("A soft satisfying sticky seal closing shut: a gentle wet thunk with a tiny zip" + N, .8, .6),
 "glove_rustle": ("A hand in a nitrile medical glove reaching and gripping: soft rubbery squeaks and light rustle" + N, 1.5, .55),
 "cotton_press": ("A fluffy cotton ball pressed firmly onto skin: soft crunchy fibrous squish, very quiet" + N, .8, .6),
 "tape_rewind":  ("A fast VHS tape rewind: a short high warbly pitch-bending squeal sweeping backwards", .9, .6),
 "gulp":         ("A soft organic blob swallowing something: one small slimy wet gulp, cute, not cartoony" + N, .6, .55),
 "egg_crack":    ("A delicate bird eggshell cracking open softly: fine crisp shell crackle" + N, 1.0, .6),
 "chime":        ("One soft clean bright chime, a gentle reassuring resolution tone with a short airy decay, no music", 1.6, .6),
 "glass_note":   ("A single soft bright glass mallet note, pure clear tone, gentle attack, medium decay, no music", 1.2, .65),
 "skin_creak":   ("An arm bending at the elbow: soft fleshy skin squeak and a little shirt fabric rustle" + N, 1.5, .55),
 "shimmer":      ("A soft magical airy shimmer swelling up with gentle sparkles, clean, no music", 2.0, .55),
 "iris_open":    ("A soft wet fleshy opening: a smooth moist slide like a small aperture irising open" + N, .8, .55),
 "whoosh_fast":  ("A fast airy cinematic camera whoosh, a clean breathy swish past the ear, no impact, no rumble", 1.0, .7),
 "whoosh_deep":  ("A smooth deep airy whoosh passing by, slow swell and fade, clean, no impact", 1.8, .7),
 "whoosh_in":    ("A rising airy suction whoosh accelerating into a soft wet thud, like diving into skin", 1.3, .6),
 "robin_song":   ("An American robin singing its cheerful spring song, clear and close, natural outdoors, faint breeze, no other birds, no music", 7.0, .5),
 "room_tone":    ("Quiet clinic room tone: soft air conditioning hum and very faint distant hallway murmur, calm, no beeps, no music", 15.0, .45),
 "inside_flow":  ("Deep muffled rushing blood flow inside a vein: a warm underwater whooshing current, immersive low rumble, no heartbeat, no music", 15.0, .45),
}
LOOP = {"room_tone", "inside_flow"}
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

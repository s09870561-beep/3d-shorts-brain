"""Hook audio on the locked v2 VO: SFX frames are authored on the old timeline and mapped through the word anchors."""
import json, re, difflib, subprocess
R = r"D:\3d shorts\bunker"; S = r"D:\3d shorts\assets\bunker\audio\sfx"
A = json.load(open(R + r"\vo\bunker_vo_LOCKED_words.json", encoding="utf-8")); B = json.load(open(R + r"\vo\bunker_vo_LOCKED_v2_words.json", encoding="utf-8"))
n = lambda w: re.sub(r"[^a-z']", "", w["w"].lower())
sm = difflib.SequenceMatcher(None, [n(w) for w in A], [n(w) for w in B], autojunk=False)
AN = [(1.0, 1.0)] + [(A[i]["s"] * 30 + 1, B[j]["s"] * 30 + 1) for a, b, k in sm.get_matching_blocks() for i, j in zip(range(a, a + k), range(b, b + k)) if A[i]["s"] * 30 + 1 > 1.5]
def M(f):
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if a0 <= f <= a1: return b0 + (f - a0) * (b1 - b0) / (a1 - a0)
    return f - AN[-1][0] + AN[-1][1]
ms = lambda f: int((M(f) - 1) / 30 * 1000)
END = 240 / 30
ev = [  # (file, old frame, filter, gain)
    ("mixkit-hard-shovel-stab.mp3", 9, "", 1.2), ("mixkit-big-cinematic-impact-788.mp3", 56, "", 0.8),
    ("132929__deleted_user_1887925__explosion-and-rubbledebris.ogg", 64, "lowpass=f=900,", 0.9),
    ("mixkit-vintage-manual-fire-siren.mp3", 60, "atrim=0:8,afade=t=in:st=0:d=1.6,", 0.22),
    ("521588__fission9__hiking-boot-footsteps-on-gravel.wav", 72, "atrim=0:1.4,", 0.35),
    ("122590__zimbot__thud_4_highshortreverb.wav", 94, "", 1.0), ("122590__zimbot__thud_4_highshortreverb.wav", 116, "", 0.6),
    ("122590__zimbot__thud_4_highshortreverb.wav", 124, "", 0.4)]
cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
fl = []
for i, (f, fr, flt, g) in enumerate(ev):
    cmd += ["-i", S + "\\" + f]; d = ms(fr)
    fl.append(f"[{i}]{flt}adelay={d}|{d},volume={g}[a{i}]")
fl.append("".join(f"[a{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)}:normalize=0,atrim=0:{END},aformat=channel_layouts=stereo[out]")
subprocess.run(cmd + ["-filter_complex", ";".join(fl), "-map", "[out]", "-ar", "48000", R + r"\audio\c1_sfx_v2.wav"], check=True)
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", R + r"\vo\bunker_vo_LOCKED_v2.wav", "-i", R + r"\audio\c1_sfx_v2.wav",
                "-filter_complex", f"[0]atrim=0:{END},aformat=channel_layouts=stereo[v];[1]volume=0.55[s];[v][s]amix=inputs=2:normalize=0,loudnorm=I=-15.5:TP=-1.5:LRA=7[m]",
                "-map", "[m]", "-ar", "48000", R + r"\audio\c1_mix_v2.wav"], check=True)
# one-word captions for the hook
def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
out = []; k = 0
for i, w in enumerate(B):
    if w["s"] > END: break
    e = B[i + 1]["s"] if i + 1 < len(B) and B[i + 1]["s"] - w["e"] < 0.35 else w["e"] + 0.15
    k += 1; out.append(f"{k}\n{ts(w['s'])} --> {ts(min(e, END))}\n{w['w'].strip(',.?!').upper()}\n")
open(R + r"\renders\review\c1_captions_v2.srt", "w", encoding="utf-8").write("\n".join(out))
print("audio + captions ready; SFX frames:", [round(M(fr)) for _, fr, _, _ in ev])

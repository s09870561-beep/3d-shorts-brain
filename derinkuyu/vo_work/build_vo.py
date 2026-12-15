"""Build the final Derinkuyu VO from 3 ElevenLabs takes.
1) loudness-match parts  2) shrink pauses by punctuation (energy-detected silences, crossfaded)
3) per-part rubberband tempo so total speech ~= TARGET  4) join with designed boundary pauses
5) highpass, de-ess, gentle compression, 2-pass loudnorm -16 LUFS / -1.5 dBTP, 48 kHz 24-bit."""
import json, subprocess, re, wave, os, sys
import numpy as np
W = r"D:\3d shorts\derinkuyu\vo_work"; OUT = r"D:\3d shorts\derinkuyu\vo"; os.makedirs(OUT, exist_ok=True)
SR = 44100
TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else 68.6   # seconds of speech, first word to last word
PARTS = ["hook", "main", "ending"]
# pause targets (s)
P_SENT, P_COMMA, P_OTHER = 0.17, 0.09, 0.05
SPECIAL_BEFORE = {"then everyone": 0.26, "congratulations": 0.36}   # designed beats
BOUNDARY = {("hook", "main"): 0.17, ("main", "ending"): 0.24}
XF = int(0.008 * SR)

def ff(*a): return subprocess.run(["ffmpeg", "-hide_banner", "-y", *a], capture_output=True, text=True)
def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ff("-i", p, "-af", "ebur128", "-f", "null", "-").stderr)[-1])
def read(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; return x
def write(p, x, sr=SR):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def words(n): return [w for s in json.load(open(f"{W}\\{n}.json"))["segments"] for w in s["words"]]

def silences(x, hop=0.005):
    h = int(hop * SR); n = len(x) // h
    db = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
    thr = np.percentile(db, 95) - 35; s = db < thr; runs = []; k = 0
    while k < n:
        if s[k]:
            j = k
            while j < n and s[j]: j += 1
            runs.append((k * h, j * h)); k = j
        else: k += 1
    return runs

ref_l = lufs(f"{W}\\main.wav"); report = {}
tight = {}
for n in PARTS:
    x = read(f"{W}\\{n}.wav"); g = 10 ** ((ref_l - lufs(f"{W}\\{n}.wav")) / 20); x = x * g
    ws = words(n); runs = silences(x)
    # trim lead / tail
    a = runs[0][1] - int(0.02 * SR) if runs and runs[0][0] == 0 else 0
    b = runs[-1][0] + int(0.02 * SR) if runs and runs[-1][1] >= len(x) - int(0.006 * SR) else len(x)
    inner = [(s, e) for s, e in runs if s > a + int(0.02 * SR) and e < b - int(0.02 * SR) and e - s >= int(0.05 * SR)]
    pieces, cur, log, segs = [], a, [], []
    for s, e in inner:
        t0 = s / SR; tm = (s + e) / 2 / SR
        # whisper word ENDS bleed into silences; word STARTS are reliable -> next word = first start after mid-silence
        # whisper is imprecise either way, so check both mappings and use the more generous pause
        nB = next((i for i, w in enumerate(ws) if w["start"] >= tm - 0.02), len(ws))
        cands = [ws[max(0, nB - 1)], min(ws, key=lambda w: abs(w["end"] - t0))]
        rank = lambda w: 2 if w["word"].strip()[-1:] in ".?!" else 1 if w["word"].strip()[-1:] in ",;:" else 0
        prev = max(cands, key=rank)
        nxt_i = ws.index(prev) + 1
        nxt = (ws[nxt_i]["word"].strip().lower() + " " + (ws[nxt_i + 1]["word"].strip().lower() if nxt_i + 1 < len(ws) else "")) if nxt_i < len(ws) else ""
        p = prev["word"].strip()[-1:]
        tgt = P_SENT if p in ".?!" else P_COMMA if p in ",;:" else P_OTHER
        for k, v in SPECIAL_BEFORE.items():
            if re.sub(r"[^a-z ]", "", nxt).startswith(k): tgt = v
        if prev["word"].strip().lower().startswith("congratulations"): tgt = 0.18
        L = e - s; T = int(tgt * SR)
        if L <= T: continue
        keep_a = T // 2
        pieces.append(x[cur:s + keep_a]); segs.append((cur, s + keep_a)); cur = e - (T - keep_a)
        log.append((round(t0, 2), prev["word"].strip(), round(L / SR, 2), tgt))
    pieces.append(x[cur:b]); segs.append((cur, b))
    # time map: original sample range -> start sample in the tight part (each join overlaps XF samples)
    tmap, pos = [], 0
    for k, (sa, sb) in enumerate(segs):
        tmap.append((sa, sb, pos)); pos += (sb - sa) - XF
    y = pieces[0]
    for p_ in pieces[1:]:          # crossfade joins inside silence
        f = np.linspace(0, 1, XF)
        y = np.concatenate([y[:-XF], y[-XF:] * (1 - f) + p_[:XF] * f, p_[XF:]])
    tight[n] = y
    report[n] = dict(gain_db=round(20 * np.log10(g), 2), raw_s=round(len(x) / SR, 2), tight_s=round(len(y) / SR, 2), pauses_shortened=len(log), log=log, tmap=tmap)
    write(f"{W}\\{n}_tight.wav", y)

# tempo: hook keeps its natural pace (already ~4.05 w/s); main+ending share one factor
gaps_total = sum(BOUNDARY.values())
need = TARGET - gaps_total - len(tight["hook"]) / SR
f = (len(tight["main"]) + len(tight["ending"])) / SR / need
f = float(np.clip(f, 1.0, 1.20))
report["tempo_factor_main_ending"] = round(f, 4)
for n, fac in (("hook", 1.0), ("main", f), ("ending", f)):
    src = f"{W}\\{n}_tight.wav"; dst = f"{W}\\{n}_tempo.wav"
    if fac == 1.0: write(dst, tight[n])
    else: ff("-i", src, "-af", f"rubberband=tempo={fac:.4f}:pitch=1:transients=smooth:detector=soft:phase=laminar:window=standard:pitchq=quality:channels=together", dst)

# join with designed boundary pauses
parts = [read(f"{W}\\{n}_tempo.wav") for n in PARTS]
sil = lambda s: np.zeros(int(s * SR), np.float32)
y = np.concatenate([sil(0.0), parts[0], sil(BOUNDARY[("hook", "main")]), parts[1], sil(BOUNDARY[("main", "ending")]), parts[2]])
write(f"{W}\\joined.wav", y)
report["part_offsets_s"] = {"hook": 0.0,
                            "main": len(parts[0]) / SR + BOUNDARY[("hook", "main")],
                            "ending": (len(parts[0]) + len(parts[1])) / SR + sum(BOUNDARY.values())}
report["part_tempo"] = {"hook": 1.0, "main": f, "ending": f}

# master: HPF, de-ess, gentle compression, 2-pass loudnorm, 48k/24-bit, 1.5 s tail of silence added for edit
pre = "highpass=f=60:poles=2,deesser=i=0.35:m=0.5:f=0.5:s=o,acompressor=threshold=-24dB:ratio=2.5:attack=6:release=90:makeup=2"
m = ff("-i", f"{W}\\joined.wav", "-af", pre + ",loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-").stderr
js = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
ln = (f"loudnorm=I=-16:TP=-1.5:LRA=7:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
      f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
final = f"{OUT}\\VO_derinkuyu.wav"
ff("-i", f"{W}\\joined.wav", "-af", pre + "," + ln + ",aresample=48000", "-ar", "48000", "-c:a", "pcm_s24le", final)
report["final"] = final
report["final_s"] = round(len(y) / SR, 2)
json.dump(report, open(f"{W}\\build_report.json", "w"), indent=1)
for n in PARTS:
    r = report[n]; print(f"{n}: gain {r['gain_db']:+.2f} dB, {r['raw_s']}s -> {r['tight_s']}s, {r['pauses_shortened']} pauses shortened")
print("tempo main+ending:", report["tempo_factor_main_ending"], "| joined length:", report["final_s"], "s")

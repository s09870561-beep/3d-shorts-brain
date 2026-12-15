"""Gate 5b score: ElevenLabs Music API (composition plan, instrumental) -> D:/3d shorts/dam/audio/sfx_real/music_score.wav
55 s generated (sections follow the director's arc + a 3 s ring-out), trimmed to exactly 52.000 s, 48 kHz / 24-bit stereo.
The provider's raw download is kept in sfx_real/_orig/. Never overwrites an existing music_score.wav (pass --force to replace)."""
import os, sys, json, subprocess, urllib.request, urllib.error
import numpy as np, soundfile as sf
OUT = r"D:\3d shorts\dam\audio\sfx_real"; ORIG = os.path.join(OUT, "_orig"); os.makedirs(ORIG, exist_ok=True)
DST = os.path.join(OUT, "music_score.wav"); FF = r"D:\ffmpeg\bin\ffmpeg.exe"; SR = 48000; N = 52 * SR
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_sfx_elevenlabs import api_key

GLOBAL_POS = ["instrumental cinematic documentary score", "modern prestige science and engineering film", "orchestral strings",
              "108 BPM", "clean modern mix", "leaves space for a male narrator", "hopeful sense of discovery"]
GLOBAL_NEG = ["vocals", "choir", "singing", "lyrics", "Middle Eastern instruments", "oud", "duduk", "ethnic flute",
              "loud lead melody in the mid range", "electric guitar", "EDM drop", "lo-fi"]
SECTIONS = [
    ("Curious momentum", 14000, ["brisk rhythmic pizzicato strings", "light crisp percussion pulse", "curious and wondering", "playful momentum"],
     ["heavy drums", "brass"]),
    ("Rising urgency", 10000, ["urgent rising low cello", "staccato string ostinato", "building momentum", "tension rising"],
     ["melody", "piano lead"]),
    ("Hydrostatic pressure", 11000, ["dark tense pulsing bass strings", "low string pulse building dread", "pressure building", "suspense"],
     ["bright", "major key"]),
    ("Concrete locks in", 10000, ["confident powerful driving string ostinato", "warm low brass pulse", "steady strong rhythm", "triumphant determination"],
     ["chaotic", "vocals"]),
    ("Village lights up", 7000, ["awe-inspiring warm emotional orchestral swell", "subtle piano", "warm strings", "climax resolving to the tonic"],
     ["drums", "dissonance"]),
    ("Ring out", 3000, ["final warm sustained major chord ringing out", "soft resolution"], ["drums", "new melody"]),
]
PLAN = {"positive_global_styles": GLOBAL_POS, "negative_global_styles": GLOBAL_NEG,
        "sections": [{"section_name": n, "positive_local_styles": p, "negative_local_styles": q, "duration_ms": d, "lines": []}
                     for n, d, p, q in SECTIONS]}
assert sum(s["duration_ms"] for s in PLAN["sections"]) == 55000

def call(key, body, fmt):
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/music?output_format={fmt}", data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=600) as r: return r.read()

def to_wav(raw, fmt):
    src = os.path.join(ORIG, "music_score." + ("pcm" if fmt.startswith("pcm") else "mp3")); open(src, "wb").write(raw)
    tmp = os.path.join(ORIG, "music_score_full.wav")
    if fmt.startswith("pcm"):
        x = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
        st = x[: len(x) // 2 * 2].reshape(-1, 2)                      # stereo-interleaved vs mono: pick the smoother reading
        rough_st = np.mean(np.abs(np.diff(st[:, 0]))) / (np.mean(np.abs(st[:, 0])) + 1e-12)
        rough_mo = np.mean(np.abs(np.diff(x))) / (np.mean(np.abs(x)) + 1e-12)
        y = st if rough_st < rough_mo else np.stack([x, x], 1)
        sf.write(tmp, y, SR, subtype="PCM_24")
    else:
        subprocess.run([FF, "-v", "error", "-y", "-i", src, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", tmp], check=True)
    return tmp

def main():
    if os.path.exists(DST) and "--force" not in sys.argv: sys.exit(f"exists: {DST} (use --force)")
    key = api_key(); last = None
    for fmt in ("pcm_48000", "mp3_44100_192", "mp3_44100_128"):
        body = {"composition_plan": PLAN, "model_id": "music_v1"}
        try:
            raw = call(key, body, fmt); tmp = to_wav(raw, fmt); break
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read()[:500].decode('utf-8', 'replace')}"; print("[music] format", fmt, "->", last)
    else:
        sys.exit("[music] FAILED: " + str(last))
    x, sr = sf.read(tmp, always_2d=True); assert sr == SR
    print("[music] generated %.2f s, format %s, peak %.1f dBFS" % (len(x) / SR, fmt, 20 * np.log10(np.abs(x).max() + 1e-12)))
    if len(x) < N: x = np.concatenate([x, np.zeros((N - len(x), 2))])
    y = x[:N].copy(); fl = int(0.25 * SR); y[-fl:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fl)))[:, None]   # clean tail inside the ring-out
    fi = int(0.005 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]
    sf.write(DST, y, SR, subtype="PCM_24"); print("[music] wrote", DST, "%.3f s" % (len(y) / SR))

if __name__ == "__main__":
    main()

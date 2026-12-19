# phone-speaker intelligibility: mono, 300-7k band, Whisper small; WER against the script words
import sys, re, subprocess, json, whisper
ref = [w["word"] for w in json.load(open(r"D:\3d shorts\vest\vest_timestamps.json", encoding="utf-8"))["words"]]
norm = lambda ws: [re.sub(r"[^a-z0-9]", "", w.lower()) for w in ws if re.sub(r"[^a-z0-9]", "", w.lower())]
m = whisper.load_model("small")
def wer(a, b):
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(b) + 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] != b[j - 1]))
    return d[len(b)] / len(a)
for f in sys.argv[1:]:
    t = f.replace(".wav", "_phone.wav"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-ac", "1", "-af", "highpass=f=300,lowpass=f=7000", "-ar", "16000", t], check=True)
    h = m.transcribe(t, language="en", fp16=False, temperature=0)["text"]
    print(f.split("/")[-1], "WER %.1f%%" % (100 * wer(norm(ref), norm(h.split())))); print("  ", h[:400])

import sys, whisper
m = whisper.load_model("small", download_root="_temp/whisper_models")
for n in sys.argv[1:]:
    r = m.transcribe(f"_temp/teamreels/{n}.wav", language="en", word_timestamps=True)
    ws = [w for s in r["segments"] for w in s["words"]]
    open(f"_temp/teamreels/{n}.txt","w",encoding="utf-8").write(" ".join(f"[{w['start']:.1f}]{w['word'].strip()}" for w in ws))
    print(n, len(ws), "words,", f"{ws[-1]['end']:.1f}s", flush=True)

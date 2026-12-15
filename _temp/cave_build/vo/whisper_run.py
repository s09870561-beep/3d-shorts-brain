import sys, json, whisper
sys.stdout.reconfigure(encoding="utf-8")
m = whisper.load_model(sys.argv[3] if len(sys.argv) > 3 else "small", download_root=r"D:\3d shorts\_temp\whisper_models")
r = m.transcribe(sys.argv[1], word_timestamps=True, language="en", condition_on_previous_text=False, temperature=0)
json.dump(r, open(sys.argv[2], "w", encoding="utf-8"), indent=0)
print(r["text"])
for s in r["segments"]:
    print(" ".join(f'{w["word"].strip()}[{w["start"]:.2f}-{w["end"]:.2f}]' for w in s["words"]))

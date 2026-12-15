p = "D:/3d shorts/_temp/g7c_audio_v2.py"; s = open(p, encoding="utf-8").read()
pairs = [
 ('''set_level("ui", LV - 17.0); set_level("hit", LV - 12.0)''', '''set_level("ui", LV - 17.0); set_level("hit", LV - 7.0)'''),
 # chimes land in the gap right AFTER the noun (never on top of the word), shorter tail
 ('''        x *= np.clip(tt_ / 0.003, 0, 1) * np.exp(-tt_ / (0.9 if final else 0.55))''',
  '''        x *= np.clip(tt_ / 0.003, 0, 1) * np.exp(-tt_ / (0.8 if final else 0.38))'''),
 ('''for f_ in (265, 487, 796, 1187, 1628, 1693): place("ui", chime(), S_(f_), 0.0)
place("ui", chime(final=True), S_(1981), 1.5)''',
  '''W_ = TS["words"]
def word_end(txt, near):
    c = [w for w in W_ if w["word"].strip(".,!?").lower() == txt and abs(w["frame_start"] - near) < 40]
    return min(c, key=lambda w: abs(w["frame_start"] - near))["frame_end"] if c else near
for txt, near in (("arch", 271), ("trench", 487), ("door", 797), ("flue", 1174), ("plaster", 1618), ("rug", 1693)):
    place("ui", chime(), S_(word_end(txt, near)), 0.0)
place("ui", chime(final=True), S_(word_end("home", 1981)), 1.5)'''),
 ('''for fh in range(410, 522, 14): ev("sfx_in", drip_plink(), fh, -15, rng.uniform(-0.3, 0.3))''',
  '''for fh in range(410, 522, 14): ev("sfx_in", drip_plink(), fh, -18, rng.uniform(-0.3, 0.3))'''),
 ('''riser(S_(1300), S_(1323), gain=-26)''', '''riser(S_(1300), S_(1323), gain=-29)'''),
]
for a, b in pairs:
    assert a in s, a[:70]; s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
c = open("D:/3d shorts/_temp/g7c_compare.py", encoding="utf-8").read()
a = '''print("2) COLD OPEN, first 0.30 s of the full mix (phone):", "  ".join(f"{k} {pk_db(seg(ph(V[k]['mix']), 0, 0.30)):.1f} dBFS peak" for k in ("v1", "v2")))'''
assert a in c
c = c.replace(a, '''print("2) COLD OPEN, first 0.30 s of the BED (phone):", "  ".join(f"{k} {pk_db(seg(ph(V[k]['bed']), 0, 0.30)):.1f} dBFS peak" for k in ("v1", "v2")))''')
open("D:/3d shorts/_temp/g7c_compare.py", "w", encoding="utf-8").write(c); print("patched v2c")

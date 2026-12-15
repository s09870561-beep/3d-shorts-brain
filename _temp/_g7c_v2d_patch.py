p = "D:/3d shorts/_temp/g7c_audio_v2.py"; s = open(p, encoding="utf-8").read()
pairs = [
 ('''for txt, near in (("arch", 271), ("trench", 487), ("door", 797), ("flue", 1174), ("plaster", 1618), ("rug", 1693)):''',
  '''for txt, near in (("arch", 271), ("trench", 487), ("door", 797), ("flue", 1174), ("plaster", 1618)):      # no rug chime: "Outside" follows with no gap'''),
 ('''place("ui", chime(final=True), S_(word_end("home", 1981)), 1.5)''', '''place("ui", chime(final=True), S_(word_end("home", 1981) + 3), 1.5)'''),
 ('''ev("hit", slam(), 790, -1, 0.1)''', '''ev("hit", slam(), 790, -1, 0.1)
ev("hit", phone(thump(62, 30, 0.06, 0.3, 1.4, click=0.35, clp=1200), amt=0.85), 931, -5)            # "Big mistake": phone-audible low thud under the sting'''),
]
for a, b in pairs:
    assert a in s, a[:70]; s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s); print("patched v2d")

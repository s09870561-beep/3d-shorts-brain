p = r"D:\3d shorts\bunker\scripts\b_blockout.py"
s = open(p, encoding="utf-8").read()
rep = [("(93, 0.5, 0.6, FLOOR),\n           (1520, 0.5, 0.6, FLOOR)", "(93, 0.12, 0.6, FLOOR),\n           (1520, 0.12, 0.6, FLOOR)"),
       ("K(1988, pos=(-0.35, -1.25, -1.15), T=(-0.6, 0.8, -1.4), lens=50, fstop=2.8)",
        "K(1988, pos=(-0.35, -1.45, -1.1), T=(-0.6, 0.8, -1.35), lens=35, fstop=2.8)")]
for a, b in rep:
    assert a in s, a[:50]; s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s); print("patched")

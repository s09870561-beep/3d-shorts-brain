"""Apply an edit list (EDIT=edit_v3|edit_v4, default edit_v4) to an ASS file: events are clipped to the kept ranges,
mapped to the new timeline; events inside a cut, or clipped to < 0.06 s, are dropped.
python ass_cut.py in.ass out.ass"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(__file__)); ED = importlib.import_module(os.environ.get("EDIT", "edit_v4"))
src, dst = sys.argv[1], sys.argv[2]
def ts(s): h, m, x = s.split(":"); return int(h) * 3600 + int(m) * 60 + float(x)
def fmt(t): t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); return f"{h}:{m:02d}:{t % 60:05.2f}"
KT = [((a - 1) / 30, b / 30) for a, b in ED.KEEP]      # kept old-time intervals
out, kept, dropped = [], 0, 0
for line in open(src, encoding="utf-8-sig"):
    if not line.startswith("Dialogue:"): out.append(line); continue
    head, rest = line.split(":", 1); p = rest.split(",", 9)
    s, e = ts(p[1]), ts(p[2])
    pieces = [(max(s, a), min(e, b)) for a, b in KT if min(e, b) > max(s, a)]
    if not pieces: dropped += 1; continue
    s2, e2 = max(pieces, key=lambda q: q[1] - q[0])
    if (s2, e2) != (s, e) and e2 - s2 < .06: dropped += 1; continue
    ns = ED.t_new(s2); ne = ED.t_new(e2 - 1e-4) + 1e-4
    p[1], p[2] = fmt(ns), fmt(ne); out.append(head + ":" + ",".join(p)); kept += 1
open(dst, "w", encoding="utf-8-sig").write("".join(out))
print("kept", kept, "dropped", dropped, "->", dst)

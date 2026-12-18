import re
p=".claude/lessons/project-beesting-reel.md";s=open(p,encoding="utf8").read()
s=re.sub(r'description: ".*?"\n','description: "Bee stinger reel (Splinter follow-up, folder beesting/): FINAL rendered 2026-12-17 (BEESTING_FINAL_1080x1920.mp4 + _nocaps, N=1100, 36.67 s), sound mix v2; awaiting user verdict. Pop-in, charger and card-wipe lessons"\n',s,count=1)
a="**How to apply:** check `render_full.log`, then merge, assemble and review the final file before handing it over."
assert s.count(a)==1
s=s.replace(a,"""**Finished 2026-12-17 (evening):**
- Files: `beesting/BEESTING_FINAL_1080x1920.mp4` and `_nocaps.mp4`, sound `audio/beesting_mix_v2.wav` (-14.8 LUFS, LRA 1.2, TP -2.5). Awaiting the user's verdict on sound and on the shots they had not seen.
- The charger came unplugged at 09:03 and the PC died at 09:21 with 634 of 1100 frames done. The `.ok` files made it resumable with no loss. Render time was about 9 h in all; check the charger before a long render and watch the battery status, not only the log.
- Every-6th-frame sheets hide one-frame faults. Run a per-frame check on the merged frames (brightness jump and one-frame outliers) and look at the flagged spots frame by frame. It found three faults that stills had missed: bees and target rings switched off in full view (f634), the card switched on in view (f646), and a wipe that covered the frame between two blur windows (f905).
- With a shutter of f to f+0.5, a wipe faster than one frame can cross the lens in the unrendered half. Time its edge to cross at f+0.1 to f+0.5.
- A wipe object must not be the same object as a prop in the next shot, or the prop appears one frame late.

**How to apply:** for changes, edit the scripts, delete the `.ok` files of the affected frames, then rerun `render_full.py`, `merge.py` and `assemble.py`.""")
open(p,"w",encoding="utf8",newline="").write(s)
p=".claude/lessons/INDEX.md";L=open(p,encoding="utf8").read().split("\n");n=0
for i,l in enumerate(L):
    if l.startswith("- [Bee stinger reel]"): n+=1;L[i]="- [Bee stinger reel](project-beesting-reel.md) — FINAL rendered 2026-12-17 (BEESTING_FINAL_1080x1920.mp4 + _nocaps, N=1100); Splinter follow-up with a real-time 20 s clock ending on \"credit card\"; sound mix v2 awaits user verdict; per-frame pop check, fast-wipe/shutter, charger, hand-orientation and sky-seam lessons"
assert n==1;open(p,"w",encoding="utf8",newline="").write("\n".join(L))

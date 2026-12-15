"""Print an ffmpeg drawtext chain for vo/stats.json (yellow stat, dark outline, top-centre, scale-pop on/off).
Usage: python stats_filter.py <first_frame_of_clip> <frame_height_px>"""
import json, sys
F_START, H = int(sys.argv[1]), int(sys.argv[2])
stats = json.load(open(r"D:\3d shorts\derinkuyu\vo\stats.json"))
base = round(H * 0.075)                                 # stat height ~7.5% of frame (reference "100+ KM" is ~7%)
parts = []
for s in stats:
    f0, f1 = s["f0"] - F_START, s["f1"] - F_START       # drawtext n = frame index inside this clip
    size = (f"if(lt(n,{f0}+5),{base}*1.12*(n-{f0}+1)/5,"
            f"if(lt(n,{f0}+9),{base}*(1.12-0.03*(n-{f0}-5)),"
            f"if(gt(n,{f1}-5),{base}*max(0.05,({f1}-n)/5),{base})))")
    parts.append(f"drawtext=fontfile='C\\:/Windows/Fonts/ariblk.ttf':text='{s['text']}':fontcolor=0xFFD23F:"
                 f"borderw={max(2, base // 14)}:bordercolor=0x1A1206:fontsize='{size}':x=(w-text_w)/2:y=h*0.16-text_h/2:"
                 f"enable='between(n,{f0},{f1})'")
print(",".join(parts))

# captions + time tags + <10% as one ASS file. Word heights are solved on the rendered frames.   python post_leg.py <frames_dir> <pattern>
import sys
src = open("D:/3d shorts/cactus/scripts/post/captions.py", encoding="utf8").read()
for a, b in (('R = "D:/3d shorts/cactus/"', 'R = "D:/3d shorts/stitches/"'), ("cactus_timestamps", "stitches_timestamps"), ("captions/cactus.ass", "captions/stitches.ass"), ("PROTECT = [(786, 833, 400, 1330)]", "PROTECT = [(296, 345, 820, 1120), (380, 479, 640, 1330), (480, 534, 520, 1330), (553, 640, 760, 1180), (1, 60, 560, 1010), (61, 109, 380, 1420), (174, 246, 380, 1400), (680, 747, 420, 1420)]"), ("else 894", "else 781"), ("min(b, 894)", "min(b, 780)")):
    assert a in src, a; src = src.replace(a, b)
i, j = src.index("KEY = {"), src.index("cl = lambda")
src = src[:i] + 'KEY = {"rip": RED, "open": RED, "healed": GRN, "don\'t": RED, "hold": YEL, "shut": GRN, "cells": TEAL, "rope": YEL, "collagen": YEL, "ten": YEL, "percent": YEL, "strong": GRN, "vitamin": ORG, "c": ORG, "out": YEL, "fifty-year-old": YEL, "orange": ORG}\nBIG = {"rip", "open", "healed", "shut", "collagen", "strong", "c", "orange"}\n' + src[j:]
src = src.replace('RED, YEL, GRN, GLD = "FF5A4A", "FFD23C", "7FE07A", "FFB347"', 'RED, YEL, GRN, GLD, TEAL, ORG = "FF5A4A", "FFD23C", "7FE07A", "FFB347", "5FE3DA", "FF9A2E"'); src = src.replace('"out": YEL, ', '')
src = src.replace("YS = list(range(YMIN, YMAX + 1, 16))", "YS = list(range(YMIN, YMAX + 1, 16)); SKIP = set(range(436, 454))")
# tags and the stat pop
extra = r'''
def tag(a, b, txt, y=330):
    ev.append(rf"Dialogue: 6,{ts(a)},{ts(b)},Sh,,0,0,0,,{{\an5\pos(543,{y + 6})\fs78\blur9\fad(90,90)}}{txt}"); ev.append(rf"Dialogue: 7,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\an5\pos(540,{y})\fs78\1c&H{bgr('FFFFFF')}&\fad(90,90)\fscx70\fscy70\t(0,110,\fscx106\fscy106)\t(110,190,\fscx100\fscy100)}}{txt}")
for q in (TAGS): tag(*q)
pp = r"\fscx5\fscy5\t(0,110,\fscx116\fscy116)\t(110,200,\fscx100\fscy100)"
ev.append(rf"Dialogue: 8,{ts(436)},{ts(479)},Sh,,0,0,0,,{{\an5\pos(546,348)\fs250\blur14{pp}\fad(0,110)}}<10%"); ev.append(rf"Dialogue: 9,{ts(436)},{ts(479)},Cap,,0,0,0,,{{\an5\pos(540,338)\fs250\1c&H{bgr('FFD400')}&{pp}\fad(0,110)}}<10%")
'''
TAGS = [(1, 40, "DAY 14"), (172, 212, "DAY 1"), (392, 432, "DAY 14"), (500, 536, "MONTH 3"), (664, 712, "50 YEARS LATER", 1420)]
k = src.index('H = open("D:/3d shorts/dragon'); src = src[:k] + extra.replace("TAGS", repr(TAGS)) + src[k:]
src = src.replace("for i, g in enumerate(GR):\n    a, b, z = spans[i]; y = YS[idx[i]]", "for i, g in enumerate(GR):\n    if g[0]['frame_start'] in SKIP: continue\n    a, b, z = spans[i]; y = FY(a, YS[idx[i]])")
def FY(f, y):
    """director's heights where a tag, the stat or the cut itself owns the usual spot"""
    for a, b, v in ((1, 60, 1345), (172, 212, 456), (213, 246, 456), (380, 435, 575), (454, 489, 590), (490, 534, 520), (648, 727, 392)):
        if a <= f <= b: return v
    return y
exec(src)

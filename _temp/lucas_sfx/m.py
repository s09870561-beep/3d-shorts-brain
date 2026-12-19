L_ = lambda i, keep=False: F("lucas", i, keep)
V_ = lambda i, keep=False: F("vest", i, keep)
# ---------------------------------------------------------------- beds (frame -> amplitude, circular: f1062 meets f1)
fuse = loopbed(L_(45650, True), .3, 7.5, .3)       # a real burning fuse
wind = loopbed(L_(376534, True), 1, 18)            # real wind (Soundfield), the island + the drop zone
gale = loopbed(L_(344887, True), 1, 17)            # real strong wind: the open door and the fall
prop = loopbed(L_(162243, True), 2, 40)            # real military aircraft drone
flap = loopbed(L_(701647, True), 1, 12, .2)        # real fabric flapping: the streamer that never opens
yard = loopbed(V_(366890, True), 5, 60)            # a real back yard (the South Lawn)
flag = loopbed(L_(386796, True), 0, 6.2, .3)       # real flag flap
B_FU = env({1: .9, 31: 1., 60: .55, 146: .5, 246: .45, 286: .45, 287: 0, 322: 0, 334: .35, 384: .3, 392: .15, 400: 0, 1052: 0, 1056: .5, 1062: .9})
B_FM = env({1: 0, 240: 0, 252: 1, 286: 1, 287: 0, 1062: 0})          # the grenade under his chest: muffled
B_WI = env({1: .55, 287: .5, 300: .8, 360: .45, 566: .45, 583: 0, 728: 0, 751: .0, 752: .5, 812: .5, 822: 0, 1056: 0, 1062: .55})
B_GA = env({1: 0, 567: 0, 578: .7, 584: .15, 600: .3, 606: .65, 638: .8, 641: 1., 700: 1., 745: 1.1, 750: 1.1, 751: 0, 1062: 0})
B_PR = env({1: 0, 580: 0, 586: .9, 640: .8, 660: .4, 690: 0, 1062: 0})
B_FL = env({1: 0, 646: 0, 652: .7, 672: 1., 750: 1., 751: 0, 1062: 0})
B_YD = env({1: 0, 819: 0, 826: .9, 1046: .9, 1056: 0, 1062: 0})
fu_m = lp(fuse, 700)
for x, e, g, b in ((fuse, B_FU, -27, "fx"), (fu_m, B_FM, -27, "fx"), (hp(wind, 120), B_WI, -30, "amb"), (gale, B_GA, -27, "air"),
                   (prop, B_PR, -26, "air"), (hp(flap, 200), B_FL, -24, "air"), (yard, B_YD, -30, "amb"), (hp(flag, 250), B_YD * .6, -32, "amb")):
    BUS[b][:L] += x * e[:, None] * db(g)
# ---------------------------------------------------------------- cue sources
stk = L_(319214); stk2 = L_(319216); clank = L_(640204); bf = L_(504626); dirt = L_(210867); deb = L_(461697); bag = L_(392008)
ex1 = L_(516914); ex2 = L_(563010); ex3 = L_(232398); ex4 = L_(165911); chute = L_(382675); gasp = L_(389996); gasp2 = L_(249925)
bulb = L_(595044); clap = L_(219241); clap2 = L_(169834); boots = V_(563968)
chime = F("cactus", 398496); ting = F("cactus", 170237)
rng = np.random.default_rng(7)
def distant(f, g=-33, pan=0., src=None):
    "far-off artillery: a real explosion, low-passed and delayed"
    x = src if src is not None else (ex3 if rng.uniform() < .5 else ex4); x = lp(x[max(0, onset(x, .3) - 200):int(4 * SR)], 380); put("amb", lev(dec(x, 1.4), g), f, pan)
def farshot(f, g=-37, pan=0.):
    x = lp(b1, 1400); put("amb", lev(x, g, .05), f, pan, al=onset(x, .3))
# --- the island at war (1-566): far artillery and rifles under everything
for f, g, pan in ((22, -34, -.5), (96, -35, .5), (203, -33, -.3), (338, -34, .6), (372, -36, -.4), (466, -35, .3), (541, -36, -.5)): distant(f, g, pan)
for f in (61, 66, 140, 190, 197, 232, 318, 324, 361, 420, 425, 512, 520, 530): farshot(f, -37 - rng.uniform(0, 4), rng.uniform(-.6, .6))
# --- S01 (1-48): the camera rides grenade A down; A lands f31, B f41
whoosh(1474, 18, -15, 1.0, -.2)
hit_at(stk, 9.8, 10.8, .4, -13, 31, -.05, "hit", .2); hit_at(clank, 0, .7, .35, -16, 31, 0, "hit", .2); put("hit", drum(-15, True), 31)
hit_at(stk, 7.0, 7.8, .35, -17, 41, .2, "hit", .2); hit_at(clank, 0, .7, .3, -21, 41, .2, "foley", .15)
# --- S02 (49-109): whip to Jack, "seventeen" pop f79
label(79, -21); put("hit", drum(-17), 79)
# --- S03 (110-145): the dive, body into the ash on "both" (f128)
hit_at(bf, 0, 1, .6, -11, 128, 0, "hit", .3); hit_at(dirt, .5, 1.5, .8, -17, 129, .1, "foley", .4); put("hit", drum(-16, True), 128)
# --- S04 (146-252): rams one into the ash with the rifle (f159, f176), pulls the other under his chest (f249)
for f, t in ((159, 1.8), (176, 4.8)):
    hit_at(stk2, t, t + 1.5, .35, -15, f, -.1, "hit", .2); hit_at(clank, 0, .7, .25, -24, f, -.1, "foley", .12)
hit_at(dirt, 1.5, 2.5, .5, -20, 226, .1, "foley", .3)
hit_at(deb, 0, .5, .7, -14, 249, 0, "hit", .35)
# --- S05 (253-350): one explodes (f287), music already out; debris rain; his friends run (310-345)
rise(266, 287, -22, 2.4, 1714, 1.2)
put("hit", mixl((lev(cut(ex1, max(0, onset(ex1, .3) / SR - .004), 4.5, .001, 2.5), -6), 0), (lev(cut(ex2, max(0, onset(ex2, .2) / SR - .01), 4.5, .002, 2.8), -10), 0)), 287)
put("hit", big(-11), 287); put("foley", lev(cut(deb, .3, 4.0, .02, 2.0), -19), 296, .2)
for k, f in enumerate(range(314, 346, 5)):
    t = 2 + 1.1 * k; hit_at(boots, t, t + 1.0, .3, -24 - 1.2 * k, f, .15 + .08 * k, "foley", .2)
# --- S06 (351-456): the other grenade fizzles out (392-400), he breathes (f434)
hit_at(dirt, 0, 1, .4, -27, 398, -.1, "foley", .3)
put("foley", lev(cut(gasp, 1.1, 1.5, .05, .8), -22), 432, -.05, al=int(.35 * SR))
# --- S07 (457-566): X-ray scan (470-483), 200 fragments count up (478-499)
rise(462, 476, -22, 2.0, 1490, 1.2); put("fx", lev(cut(chime, 0, 2.0, .001, 1.4), -25), 476, al=onset(chime, .3))
for k, f in enumerate(range(478, 500)): tick(f, -30 + 4 * (k / 21), rng.uniform(-.3, .3))
label(499, -20); put("hit", drum(-16, True), 499); put("fx", lev(cut(ting, 0, 1.2, .001, .9), -24), 500, al=onset(ting, .3))
# --- S08a/S08 (567-678): whip up into the cloud, "1961" (f574), the C-130, the door, the jump (f640)
rise(567, 578, -19, 2.0, 1474, 1.0); label(574, -20); put("hit", drum(-17), 574)
put("hit", drum(-17, True), 640)
# --- S09 (679-728): both chutes fail: the reserve spills out (699-715) and never fills
hit_at(chute, 3.6, 5.6, 1.3, -14, 702, .2, "air", .8)
# --- S10 (729-822): impact (f751), the wind stops dead; he sits up (788)
put("hit", mixl((lev(cut(bf, max(0, onset(bf, .3) / SR - .004), 1.5, .001, .8), -7), 0), (lev(cut(bag, 21.0, 1.8, .002, 1.0), -12), 0)), 751, al=int(.004 * SR))
put("hit", big(-12), 751); hit_at(dirt, .5, 1.5, .9, -17, 752, .1, "foley", .5)
put("foley", lev(cut(gasp2, 13.2, 1.6, .05, .8), -21), 785, .05, al=int(.3 * SR))
# --- S11 (823-987): the South Lawn, 1945: "JACK LUCAS" (f849), flash bulbs, the medal fastened (880-902), applause
label(849, -21); put("hit", drum(-17), 849)
for f, a in ((861, 1.6), (908, 4.6), (946, 7.6)): hit_at(bulb, a, a + 1.6, .9, -23, f, rng.uniform(-.3, .3), "fx", .6)
put("foley", lev(cut(ting, 0, .6, .001, .5), -30), 900, .05, al=onset(ting, .3))
put("amb", lev(cut(clap, 0, 8.5, .6, 3.0), -31), 905, -.2); put("amb", lev(cut(clap2, 0, 6.0, .5, 2.0), -33), 925, .25)
# --- S12 (988-1062): "Sir, I'll swap you" -> a laugh of applause, whip up, back to the trench
put("amb", lev(cut(clap, 2.0, 2.8, .15, 1.0), -27), 1050, .1)

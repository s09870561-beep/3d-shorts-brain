# Rough-but-complete sound for the leg preview. Tools and master chain come from the cactus v6 mix; cues are placed from a_ext.py / a_sec2.py (816 frames, voice v2).
# Real recordings first; the locked voice file is only read.   python mix_st2.py [tag]
import sys, os, json
TAG = sys.argv[1] if len(sys.argv) > 1 else "v2"
V6 = open("D:/3d shorts/cactus/audio/mix_cactus_v6.py", encoding="utf8").read()
def grab(a, b): i = V6.index(a); return V6[i:V6.index(b, i)]
top = grab("import numpy as np", "# ======================================================================================== S01")
for a, b in (('RT = "D:/3d shorts/cactus/"', 'RT = "D:/3d shorts/stitches/"'), ("NF = 894", "NF = 816"), ('EL = RT + "audio/sfx_el/"', 'EL = "D:/3d shorts/cactus/audio/sfx_el/"'), ("_temp/cactus_sd6/flow.json", "_temp/leg_v2/flow.json"), ('TAG = sys.argv[1] if len(sys.argv) > 1 else "v6"\n', "")):
    assert a in top, a; top = top.replace(a, b)
exec(top)
es = lambda f, a, b: easeio((f - a) / (b - a))
bzip = bank("c855775", 1.4, 9.0, dur=.05, th=-16, gap=.06, lo=700); lock = bank("c678254", .2, 1.7, dur=.05, th=-14, gap=.08); twig = bank("fs476831", 0., None, dur=.06, th=-20, gap=.03, maxn=20) + bank("fs476830", 0., None, dur=.06, th=-20, gap=.03, maxn=20); wetg = bank("fs412919", 0., None, dur=.09, th=-18, gap=.06)
def rip(fr, db=0., bus="hk"):
    """four tears, each a real tape/velcro rip with wet body"""
    for k, f in enumerate(fr):
        d = db + (0, -4, -3, 1.5)[k]; P(f, "c618541", d - 4, align="peak", t0=1.7 + .15 * k, d=.42, sp=(.85, 1.1, 1., .8)[k], bus=bus, hi=9000); P(f, ("flesh_rip", "c747203", "c800275", "flesh_rip")[k], d - 5, align="peak", bus=bus, hi=11000, d=.6, sp=(1., 1.1, 1., .88)[k]); P(f, "c177017", d - 7, t0=46.85, d=.45, align="start", hi=6000, bus=bus, sp=1.1 - .06 * k)
        hit(f, d - (3 if k in (0, 3) else 8), sub=k in (0, 3), bus=bus)
    P(fr[3] + 1, "ve:wet_tear", db - 5, align="peak", bus=bus); P(fr[3] + 4, "ve:ooze", db - 17, d=1.1, align="start", bus=bus)
# ---------------- S01: the thread is drawn out through twelve loops, then the cut takes the strain
pull = lambda f: es(f, 6, 19) * .42 + es(f, 18, 38) * .58
P(1, "ve:glove_rustle", -13, align="start", d=.5, bus="hk"); hit(1, -6, bus="hk"); P(1, "c540077", -9, align="peak", bus="hk", hi=4000)
vfollow("c862995", 1.5, 6, 39, pull, -8, rate=(1.2, 1.9), pw=.6, floor=.05, bus="hk"); vfollow("fs689720", .2, 6, 39, pull, -10, rate=(.9, 1.2), pw=.6, floor=.05, lo=700, bus="hk")
fl = np.arange(6, 39, .05); pv = np.array([pull(x) for x in fl]); loops = [float(fl[np.argmax(pv >= (i + .6) / 12.2)]) for i in range(12)]
grains(loops, bzip, -8, bus="hk", sp=(1.0, 1.5), spread=.15, ramp=np.linspace(-3, 1, 12)); grains(loops, wetg, -13, bus="hk", sp=(1.4, 1.8), spread=.1)
P(38, "c848519", -11, align="peak", sp=1.4, bus="hk", hi=9000); P(39, "fs523978", -19, align="peak", sp=1.5, pan=.5, bus="hk")
for f, d in ((42, -13), (48, -11), (53, -9), (57, -7)): beat(f, d, bus="hk")
P(45, "fs536187", -9, t0=0., d=.5, align="start", sp=1.0, bus="hk"); P(50, "ve:skin_creak", -9, align="start", bus="hk"); vfollow("fs876909", .05, 44, 61, lambda f: ein(seg(f, 44, 60)) ** .6, -8, rate=(.8, 1.3), floor=.15, hi=7000, bus="hk")
P(61, "fs523978", -10, align="start", rev=True, sp=.8, bus="hk") if False else None
mwhoosh(54, 66, "in", db=-9, low=-6)
# ---------------- S02
rip((61, 68, 80, 85), 0.)
P(100, "ve:tape_rewind", -4, align="start", hi=8000); rv = (BUS["hk"])[S(61):S(95)][::-1].copy(); rv = speed(rv, len(rv) / (S(110) - S(101))); rv = filt(rv, 300, "high"); put("fx", 101, rv, -5, 0., 0.); P(109, "c428336", -11, align="peak", sp=1.3, lo=250); mwhoosh(100, 113, "fast", db=-8, low=-7, drift=-.2)
# ---------------- S03: flick and catch
P(114, "c616859", -19, t0=1.55, d=.4, align="start", sp=1.2, hi=5000); P(123, "fs523978", -13, align="peak", sp=1.6, pan=-.2); P(123, "c517729", -11, align="peak", sp=1.5); P(129, "c616859", -23, t0=1.6, d=.3, align="start", sp=1.6, hi=6000)
P(134, "c517729", -2, align="peak", sp=1.05); P(134, "c540077", -6, align="peak", sp=.8, hi=3000); hit(134, -11, sub=False); P(136, "ve:shimmer", -18, align="start", sp=1., st=True, hi=11000); P(139, "c169853", -22, align="onset", st=True, d=1.2, lo=1500)
# ---------------- S04: back to day one; slack loops; five hard pulls
P(155, "ve:tape_rewind", -7, align="start", hi=8000); back = lambda f: es(f, 155, 171); vfollow("c51176", .45, 156, 172, back, -6, rate=(.9, 1.6), pw=.7, floor=.05, lo=500); mwhoosh(155, 175, "in", db=-10, low=-8, drift=.25); P(158, "c177017", -14, t0=46.8, d=.6, align="start", hi=5000)
P(179, "fs649982", -9, align="onset", hi=5000, sp=.85); P(180, "ve:ooze", -17, d=1., align="start"); P(184, "c862995", -14, t0=2.98, d=.7, align="start", sp=.9); P(197, "c862995", -13, t0=4.42, d=.5, align="start", sp=1.)
for k, f in enumerate((213, 218, 226, 230, 235)):
    P(f - 1, "c862995", -5 + .5 * k, t0=(1.54, 5.86, 2.98, 4.42, 7.30)[k], d=.28, align="start", sp=1.35 + .07 * k); P(f, "c855775", -7, t0=2.97, d=.16, align="onset", sp=1. + .06 * k); P(f + 1, "fs536187", -13, t0=0., d=.22, align="start", sp=1.3)
hit(213, -12, sub=False); hit(235, -6); P(235, "c266890", -8, align="peak", sp=1.1, hi=4000)
mwhoosh(246, 262, "heavy", db=-7, low=-5, drift=-.2); P(251, "fs649982", -13, align="onset", sp=.8, hi=5000); vfollow("c862995", 3., 251, 268, lambda f: es(f, 251, 267), -10, rate=(.8, 1.5), pw=.6, floor=.05, hi=7000); P(266, "fs515620", -12, align="onset", sp=.7, hi=3000)
# ---------------- S05: cells, the first fibre, the twist
for f, p in ((278, -.35), (284, .35)): P(f, "fs575333", -13, t0=.5, d=.55, align="start", pan=p, hi=6000); P(f + 4, "fs734835", -15, align="onset", sp=1.2, pan=p)
P(297, "fs523978", -14, align="peak", sp=1.5, pan=-.2); vfollow("c369915", .1, 296, 305, lambda f: eout(seg(f, 296, 304)), -15, rate=(1.2, 1.6), floor=.05, lo=900); P(304, "fs546086", -11, align="onset", sp=1.3, pan=.25); P(304, "c855775", -12, t0=2.97, d=.08, align="onset", sp=1.2, pan=.2)
tw = lambda f: es(f, 308, 330); vfollow("c862995", 1.5, 308, 331, tw, -6, rate=(.9, 1.3), pw=.6, floor=.1); vfollow("c130364", .3, 308, 331, tw, -15, rate=(1., 1.4), pw=.6, floor=.1, lo=300); P(328, "fs501015", -7, align="peak"); P(333, "c540077", -12, align="peak", sp=.8, hi=3500); hit(333, -13, sub=False)
mwhoosh(318, 354, "vent", db=-19); P(355, "ve:shimmer", -13, align="start", sp=.95, st=True, hi=12000); P(355, "c398496", -19, align="onset", st=True, d=1.4, lo=1200)
# ---------------- S06: the stitches leave; the single strand takes the load
mwhoosh(379, 398, "in", db=-12, low=-9)
for k in range(3): f = 391 + 4 * k; vfollow("c862995", 3., f, f + 14, lambda x, a=f: seg(x, a, a + 13) ** 2.2, -9, rate=(1.3, 2.1), pw=.6, pan=.2); P(f + 12, "fs253956", -12, align="onset", sp=1.2 + .1 * k, pan=.2)
P(409, "fs876909", -8, t0=4.0, d=.35, align="start", sp=.9, hi=5000); P(410, "fs649982", -12, align="onset", hi=3500, sp=.8); P(415, "fs792463", -11, align="onset", d=.5, sp=.7, hi=4000); P(415, "c862995", -9, t0=1.54, d=.5, align="start", sp=.8); P(415, "fs501015", -8, align="peak"); hit(415, -8); beat(415, -12)
for k in range(9): P(421 + 1.5 * k, "c593220", -19, align="peak", sp=1. + .09 * k, lo=1500, pan=(-1) ** k * .2, fo=.1)
P(436, "stat_pop", -2, align="peak", bus="pay"); P(436, "fs253956", -7, align="onset", sp=.9, bus="pay"); hit(436, -4, bus="pay"); P(437, "c678254", -12, t0=.82, d=.18, align="onset", sp=.9, bus="pay", lo=800)
P(443, "fs476831", -6, align="onset", sp=1.1); P(443, "c862995", -13, t0=1.54, d=.2, align="start", sp=1.5); P(456, "fs476831", -4, align="onset", sp=.9); P(456, "tip_snap", -10, align="peak"); P(456, "c862995", -12, t0=5.86, d=.25, align="start", sp=1.3); hit(456, -14, sub=False); P(454, "c170237", -15, align="onset", sp=.8, st=True, lo=900, fo=.6); P(462, "c862995", -16, t0=4.42, d=.6, align="start", sp=.7)
for f, d in ((440, -14), (458, -15), (474, -16)): beat(f, d)
# ---------------- S07: nine ratchet steps up, then the clamp
mwhoosh(480, 520, "vent", db=-16, drift=.3); sc_ = [1., 1.06, 1.12, 1.19, 1.26, 1.33, 1.41, 1.5, 1.59]
for k, f in enumerate((490, 493, 496, 499, 502, 505, 508, 511, 513)): P(f, "c319996", -9 + .5 * k, t0=.0, d=.09, align="onset", sp=sc_[k], bus="pay", lo=400); P(f, "fs882366", -11 + .5 * k, align="onset", sp=sc_[k], bus="pay"); P(f, "c862995", -15, t0=1.54, d=.14, align="start", sp=1.2 * sc_[k])
vfollow("ve:ooze", .1, 494, 516, lambda f: es(f, 494, 516), -17, rate=(.9, 1.2), floor=.1) if False else None; P(496, "ve:ooze", -17, d=.8, align="start"); hit(513, -2, bus="pay"); P(513, "fs501015", -4, align="peak", sp=.8); P(513, "c557378", -12, t0=.36, d=.4, align="start"); P(516, "ve:chime", -15, align="onset", st=True)
# ---------------- S08: frays, grab, slip, click
mwhoosh(534, 554, "in", db=-10, low=-9)
for f, s in ((549, 1.4), (555, 1.2), (560, 1.)): P(f, "fs476831", -7, align="onset", sp=s); P(f, "c683793" if False else "fs683793", -13, t0=0., d=.2, align="onset", sp=s); P(f + 1, "fs792463", -18, align="onset", d=.25, sp=1.3)
P(560, "fs575333", -12, t0=.5, d=.5, align="start", hi=6000); P(567, "fs546086", -9, align="onset"); vfollow("c862995", 5.8, 566, 578, lambda f: es(f, 566, 577), -7, rate=(.9, 1.2), floor=.1); P(581, "fs792463", -8, align="onset", d=.35, sp=1.1); P(581, "fs649982", -13, align="onset", sp=1.2)
P(586, "ve:shimmer", -13, align="start", sp=1.1, st=True); vfollow("c169853", .9, 586, 604, lambda f: es(f, 586, 604), -18, rate=(1., 1.5), floor=.3, lo=1200)
P(604, "fs882366", -3, align="onset", sp=1., bus="pay"); P(604, "c678254", -5, t0=.80, d=.25, align="onset", sp=1., bus="pay"); P(604, "ve:chime", -8, align="onset", st=True, bus="pay"); P(605, "c593220", -13, align="peak", sp=1.5); hit(604, -9, sub=False, bus="pay")
for k, f in enumerate((608, 612, 616, 620)): P(f, "fs253956", -14, align="onset", sp=1.2 + .15 * k, pan=(-.3, .3, -.1, .2)[k]); P(f, "c593220", -21, align="peak", sp=1.7 + .12 * k, pan=(.3, -.3, .1, -.2)[k])
# ---------------- S09: lights out, snaps, fifty years, the same rip
P(636, "ve:shimmer", -15, align="peak", rev=True, st=True, hi=6000); beat(626, -12, sp=.9); beat(634, -14, sp=.8)
P(640, "fs476831", -2, align="onset", sp=.9); P(640, "tip_snap", -6, align="peak"); hit(640, -7); P(640, "c862995", -12, t0=1.54, d=.2, align="start", sp=1.6)
for k in range(8): P(644 + 1.6 * k, ("fs476831", "fs476830")[k % 2], -8 - .6 * k, align="onset", sp=1.1 + .05 * ((k * 3) % 5), pan=(-.3, .3)[k % 2])
mwhoosh(642, 672, "heavy", db=-7, low=-6, drift=.25); vfollow("c862995", 3., 648, 665, lambda f: es(f, 648, 664), -12, rate=(1.4, .8), pw=.6, floor=.05, hi=7000); P(664, "c863467", -17, t0=.8, d=.8, align="start", lo=900)
for k, f in enumerate((680, 684, 687.5, 690, 692, 693.5, 695)): P(f, "fs476830", -17 + 1.2 * k, align="onset", sp=.7, hi=1600)
vfollow("fs876909", .05, 682, 697, lambda f: ein(seg(f, 682, 696)) ** .6, -15, rate=(.8, 1.3), floor=.15, hi=7000); P(686, "ve:skin_creak", -11, align="start"); beat(690, -14)
rip((697, 699, 701, 704), -4.5); BUS["hk"][S(716):S(718)] *= 1.
beat(716, -13, sp=.85); P(731, "flesh_rip", -7, align="peak", hi=9000, d=.5, sp=.8); P(731, "c618541", -10, align="peak", t0=1.8, d=.35, sp=.85, hi=7000); P(731, "c177017", -13, t0=46.85, d=.45, align="start", hi=6000, sp=.95); hit(731, -6); P(734, "ve:ooze", -15, d=1.1, align="start"); beat(742, -11, sp=.8); beat(757, -12, sp=.8)
# ---------------- S10: the orange
P(772, "fs877977", -16, align="start", sp=.6, hi=900); mwhoosh(780, 792, "fast", db=-8, low=-4, drift=-.3); P(786, "c616859", -14, t0=1.55, d=.4, align="start", sp=1.4)
P(794, "c517729", 0, align="peak", sp=1.0, bus="pay"); P(794, "c540077", -3, align="peak", sp=.8, hi=3500, bus="pay"); P(794, "fs515620", -13, align="onset", sp=1.2, bus="pay"); hit(794, -2, bus="pay"); P(797, "ve:chime", -9, align="onset", st=True, bus="pay"); P(804, "c169853", -20, align="onset", st=True, d=1.4, lo=1500); P(806, "ve:glove_rustle", -17, align="start", d=.4)
# ---------------- air outside, a soft wet bed under the skin
amb = grab("def loop_to", "def ir("); amb = amb.replace("S(200):S(331)", "S(256):S(656)").replace("S(122):S(192)", "S(176):S(246)"); exec(amb)
exec(grab("def ir(", "# ---------------------------------------------------------------- music"))
# ---------------- music: 13 bars over the loop
m_ = grab("SRC_BEAT0, SRC_BAR", "# ---------------------------------------------------------------- voice")
i0, i1 = m_.index("RIDE = ["), m_.index("pm = phb(mus)"); m_ = m_[:i0] + "RIDE = [0., -.5, 0., -1., -1., -.5, -1., -2., .5, .5, -1., -2., 1.]\n" + m_[i1:]
m_ = m_.replace("NS / SR / 15.", "NS / SR / 13.").replace("SEGS = [(0, 4, 16), (4, 2, 40), (6, 2, 42), (8, 4, 48), (12, 2, 44), (14, 1, 52)]", "SEGS = [(0, 3, 16), (3, 2, 40), (5, 2, 42), (7, 4, 48), (11, 1, 44), (12, 1, 52)]").replace("range(15)", "range(13)").replace("np.arange(15)", "np.arange(13)")
j0, j1 = m_.index("auto = env(["), m_.index("mus *= auto"); m_ = m_[:j0] + '''auto = env([(0, 1.3), (T(52), 1.2), (T(60), 0.), (T(61) - .01, 0.), (T(61), 1.05), (T(100), 1.0), (T(110), 1.1), (T(152), 1.1), (T(172), .95), (T(234), .95), (T(235), 1.15), (T(255), .9), (T(296), .9), (T(330), 1.1), (T(388), 1.05), (T(406), .5), (T(409), .10), (T(478), .10), (T(490), .8), (T(513), 1.3), (T(540), 1.1), (T(604), 1.15), (T(622), 1.05), (T(640), .5), (T(672), .55), (T(694), .5), (T(697) - .01, 0.), (T(730), 0.), (T(735), .85), (T(778), .95), (T(793), .05), (T(794), 1.35), (NS / SR, 1.3)])\n''' + m_[j1:]
m_ = m_.replace("S(263), S(281)", "S(101), S(110)"); exec(m_)
# ---------------- voice chain, mix, master
v_ = grab("vo, s0 = sf.read", "# ---------------------------------------------------------------- mix\n").replace("cactus_vo_LOCKED", "stitches_vo_v2_LOCKED"); exec(v_)
x_ = V6[V6.index("rms = lambda x: np.sqrt"):]; x_ = x_.replace("S(741):S(778)", "S(1):S(2)").replace("(1, 65, 239, 298, 409, 499, 834)", "(1, 61, 85, 235, 415, 436, 513, 697, 704, 794)").replace("cactus_mix_", "stitches_mix_"); exec(x_)

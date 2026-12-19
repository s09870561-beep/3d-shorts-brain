# Sound design reviewer: snowsniper Gate 2 (preview, ss_mix_v1)
Score: 6/10 vs studio benchmark. The technical delivery is clean: mono-safe, on loudness, no dead air, every hit synced. The drama is flat, though. The rifle shots and stat slams are no louder than the voice, and the hook isn't hotter than the body. About 43 whooshes sit level with the voice and carry the most low end in the mix.

All numbers below were measured on `audio/stems_v1` and `ss_mix_v1.wav`, using CPU python and ffmpeg. "Phone band" means 300 Hz-5 kHz summed to mono. "Re voice peak" means relative to the VO's p99.5 phone-band level, in 40 ms windows. The masking numbers come from `_temp/ss_snd/audit.py`, using the best of 4 bands at the 90th percentile.

## Blockers
- [f1-136 | S01-S04 hook] **The hook sound is weak. The user rejected this once already ("hook sound is very weak", veins lesson).**
  - Measured: non-voice phone-band level is -16.6 dB in the hook vs -15.9 dB in the body. The target is about +3 dB hotter than the body, and the hook is actually 0.7 dB quieter.
  - The "-40 °C" slam at f16 peaks at -14.4 dB re voice peak (target -1 to -5). The music is louder there than the hit: music -15.7, hero thud -21.0. The thud is a timpani C2 plus a sub, so phones play almost nothing of it.
  - The frost "races across the lashes" cracks at f12-21 are masked by 10-12 dB in every band. They sit on the fx bus, which gets a 10 dB carve plus 1.5 dB under speech.
  - The S04 crosshair lock at f117-121 is borderline: the ping's best band is -5.1 dB and the click is -2.2 dB.
  - Fix in `mix_ss.py`:
    - S01: add a phone-band body to the slam, `cue(167080, 16, -4, 0, .8, bus='hero', lo=150)`, and raise `thud(16, ...)` sat from .5 to 1.2.
    - Move the four `crack(...)` at f12-21 to `bus='hero'` at -10+k dB with lo=2500, so they sit above the "forty" vowels.
    - Put the S04 lock (`click(117)`, `ping(121)`, `thud(121)`) on the hero bus, with the ping going from -6 to -3.
    - Inside FR<137, use a 4 dB fx carve instead of 10 dB.
    - Re-measure: hook non-voice ≥ body +3 dB; f16 slam ≤ 5 dB under the voice peak.

## Major
- [f233, f376, f670, f833 | S07, S10, S17, S19] **The three rifle shots and the impact are not louder than the speech. The mix's own header says these are "the only loud things".**
  - Measured momentary loudness max: shot 1 -11.8, shot 2 -12.7, climax shot f670 -12.7, impact -12.2 LUFS. Speech momentary p90 is -12.8 LUFS. LRA 1.6.
  - Phone-band peaks re voice peak: -6.7, -8.4, -5.3 and -9.4 dB. The target is -1 to -5 dB, with the climax the highest.
  - There is no suck-out before the climax shot: the music ride is actually +1 dB at f660-668.
  - Fix:
    - `shot(233, -1)` → +2.
    - `shot(376, -1.5)` → +1.5.
    - `shot(670, 0)` → +3, plus a 0.25 s pocket before it: music ride -12 dB at f662-669 and `OUTD` wind -6 dB at f662-669.
    - Impact f833: `457528` from -2 to +2 dB, `49513` from -8 to -4 dB.
    - Check afterwards: M max at f670 ≤ -8 LUFS and the loudest in the reel, LRA ≤ 4, TP ≤ -1.5 (AAC adds about 1.3 dB).
- [whole reel | whoosh bus] **The whooshes carry more low end than the rifle shots.**
  - Measured whoosh stem level vs the hero stem: -47 vs -52 dB at 63 Hz, and -49 vs -60 dB at 125 Hz. Music is -61/-55 dB.
  - With about 43 moves, that sub energy fills the LUFS meter, so the normaliser pulls the hits down.
  - Fix: high-pass the whoosh bus at 110 Hz (`whoosh=flt(..., 'high', 110)`). Let the LOW layer through only for the f78 launch, the f137 reverse fly-through and the S18 crane. This frees about 1-1.5 LU for the shots above.
- [f137, f343, f447, f465, f613, f653, f691, f862 | many] **Whooshes sit level with words on phones.**
  - Measured per-word phone-band voice margin: median 9.4 dB, p10 2.7 dB, minimum -1.7 dB. With the whooshes removed, the median is 14.2 dB.
  - On these words the whoosh is equal to or louder than the voice: "the" f613 (+1.2 dB), "So" f465 (-0.1), "it." f343 (-0.3), "in" f447 (-0.2), "So" f137 (-2.1), "In" f691 (-1.7), and "You" in the climax line "You fire first" f653 (margin 1.9 dB).
  - The bus only gets `carve(B['wh'], 4)` (900 Hz-5 kHz, -4 dB). The vest lesson says that was not enough.
  - Fix:
    - `whoosh=carve(B['wh'], 14, 600, 5000) * db(-3*act)[:, None]` (the vest recipe).
    - `WTRIM` += {145: -3, 341: -3, 448: -3, 474: -4, 605: -4, 617: -3, 655: -3, 697: -3, 885: -3}.
    - Trim the white-out rush `cue(171255, 861, -10 ...)` to -14.
    - Target: median word margin ≥ 13 dB and worst word ≥ +3 dB. The whooshes stay at every move, as the user asked.
- [f574-582 | S15] **The glint payoff isn't heard. This confirms the caller's finding.**
  - Measured: `shine(574, +3)` is masked by -10 dB in all bands. Its phone-band level (-23.4 dB) is 8 dB under its own camera whoosh (-15.1 dB). `ping(575)` survives only above 5 kHz (+0.3 dB).
  - The word "flash" (f574-578) masks anything placed on it.
  - The glint in `s_shots.s15` is at full strength f574-578 and only half-decays by f600. That leaves room to use the gap f578-582 before "in".
  - Fix:
    - `ping(575, -2, 1.1)` → `ping(579, +1, 1.1, bus='hero')`.
    - Shine: lo from 1500 to 5000 Hz (above the "sh"), its peak moved to f579, +2 dB.
    - `WTRIM[574]` from -7 to -12.
- [f429-446 | S11] **The biggest flare in the reel so far is barely audible.**
  - Measured: the picture clips at f431-444. The shine's best band is -5.7 dB and the ping's -5.4 dB. In the phone band the music (-15.9 dB) is louder than the hero shine (-26.1 dB).
  - Fix:
    - Music ride at f428-446 goes from -4 to -8 dB.
    - `shine(433)` +3 dB with lo raised from 1500 to 4500 Hz.
    - `ping(433, -6, .9)` → `ping(433, -3, 1.2)`, so the higher pitch clears the voice formants.
- [f706, f761, f952, f993 | S18, S21, S22] **The stat and name pops are silent on phones.**
  - Measured phone-band peaks re voice peak: "100 DAYS" -17.2, "500+" -16.1, "SIMO HÄYHÄ" -15.3, "DEADLIEST" -15.0 dB.
  - `thud()` (timpani C2) plus the ZAZZ sub only reach 200-600 Hz. The f706 sub is masked at -19.5 dB.
  - Fix:
    - Add a mid-band slam to each pop: `cue(167080, f, -6, 0, .5, bus='hero', lo=250)`, or raise thud sat to about 1.5.
    - Target -4 to -6 dB re voice peak.
    - The 500+ roll's ticks already read (-2.3 dB), so keep them.
- [f1-10 + loop seam | S01/S22] **The music enters on the first syllable.**
  - Measured: `mus(387223, 0.0, 1, 671, fi=.01)` puts the music at -26 dBFS at f2, level with the voice (-25 dBFS) on "Mi-". The duck then pulls it down 20 dB by f10, which is an audible pump on the first word.
  - On replay the piano has faded to -98 dBFS at f1053, so the orchestra restarts cold on frame 1. Rule: nothing new on the first syllable.
  - Fix: ride f1 from -2 to -12 dB, ramping to 0 by f27 so the music blooms in the gap after "forty" (f26-37), together with the slam. Alternatively, start the source at a=.15 with fi=.25.

## Minor
- [f396-412 | S11] **The frost crackle on "fogs" is masked.**
  - Measured: `cue(369982, 400, -5 ...)` is masked by -8.4 dB in every band.
  - Fix: `bus='hero'`, -2 dB, lo raised from 1400 to 3000 Hz.
- [f362-369, f433, f762, f913, f993 | motif] **The triangle `349504` is the "enemy scope found you" motif, but it is used 15 times.**
  - It also plays on the ice sparkle, the stats, "war ends" and "deadliest", which wears the motif out.
  - Keep it for the glints and scope locks only: f72, 121, 298, 453, 575/579, 630. The slowed ring on "jaw" at f853 is a different sound; keep it.
  - Replace the rest with the stat slams above, and with `tick()` for the ice.
- [f670-691 | S17] **The planned "music cuts, then a single echo" isn't there.**
  - Measured: the slap-back at f679 sits under "first" and is masked by -10 dB.
  - Fix: for the climax shot only, move the slap to f686 (in the gap before "In", f691) at -8 dB with an LP at 2.5 kHz. That gives one lone echo across the clearing in the silence after the music cut.
- [f197-214 | S06] **The planned "music thins for a beat" on "No cloud" is missing.** There is no ride key there. Fix: ride -8 dB at f197-214, back to 0 by f222.
- [f862-927 | S20] **The planned distant church bells and icicle drip are missing.** "The day the war ends" has no sound of peace.
  - Fix: add a CC0 church-bell recording at f903, -16 dB, LP 3 kHz, through the bedroom IR. Check the licence first; it is not in the kit.
  - Add an icicle drip at f880 and f920 at -18 dB.
- [f229-233, f372-376, f666-670 | shot()] **The shot recordings bring pre-roll before the crack, which softens all three transients.**
  - Measured: the hero stem is at -29 to -31 dBFS for 3-4 frames before the shot peak (-18 dBFS at f233). The sources are `49513`, which starts at its own room tone, and `238916` at a=.70, which carries the previous shot's tail.
  - Fix: `49513` a from 0 to .125; `238916` a from .70 to .775.
- [f326-345 | S09] **Taste:** `434144` "Drink pour" may have a rising fill resonance (a glass filling), not water soaking into snow. Check it by ear. If it rises in pitch, LP it at 2.5 kHz or swap in a water-on-snow recording.
- [gaps, whole reel | music] **The music duck barely changes level.**
  - Measured music level in the phone band: -16.8 dB re voice while speaking, -16.0 dB in gaps. The house target is about -15 while speaking and about -9 in gaps, so the gaps feel thin on phones.
  - Fix: `K_MU` +6, duck above 280 Hz from -5.5 to -11.5 dB, duck below 280 Hz from -2.5 to -5 dB.
- [sync note] **The preview has identical frame pairs** (e.g. f669 = f670 in frames.csv), so picture sync was verified only to ±1 frame. All hits land within 1 frame of their picture events. Re-check the S10 flash (picture f377 vs cue f376) and the S17 flash (picture f671 vs cue f670) on the final frames.

## Keep (max 3 lines)
- Mono and phone translation are clean: L/R correlation 0.996, 0.0 dB mono loss at all 22 hits, no anti-phase sources. Loudness is -14.8 LUFS, TP -2.6 dBTP (AAC-safe), with no dead air (the non-voice floor never drops below -41 dBFS).
- The music stops hard on "first" (f671) and on the impact (f834), and the hospital stays music-free until the piano. The slowed triangle ring on "jaw", the wind/time-lapse/room-tone bed, and real CC0 recordings only (no banned IDs) all work.
- Every hit is within 1 frame of its picture event, and there is a designed whoosh on every camera move. Keep both, and only re-level them.

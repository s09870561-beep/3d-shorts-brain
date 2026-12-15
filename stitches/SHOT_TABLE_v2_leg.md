# Stitches: shot table v2, leg version (2026-12-11)

Replaces the arm version (`SHOT_TABLE_v1.md`). Same locked voice, same script, 780 frames at 30 fps. Built straight to a half-size preview at the user's request.

**The idea, now on a leg.** A man balances an orange on his raised foot. Flexing to hold it is what rips the wound. He flicks it up and catches it. It is missing in old age, and on the last word it falls back onto the foot.

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| **S01** "When your stitches come out, your wound can" | 1-60 | Home, then medium | 60 | Push from the whole lower leg to the calf | Ease in-out 1-28; creep to 52; lean back 53-56; snap push 57-63 | A gloved hand draws the thread out; it slides through all 12 loops, top to bottom (6-38). Seam turns white, calf tightens |
| **S02** "rip right back open." | 61-109 | Rip | 60 | Land, hold, get pulled back | Land 63-67; creep to 100; pull back 101-111 | Tear in four hits: 61, 68, 80, 85. Shake on each. The rip runs backwards 101-109 |
| **S03** "Most people think it's healed." | 110-154 | Home | 60 | Slow creep | Linear | Foot dips, flicks the orange up at 123, catches it on "healed" (134) |
| **S04** "But stitches don't heal you, they just hold the edges shut." | 155-256 | Thread level, looking up the leg | 60 | Swoop down; slide; dive into the skin | Ease in-out 155-174; slide to 212; locked to 246; dive 247-256 | Thread flies back in, the cut opens under slack loops. Pulled tight from the bottom up at 213, 218, 226, 230, 235 |
| **S05** "Underneath, your cells are weaving a rope..." | 257-379 | Section, then macro | 60 | Rise out of the skin, drop in front of the slice, follow the first fibre, push to the rope | Ease-out to 276; ease in-out 296-354; drift to 379 | Closed on top, hollow below. Cells crawl out (278), throw a fibre (296), it twists into a rope (309-330) and is hauled tight (318-328) |
| **S06** "And after two weeks, it's at less than ten percent" | 380-479 | Section | 60 | Pull back, then lock | Ease-out 380-397; creep | Stitches slide out (391-412), sides spring apart (409), the strand takes the load (415). Nine ghost strands draw on; **<10%** pop (436) |
| **S07** "It takes months to get strong," | 480-534 | Section, orbiting | 60 | 27-degree orbit | Ease in-out 480-520; settle | Ghosts turn real at 490, 493 ... 513; the skin seals; the gap clamps on "strong" |
| **S08** "...keep repairing it using vitamin C." | 535-623 | Macro on the first strand | 60 | Push in, then drift | Ease in-out 535-553 | Strand frays (549, 555, 560); a cell grabs both ends; it slips (581); an orange bead rolls in and clicks at "C" (604); three more beads run along the other strands |
| **S09** "Run out, and even a fifty-year-old scar can open again." | 624-727 | Macro, then Rip | 60 | Hold; crane up through the skin; land on the S02 framing | Crane 643-672; locked to 714 | Bead fades, cell turns grey, strand snaps (640), neighbours follow. Old leg, silver scar. Tears 697-704 |
| **S10** "The fix is an orange." | 728-780 | Rip, then Home | 60 | Small tilt; whip back with the falling orange; settle | Tilt to 743; whip 750-761; settle | The orange falls past the lens (748-751) and wipes old leg to young leg; lands on the foot on "orange" (758). **780 = 1** |

**Post graphics:** single-word captions, time tags (DAY 14, DAY 1, DAY 14, MONTH 3, 50 YEARS LATER) and the yellow **<10%**.

**Scripts:** `scripts/leg/`: `a_setup.py` builds `leg_anim.blend`; `a_base.py`, `a_ext.py` (leg shots), `a_sec.py` (under the skin), `render_anim.py`, `render_all.sh`.

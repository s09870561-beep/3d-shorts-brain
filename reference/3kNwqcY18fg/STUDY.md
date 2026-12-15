# Study: "How a dragon would survive its own fire" (Dr. Tie, 3kNwqcY18fg)

18.98 M views, 742 K likes, 4.8 K comments, on a 55.1 K-subscriber channel. Uploaded 2026-11-06, read 2026-12-07.
1080x1920, 30 fps, 2,086 frames, 69.5 s. All frames are in `frames30/` (file f_0001 = frame 0).
How it was checked: metrics on every frame; by eye every 6th frame, plus every frame at transitions (`detail/`).

## Script (255 words, 3.7 words/s, longest gap 0.26 s)
| Time | Line | Job |
|---|---|---|
| 0.0 | If a dragon keeps fire burning in its belly, it cooks itself from the inside in one second. | Hook: the hero dies |
| 5.4 | So you don't store fire, you store fuel. | Fix 1 |
| 8.1 | You eat piles of rotting plants and let the bacteria in your gut turn them into methane, just like a cow. | How + real-world proof |
| 13.4 | But a cow's methane comes out in tiny burps, barely enough to light a candle. | Problem 2 |
| 17.3 | So you grow a second stomach, a sealed bag of muscle, and squeeze the gas in under pressure. | Fix 2 |
| 22.4 | But now you've got a belly full of explosive gas. One spark and you blow up. | Problem 3 (shown as a real explosion) |
| 27.0 | Except methane can't burn without oxygen. Pure gas sealed in a bag is completely safe, just like a fuel tank. | Reversal: no fix needed |
| 33.1 | It only becomes fire when it hits the air outside your mouth. | First fire breath, about halfway |
| 36.2 | So now you need a spark. So you grow a gland that drips a chemical that bursts into flame the second it touches air. | Fix 4, a wrong answer |
| 42.9 | But it touches air the moment it leaves the gland and your throat goes up in flames. | The fix fails |
| 46.8 | So you make your teeth out of iron, just like a Komodo dragon's teeth are coated in it. And you snap your jaws shut like striking flint. | Better fix + proof |
| 53.7 | Sparks fly right at the tip of your mouth. | Second fire breath |
| 55.8 | But now the flame races backward down the gas stream, straight into your throat. | Last problem |
| 60.1 | So you squeeze that stomach hard and blast the gas out faster than the flame can travel back, like a gas stove that only burns at the burner. | Fix reuses the stomach from fix 2 |
| 67.6 | The fire stays in front of your face. | Answers the hook, stop |

## Camera and transitions
- Zero hard cuts. Every detector hit is a whip, flash, light change or the end fade.
- One set. Cow, candle, Komodo and stove stand beside the dragon, and the camera whips to them and back.
- Eight fast whips at 7.9, 9.7, 12.4, 17.1, 48.8, 50.8, 64.8, 67.1 s. About 0.3-0.5 s each; seven tracked at 283-564 % of frame width/s peak, strong motion blur (9.7 s seen by eye, tracker lost it).
- Between whips: near-still slow push, about 1-10 % scale/s. About 65 % of frames moving (particles make this approximate).
- Resets hide inside moves: the dead dragon stands up healed in about 10 frames (f165-174) during a push-in; burnt skin heals f1401-1408 during a pan.
- Explosion: f786 blast fills belly, f787-788 white, white held about 13 frames with an expanding ring, next scene clear by f813.
- Ends on an 8-frame fade to black. No loop.

## Picture
- Cutaway window opens in the living animal over about 6 frames (f24-30), fire lights at f38, caption "BURNING" at f39.
- Flat dark-red interior, pink cut edge, striped stomach walls. Outside is muted brown/green, so the window is always the brightest, most saturated thing.
- Colour code: mint = gas, yellow/orange = fire, red = danger. Same code in particles, arrows, labels and bars.
- World light dims whenever we look inside or danger builds (sky blue to near black), and snaps back to daylight on the fix.
- Mean luma 65.9, but 5 s averages swing from 31 to 103. Crushed blacks 8.5 % average, up to 30 % at 60-65 s.
- Fire, gas and smoke are plain spheres that change size and colour. No simulation.
- Labels: 1-2 word pills (FUEL, METHANE, STOMACH 2, PRESSURE, NO OXYGEN, SAFE, FUEL TANK, GLAND, IRON, KOMODO DRAGON). One race bar (GAS vs FLAME, 62.4 s).
- Captions: one word, ALL CAPS, white with black outline, centred at 77.5 % height. Watermark at 89 %.

## Sound
- -12.5 LUFS, LRA 1.2 LU, true peak -0.7 dBFS. Nearly mono. No silence until the last frame.
- Low-end hits match the picture within about 1 frame: blast 26.23 s (picture 26.20), jaw snaps 51.30 and 52.00 s (picture 51.27 and 52.00).

## Weak points
- Low-poly trees with floating tiers; crude Komodo, stove and rock beside a detailed dragon.
- Particles look like balls; smoke is grey balls.
- Cutaway shows ragged edges and stray slivers at the belly.
- Very dark 56-64 s; dragon body nearly disappears.
- Captions cover the action at 26 s and sit low, near the Shorts UI.

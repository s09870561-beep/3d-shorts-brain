# Retention curves from YouTube Studio (read 2026-12-22)

Data: `retention_2026-12-22.json`, read live from Studio > Video insights > Engagement through Claude in Chrome. It holds the "Key moments for audience retention" curve (100 points per video), stayed %, % viewed and length for 15 Shorts. Script: `retention_analyze.py retention_2026-12-22.json`.

How to read the curve: on Shorts the curve starts above 100 % because replays count, so compare the **absolute** values between reels. The swipe decision happens in about the first second, faster than the curve's resolution (one point per ~0.4 s, and the first point is inflated by replays). Use the curve for the middle and the end, and "Stayed to watch" for the first second.

## 1. The middle is not what separates hits from flops

| Reel | Stayed % | Curve at 15 s | Curve at end | % viewed |
|---|---|---|---|---|
| Sniper | **84.4** | 92 | 76 | 91 |
| Splinter | **81.0** | 85 | 73 | 88 |
| Stitches | **80.0** | 87 | 62 | 92 |
| Jack Lucas | 75.4 | **99** | 69 | 97 |
| Fire breathing | 72.7 | 92 | 75 | 92 |
| Rip current | 73.8 | 86 | 51 | 84 |
| Ingrown | 74.0 | 80 | 60 | 85 |
| DNA | 73.2 | 79 | 49 | 85 |
| Bee | 74.0 | 77 | 60 | 79 |
| Cactus | 75.7 | 75 | 56 | 82 |
| Veins | 76.2 | 72 | 57 | 77 |
| Blister | 75.6 | 72 | 56 | 75 |
| Free-fall | 68.8 | 72 | 64 | 78 |
| Vest | 78.6 | 69 | 52 | 74 |
| Skin tag | 61.4 | 68 | 37 | 73 |

- Lucas and fire breathing hold viewers as well as or **better than** the sniper once people stay. Their story works, and they still stalled. **The reach decision is made in the first second.**
- So the first second (frame 1, first sound/word, the title shown in the feed) gets the most effort. A better middle or sound mix won't move stayed %.

## 2. Two second-order leaks (affect % viewed, worth fixing cheaply)

1. **Cliff at 4-8 s.** Biggest 2-second drop after 3 s: the hits lose 9.5-11.7 points. Vest -20 (6-8 s), free-fall -19.8 (5-7 s), skin tag -18 (4.5-6.5 s), DNA -17 (4-6 s), cactus -16 (4-6 s). That's where the hook's promise is answered too early, or a diagram/cutaway replaces the real-world picture. Keep the real-world picture and an unanswered question running until ~8 s.
2. **Endings that people leave.** Loss in the last 2.5 s: DNA -17, skin tag -16, rip -14.5, stitches -8.8, cactus -8.2. Sniper 0, splinter -1, vest 0. End on the payoff line itself, with no tail of picture or music after it.

## 3. A theory this data rules out

- **"The feed shows new reels to returning viewers, and they swipe more."** Stitches passed 80 % with only 48 % new viewers (51 % casual). The breakout reels show 89-96 % new viewers *because* they broke out, not before. Watch behaviour on the others: skin tag 66 % new, ingrown 55 %, vest 55 %, Lucas 74 %.

## 4. Scope (Hathcock) at 17 h

Stayed **76.1 %**, 45.3 k views, average view duration 0:26 of 0:32, 96.2 % from the Shorts feed, top search term "carlos hathcock". Its opening was built calm (hook_motion 7.9, in the hits' range) in the sniper lane. Re-read on 12-23 when it reaches 48 h, together with its retention curve (Studio takes up to 2 days to process it). If it ends under 78 %, a calm hook is not enough by itself. The remaining difference between hits and flops is then the **topic question in the first line and title**: all three hits open on a paradox about something everyone knows ("aims at empty sky", what your body does to a splinter, stitches don't heal you).

## How to repeat this read

Claude in Chrome, Studio tab: open `studio.youtube.com/video/<id>/analytics/hub_engagement` and extract the SVG that has `%` axis labels and `path.line-series`. Map y through the `%` tick labels. If the page lands on Overview, click the Engagement tab. `get_page_text` returns nothing on Studio, so read `document.body.innerText` instead.

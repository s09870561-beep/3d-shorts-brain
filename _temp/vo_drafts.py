scripts = {
"bunker_v2": """If you dig a trench in your backyard to survive a nuclear bomb,
you have a shelter.
But radioactive dust falls from the sky and lands right on you.
So you lay old doors across the top and pile one meter of dirt on them.
That one meter blocks almost all the radiation.
But the entrance is a straight hole, and radiation shines straight in.
So you dig the entrance with a sharp turn.
Radiation travels in straight lines, so it can't follow you around the corner.
This is a dogleg entrance.
But with your whole family packed inside, the air gets hot and stuffy.
So you run a pipe up to the surface and bend its end down.
Then you swing a wooden frame with plastic flaps back and forth.
It pushes fresh air through the shelter with no power at all.
This is a hand air pump.
But it is pitch black, and the batteries die on day two.
So you push a wick into a jar of cooking oil.
It burns for hours.
But anyone walking past can see the hole in your lawn.
So you hide the entrance under a garden shed.
But you can't go outside for water.
So you dig a pit, line it with plastic, fill it up and cover it.
And that bent air pipe is not a mistake.
Radioactive dust is heavy like sand.
It falls down, so it can't climb up into the pipe.
Add bunk beds, a shelf of canned beans,
and a dog who has already claimed the bottom bunk.
Congratulations, you have built a backyard fallout shelter.""",
"derinkuyu": """If you dig into soft volcanic rock to hide from raiders,
you have a hideout.
But the raiders simply walk in after you.
So you carve a giant stone wheel that rolls across the tunnel.
It weighs as much as a horse, but one person inside can roll it shut.
It can only be moved from the inside.
This is a rolling stone door.
Every level gets its own, so raiders must break through again and again.
But deep in the rock the air runs out and your lamps die.
So you carve a shaft straight up to the surface.
This is an air shaft.
You carve more than fifty of them, and the air stays cool all year.
But raiders could poison your well from above.
So you dig the well from inside, deep down,
and never let it reach the surface.
Now they cannot touch your water.
But your animals are still outside.
So you carve stables on the top level and bring them down with you.
Then you dig deeper, level after level,
with kitchens, wine presses and a chapel,
until the city is eighty-five meters deep
and twenty thousand people can hide inside.
And those tunnels are not narrow and low by mistake.
Raiders have to crawl in one at a time, bent over,
straight toward you.
Add a tunnel to the next city, eight kilometers away,
and a goat who refuses to go down the stairs.
Then everyone leaves, and the city is forgotten for centuries,
until a man knocks down a wall in his house.
Congratulations, you have built Derinkuyu.""",
}
for k, s in scripts.items():
    lines = [l.strip() for l in s.splitlines() if l.strip()]
    t = 0; W = 0; print("=====", k)
    for l in lines:
        n = len(l.split()); d = n / 4.0; print(f"{t:5.2f}-{t+d:5.2f} {n:2d}w {l}"); t += d + 0.05; W += n
    print("words", W, "speech", round(t, 1), "s  clauses", len(lines))
    open(rf"D:\3d shorts\_temp\{k}_vo.txt", "w", encoding="utf8").write("\n".join(lines) + "\n")

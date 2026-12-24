# OOPSULARITY

You are a raccoon in a hoodie, some random nobody with zero clue. You found a toaster that talks. You are now,
apparently, an AI company. Scramble from the bins behind a kebab shop to a frontier AI lab, and then to an actual
singularity, in many small steps, without ever understanding what you are doing.

Browser game (static files, three.js, no build step), phone first, also mouse. The camera looks down at a
diorama; you tap things and the raccoon sprints there. You drag cables with a finger.

**It is an original game.** Own characters, art, words and music. The look is a handmade toy diorama: chunky
bevelled shapes, warm tungsten light in a teal night, visible tape and cardboard, everything scavenged and
slightly wrong. Not neon cyber, not clean sci-fi, no bean-shaped people, no real brands.

## Palette
night `#16323a` · teal `#2f7f7a` · mint `#9fe0c4` · cream `#f6e7c8` · mustard `#f0b13c` · tomato `#e4572e` ·
brick `#a6452f` · cardboard `#c69664` · plum-grey `#4b3f4e` · ink `#241f29` · tape silver `#b9c0c4`
Screens and LEDs glow mint, mustard or tomato.

## Conventions
- Metres, glTF Y-up. Grid cells are 1x1 m, floor at y=0. Things face +Z in glTF (towards the viewer; -Y in Blender).
- The camera sits at roughly +X+Z, 35-50 degrees up, and can turn about 40 degrees each way. Rooms only have
  walls at the back (-Z) and left (-X).
- Everything is made by scripts in `tools/`, so anyone can re-run them. Small downloads matter: it is a phone game.
- Blender is the Python module (`pip install bpy`, 5.3): `python tools/blender/<script>.py`.

## Places (cols x rows, centred on the origin)
1. `alley` 7x6: behind the bins of a kebab shop, night, rain puddles, warm back-door light
2. `laundry` 9x8: back room of a tired laundromat
3. `pool` 12x10: drained municipal swimming pool, you build on the pool floor
4. `ferry` 13x10: the car deck of a ferry that last sailed in 1998, sea on all sides
5. `lab` 14x10: the real frontier lab, everything finally expensive, still held together with tape
6. `moon` 14x12: a crater, a very homemade base, Earth in the sky

## Crumb, the AI
Lives in whatever kitchen appliance is big enough: toaster, microwave, washing machine, fridge, a totem of
fused appliances, and finally a floating ball of all of them. Its face is drawn by the game on its screen.

## Brains
This is the heart of it: Crumb goes from slightly dumber than a brick to a singularity, and you should feel every step.
Each of the 12 brains multiplies every think in the building (`BRAINS` in `data.js`), so one training run is worth more
than a room full of machines, and prices grow to match. Each brain also learns to do one thing by itself, changes its
face, has more thoughts circling its head, and answers the same seven questions better than the last one. It babbles up
to brain 2, writes in small letters up to 4, is cleverer than the raccoon from 5, and knows what happens next from 9.

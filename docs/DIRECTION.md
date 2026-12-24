# OOPSULARITY

You are a raccoon in a hoodie, some random nobody with zero clue. You found a toaster that talks. You are now,
apparently, an AI company. Scramble from the bins behind a kebab shop to a frontier AI lab, and then to an actual
singularity, in many small steps, without ever understanding what you are doing.

Browser game (static files, three.js, no build step), phone first, also mouse. The camera looks down at a
diorama; you tap things and the raccoon sprints there. You drag cables with a finger.

**It is an original game.** Own characters, art, words and music. The look is a handmade toy diorama: chunky
bevelled shapes, visible tape and cardboard, everything scavenged and slightly wrong. No bean-shaped people, no real
brands. **Every place is its own world**: own time of day, own colours, own menus, own music, own thing to play with.
How everybody talks is in [VOICES.md](VOICES.md).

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
If you shrink a screenshot to a stamp you should still know where you are.

| | grid | light and colour | menus look like |
|---|---|---|---|
| `alley`, behind the bins | 7x6 | rainy night, violet-blue dark, pink and green kebab neon on wet ground | cardboard and marker |
| `laundry`, back room | 9x8 | bright pastel morning: bubblegum pink, white, mint, soap bubbles | wash labels, gingham |
| `pool`, drained lido | 12x10 | hot blue noon: white tiles, sky blue, lemon yellow, striped green lawn around it | pool signs and tiles |
| `ferry`, last sailed 1998 | 13x10 | sunset: burning orange sky, purple sea, navy and red hull, long shadows | tickets and navy stripes |
| `lab`, the real one | 14x10 | spotless white and pale grey, one electric blue, and a raccoon's mess in it | clean glass, thin type |
| `moon`, a crater | 14x12 | black sky, hard white sun, grey dust, orange foil | green-on-black mission control |

## Crumb, the AI
Lives in whatever kitchen appliance is big enough: toaster, microwave, washing machine, fridge, a totem of
fused appliances, and finally a floating ball of all of them. Its face is drawn by the game on its screen.

## Brains
This is the heart of it: Crumb goes from slightly dumber than a brick to a singularity, and you should feel every step.
Each of the 12 brains multiplies every think in the building (`BRAINS` in `data.js`), so one training run is worth more
than a room full of machines, and prices grow to match. Each brain also learns to do one thing by itself, changes its
face, has more thoughts circling its head, and answers the same seven questions better than the last one. It babbles up
to brain 2, writes in small letters up to 4, is cleverer than the raccoon from 5, and knows what happens next from 9.

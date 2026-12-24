# Oopsularity

**Play: https://mettslop.github.io/oopsularity/**

![A ferry full of taped-together computers](docs/share.jpg)

You are a raccoon in a hoodie. You were looking for dinner behind a kebab shop and found a toaster that talks.
Scramble from the bins to a frontier AI lab, and then to an actual singularity, without understanding any of it.

- Buy "computers", drag the cables, keep them cool, do not ask where the trolley came from.
- Repair things properly, or tape them. Tape is quick. Tape is also why things break.
- Give Crumb something to read, press the button and watch a graph you don't understand. It starts out slightly
  dumber than a brick (IQ 2). Every training run multiplies everything, and at some point it stops needing you.
- Invent apps, read the reviews, climb the Chart past nine other AIs.
- Answer the door. Somebody always wants something.
- 35 company steps, six places, 41 machines, four colleagues, one shark, six endings and a fridge full of magnets.

Works on phones and computers. Tap things and the raccoon runs there. Drag to look around, pinch to zoom.

## Working on it
Static files and three.js, no build step: `node tools/serve.mjs`, then open http://localhost:8080.

| | |
|---|---|
| `src/data.js` | every number |
| `src/lines.js`, `apps.js`, `rivals.js`, `visits/`, `gigs/` | every joke |
| `src/people.js` | who talks how: names, voices, the look of each message |
| `src/toys.js`, `toycards.js` | the one thing you can only do in each place |
| `src/sim.js` | the rules, without graphics |
| `src/world.js`, `backdrops.js` | the 3D side, and what's around each room |
| `css/places.css`, `voices.css`, `toys.css` | each place's own look, each person's own card |
| `src/ui.js`, `sheets.js`, `shows.js`, `moments.js` | interface, menus, big moments, endings |
| `tools/blender`, `tools/audio` | scripts that make all models, bakes, music and sounds |
| `test/bot.mjs` | plays the whole game in seconds, for balancing |
| `test/tour.mjs` | opens every menu in a busy room and takes pictures |
| `test/train.mjs`, `test/smart.mjs` | one training run, and Crumb with every kind of brain |

`docs/DIRECTION.md` says what it should feel like, `docs/VOICES.md` how everybody talks. Original characters, art, writing and music; `lib/` is three.js (MIT),
fonts are open (OFL or Apache, see `assets/font/LICENSE-*`).

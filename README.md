# Oopsularity

**Play: https://mettslop.github.io/oopsularity/**

You are a raccoon in a hoodie. You were looking for dinner behind a kebab shop and found a toaster that talks.
Scramble from the bins to a frontier AI lab, and then to an actual singularity, without understanding any of it.

- Buy "computers", drag the cables, keep them cool, do not ask where the trolley came from.
- Repair things properly, or tape them. Tape is quick. Tape is also why things break.
- Train Crumb with three unlabelled knobs. One of them is not connected to anything.
- 23 company steps, five places, four colleagues, one shark, four endings.

Works on phones and computers. Tap things and the raccoon runs there. Drag to look around, pinch to zoom.

## Working on it
Static files and three.js, no build step: `node tools/serve.mjs`, then open http://localhost:8080.

| | |
|---|---|
| `src/data.js`, `src/lines.js` | every number, every joke |
| `src/sim.js` | the rules, without graphics |
| `src/world.js` | the 3D side |
| `src/ui.js`, `src/moments.js` | interface, minigames, endings |
| `tools/blender`, `tools/audio` | scripts that make all models, bakes, music and sounds |
| `test/bot.mjs` | plays the whole game in seconds, for balancing |

`docs/DIRECTION.md` says what it should feel like. Original characters, art, writing and music; `lib/` is three.js (MIT),
fonts are Darumadrop One and Rubik (OFL).

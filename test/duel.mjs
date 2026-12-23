// node test/duel.mjs : can clumsy hands win the switch-on games? Reaction delay in seconds, win rate over 200 tries.
globalThis.window = globalThis; const { GAMES } = await import('../src/ignite.js');
for (const kind in GAMES) for (const lag of [.12, .25, .4]) {
  let win = 0, time = 0; for (let n = 0; n < 200; n++) { const G = GAMES[kind](), P = { down: false, hit: false, x: 320, y: 320 }, hist = []; let lives = 3, p = 0, t = 0, say = '', cool = 1; const g = new Proxy({}, { get: (_, k) => () => { }, set: () => true });
    while (p < 1 && lives > 0 && t < 120) { const dt = 1 / 60; t += dt; let see = {}; G.draw(new Proxy({}, { get: (_, k) => (...a) => { if (k === 'arc' && a[2] === 46) see.hole = a; if (k === 'arc' && a[2] === 60) see.sun = a; if (k === 'rotate') see.rot ??= a[0]; if (k === 'lineTo') see.line ??= a; }, set: () => true }), t, P); see.say = say; hist.push(see); const s = hist[Math.max(0, hist.length - 1 - (lag * 60 | 0))]; P.hit = false;
      if (kind === 'donut') P.down = s.say.includes('squeeze') || (s.say === 'steady...' && Math.random() < .5 ? P.down : s.say.includes('let go') ? false : (t * 60 | 0) % 24 < 11);
      if (kind === 'maybe') P.down = !/careful|normal/.test(s.say);
      if (kind === 'hole' && s.hole) { P.down = true; P.x = s.hole[0]; P.y = s.hole[1]; }
      if (kind === 'flinger' && s.line && s.sun && (cool -= dt) < 0) { const now = hist.at(-1), a = Math.atan2(now.line[0] - 320, 560 - now.line[1]), b = Math.atan2(now.sun[0] - 320, 560 - now.sun[1]); if (Math.abs(a - b) < .08 + lag * .35 * Math.random()) { P.hit = true; cool = 1.2; } }
      p = Math.max(0, p + G.step(dt, t, P, () => lives--, m => say = m, p)); } if (p >= 1) { win++; time += t; } }
  console.log(kind.padEnd(8), 'lag', lag, 'wins', win / 2 + '%', 'avg', (time / Math.max(1, win)).toFixed(0) + 's'); }

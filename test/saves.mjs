// node test/saves.mjs folder : loads old saves (json files) and plays a minute with each
import fs from 'fs'; import { Sim } from '../src/sim.js'; import { STAGES, ITEMS } from '../src/data.js';
const L = Object.fromEntries(fs.readdirSync(new URL('../assets/env/', import.meta.url)).filter(f => /json$/.test(f)).map(f => [f.slice(0, -5), JSON.parse(fs.readFileSync(new URL('../assets/env/' + f, import.meta.url)))])); L.ferry ||= L.pool;
for (const f of fs.readdirSync(process.argv[2]).filter(f => /^save_.*json$/.test(f)).sort((a, b) => parseInt(a.slice(5)) - parseInt(b.slice(5)))) {
  const old = JSON.parse(fs.readFileSync(process.argv[2] + '/' + f)), from = old.stage, n = old.items.length, sim = new Sim(old, L), s = sim.s, ev = {}; sim.on = e => { ev[e] = (ev[e] || 0) + 1; };
  const bad = []; for (let i = 0; i < 600; i++) sim.tick(.1); const flat = JSON.stringify(s, (k, v) => typeof v === 'number' && !isFinite(v) ? 'BAD' : v); if (flat.includes('"BAD"')) bad.push('broken number: ' + flat.match(/"[^"]*":"BAD"/g).slice(0, 4)); if (s.items.some(i => !ITEMS[i.id])) bad.push('unknown item'); if (s.items.length < n && !s.autoN) bad.push('lost items');
  console.log(from + 1, '->', s.stage + 1, STAGES[s.stage].title, s.place, 'brain' + s.brain, 'rank' + sim.rank, 'overtakes ' + (ev.passed || 0), 'thinks ' + sim.tps.toExponential(1), bad.length ? 'PROBLEM ' + bad : 'ok');
}

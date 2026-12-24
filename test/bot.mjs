// Plays the game without graphics and prints when each step was reached. node test/bot.mjs [skill 0..1] [runs]
import { Sim, newState } from '../src/sim.js';
import { trayCost, ITEMS, STAGES, STAFF, PLACES, staffUp, SKILLS } from '../src/data.js';
import { APP_KINDS, PAIRS } from '../src/apps.js';
import fs from 'fs';
const L = {}, dims = { alley: [7, 6], laundry: [9, 8], pool: [12, 10], ferry: [13, 10], lab: [14, 10], moon: [14, 12] };
for (const k in dims) {
  const f = new URL(`../assets/env/${k}.json`, import.meta.url), [cols, rows] = dims[k];
  L[k] = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f)) : { cols, rows, blocked: [], crumb: [0, 0], door: [cols / 2, 0], outlets: [[-cols / 2, .4, 1], [1, .4, -rows / 2]] };
}
const skill = +(process.argv[2] ?? .6), runs = +(process.argv[3] ?? 1), verbose = runs === 1;
const fmt = t => `${t / 60 | 0}:${String(t % 60 | 0).padStart(2, '0')}`;
for (let run = 0; run < runs; run++) {
  const S0 = newState(), at0 = process.argv[5]; // start in the middle: a typical save on the day it moves in
  if (at0) Object.assign(S0, { place: at0, seen: {} }, { laundry: { stage: 7, brain: 3, cash: 4500, staff: { pigeon: 2 }, skills: { words: 2, numbers: 1, people: 1, bluff: 1 } }, pool: { stage: 13, brain: 5, cash: 4e5, staff: { pigeon: 3, capybara: 2 }, skills: { words: 3, numbers: 2, people: 2, bluff: 2 }, passed: ['daveai', 'inky'] }, ferry: { stage: 19, brain: 7, cash: 9e6, staff: { pigeon: 3, capybara: 3, goose: 2, possum: 2 }, skills: { words: 5, numbers: 3, people: 3, bluff: 2 }, passed: ['daveai', 'inky', 'dingaling', 'goodboy'] }, lab: { stage: 24, brain: 8, cash: 1.4e8, staff: { pigeon: 3, capybara: 3, goose: 3, possum: 3 }, skills: { words: 5, numbers: 5, people: 3, bluff: 3 }, passed: ['daveai', 'inky', 'dingaling', 'goodboy', 'nana', 'brian'] }, moon: { stage: 30, brain: 10, cash: 1.5e9, staff: { pigeon: 3, capybara: 3, goose: 3, possum: 3 }, skills: { words: 7, numbers: 5, people: 5, bluff: 3 }, passed: ['daveai', 'inky', 'dingaling', 'goodboy', 'nana', 'brian', 'orb', 'ultra'], mega: { donut: { paid: 2e8 }, maybe: { paid: 4e8 } } } }[at0]);
  const sim = new Sim(S0, L), s = sim.s, log = [], n = {};
  let last = ''; sim.on = (e, a, b) => {
    if (e === 'tick') last = a[2]; n[e] = (n[e] || 0) + 1; if (e === 'incident') n[a.kind] = (n[a.kind] || 0) + 1;
    if (e === 'stage' || e === 'singularity') log.push(`${fmt(s.t)} +${fmt(s.t - (sim.lastStage || 0)).padStart(5)} ${String(s.stage + 1).padStart(2)} ${a?.title || 'SINGULARITY'}  $${Math.round(s.cash)} ${sim.tps | 0}T brain${s.brain} items${s.items.length} hype${s.hype | 0} inc${s.incidentsDone} rank${sim.rank}(${sim.points}) users${Math.round(sim.users).toExponential(0)} skills${Object.values(s.skills).join('')} flow${Math.round(s.flow * 60)}/m  last: ${last}`), sim.lastStage = s.t;
    if (e === 'call') { sim.calling = false; setTimeout; sim.pitchDone(Math.random() * .5 + skill * .5); }
  };
  let wait = 0; const inc = {}, at = {}; let dt = .25; const room = () => Math.max(0, ...Object.values(sim.net).map(x => x.cap - x.load));
  const T0 = Date.now(); const upto = +(process.argv[4] ?? 99); sim.rebase(); while (!s.over && s.stage < upto && s.t < 4 * 3600 && Date.now() - T0 < (process.env.SECS || 50) * 1000) {
    dt = s.stage > 12 ? .5 : .25; sim.tick(dt); if (sim.use) for (const k in sim.use) inc[k] = (inc[k] || 0) + sim.use[k] * dt; wait -= dt; if (wait > 0) continue; wait = 3.5 - skill * 2;
    for (const i of sim.incidents) if (!sim.workers.raccoon.queue.length) sim.handle(i.id, Math.random() < .4);
    if (s.offers.length && s.gigs.length < sim.slots) { sim.accept([...s.offers].sort((a, b) => b.pay / b.work * sim.odds4(b.skill, b.need) - a.pay / a.work * sim.odds4(a.skill, a.need))[0].id); continue; }
    if (sim.visitor) { const v = sim.visitor.v; sim.answer(v, Math.random() * v.opts.length | 0); wait = 6; continue; }
    if (sim.appSlots) { const old = s.apps.find(a => a.v && !(a.left > 0) && a.nov < .45), worst = s.apps.length >= sim.appSlots && [...s.apps].sort((a, b) => a.stars - b.stars).find(a => a.v && a.nov < .75 && a.stars < (STAGES[s.stage].goals.some((g, i) => g[0] === 'stars' && !s.ticks[i]) ? 4 : 2.5)); if (worst) sim.killApp(worst.id); else if (old && !s.apps.some(a => a.left > 0)) sim.updateApp(old.id); if (s.apps.length < sim.appSlots && !s.apps.some(a => a.left > 0)) { const val = k => (s.book[k.join('+')] ?? 3 + (PAIRS[k.join('+')][0] - 1.5) * skill) + s.skills[APP_KINDS[k[0]].skill] * .3 + (Math.random() - .5) * 1.5, all = sim.appKinds().flatMap(k => sim.crowds().map(c => [k, c])).filter(([k, c]) => !s.apps.some(a => a.kind === k && a.crowd === c)).map(k => [val(k), k]).sort((a, b) => b[0] - a[0]).map(x => x[1]); sim.makeApp(...all[0]); wait = 8; continue; } }
    for (const src in sim.net) if (sim.stress[src] > .4) sim.shed(isNaN(src) ? src : +src);
    if (sim.canRead) sim.read(Object.keys(SKILLS).filter(k => s.skills[k] < 10).sort((a, b) => s.skills[b] - s.skills[a])[0]);
    if (sim.ready) { { const p = ['safe', 'usual', 'send'][Math.random() * 3 | 0], o = sim.roll(p); sim.trained(o, p, Object.keys(SKILLS).sort((a, b) => s.skills[b] - s.skills[a])[Math.random() * 2.5 | 0]); n['run' + o] = (n['run' + o] || 0) + 1; } const c = sim.traitChoices(); if (c[0]) sim.addTrait(c[0]); wait = 40; for (let i = 0; i < 100; i++) sim.tick(.25); continue; }
    const np = sim.nextPlace; if (np) { if (s.cash + s.items.reduce((a, i) => a + i.paid * .8, 0) * 0 >= PLACES[np].cost) { sim.moveOut(); } continue; }
    const loose = s.items.find(i => i.state === 'ok' && sim.needsFeed(i) && i.feed == null && !sim.incidents.some(n => n.uid === i.uid));
    if (loose) { const f = sim.bestFeed(loose.uid), N = f != null && sim.net[sim.root(f)]; if (N && N.cap - N.load >= sim.watts(loose)) { sim.plug(loose.uid, f); continue; }
      if (f != null) { const gens = Object.keys(ITEMS).filter(i => ITEMS[i].k === 'power' && sim.unlocked(i) && ITEMS[i].gen >= sim.watts(loose)).sort((a, b) => ITEMS[a].price - ITEMS[b].price), g = gens.find(i => sim.price(i) <= s.cash), sp = g && sim.freeSpot(g, sim.pos(loose)); if (sp) { sim.buy(g, sp.c, sp.r); continue; } sim.sell(loose.uid); continue; }
      // no hole for it: put a strip where a source is, near it. If that cannot work, sell it.
      const srcs = [...sim.outlets.map(o => o.id), ...s.items.filter(i => ITEMS[i.id].sockets && i.live).map(i => i.uid)].filter(x => sim.used(x) < sim.sockets(x)).sort((a, b) => Math.hypot(sim.srcPos(a).x - sim.pos(loose).x, sim.srcPos(a).z - sim.pos(loose).z) - Math.hypot(sim.srcPos(b).x - sim.pos(loose).x, sim.srcPos(b).z - sim.pos(loose).z));
      if (ITEMS[loose.id].k !== 'power' && srcs[0] != null && sim.unlocked('strip')) { const a = sim.srcPos(srcs[0]), b = sim.pos(loose), sp = sim.freeSpot('strip', { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 }); if (sp && sim.buy('strip', sp.c, sp.r)) { sim.plug(s.items.at(-1).uid, srcs[0]); continue; } }
      sim.sell(loose.uid); continue; }
    for (const id in STAFF) if (s.stage + 1 >= STAFF[id].at && (s.staff[id] || 0) < 3 && s.cash > staffUp(id, s.staff[id] || 0) * 1.5) sim.hire(id);
    const M = Object.keys(ITEMS).filter(i => ITEMS[i].k === 'mega' && sim.unlocked(i)); let saving = false;
    for (const id of M) { const it = s.items.find(i => i.id === id); if (!it) { if (s.cash >= sim.price(id)) { let sp = sim.freeSpot(id); if (!sp) { const w = ITEMS[id].w, d = ITEMS[id].d, bad = new Set((sim.L.blocked || []).map(b => b.join())); for (let i = 0; i < 4; i++) bad.add((sim.L.crumb[0] + i % 2) + ',' + (sim.L.crumb[1] + (i >> 1))); let b = null; /* clear the cheapest corner that is big enough */ for (let c = 0; c + w <= sim.L.cols; c++) for (let r = 0; r + d <= sim.L.rows; r++) { let ok = true; for (let i = 0; i < w * d; i++) if (bad.has((c + i % w) + ',' + (r + (i / w | 0)))) ok = false; const q = s.items.filter(i => { const [iw, id2] = sim.size(i); return i.c < c + w && i.c + iw > c && i.r < r + d && i.r + id2 > r; }), sum = q.reduce((a, i) => a + i.paid, 0); if (ok && !q.some(i => ITEMS[i.id].k === 'mega') && (!b || sum < b.sum)) b = { q, sum }; } b?.q.forEach(i => sim.sell(i.uid)); sp = sim.freeSpot(id); } if (sp) sim.buy(id, sp.c, sp.r, sp.rot); } saving = true; } else if (it.state === 'ok' && !it.on) { saving = true; const P = sim.nextPhase(it); if (!P) { if (Math.random() < .3 + skill * .6) { sim.turnOn(it.uid); s.hype = s.hype; } } else sim.startPhase(it.uid); } }
    if (s.items.some(i => i.id === 'flinger' && i.on) && s.trays < 40) { if (s.cash > trayCost(s.trays)) sim.fling(); saving = Math.random() < .5; }
    if (saving && Math.random() < .7) continue;
    const can = (k) => Object.keys(ITEMS).filter(i => ITEMS[i].k === k && sim.unlocked(i));
    const cool = id => { let b = null, bt = 1e9; const occ = sim.occupied(); for (let c = 0; c < sim.L.cols; c++) for (let q = 0; q < sim.L.rows; q++) if (!occ.has(c + "," + q) && sim.fits(id, c, q, 0) && (!ITEMS[id].watts || sim.socketNear(id, c, q, 0))) { const t = sim.warmth(id, c, q, 0) + Math.hypot(c - sim.L.cols / 2, q - sim.L.rows / 2) * .3; if (t < bt) { bt = t; b = { c, r: q, rot: 0, t }; } } return b && (b.t < 72 || s.items.length < 3) ? b : null; };
    const put = id => { const sp = ITEMS[id].heat ? cool(id) : sim.freeSpot(id); if (sp && sim.buy(id, sp.c, sp.r, sp.rot)) { return true; } return false; };
    const comp = can('compute').sort((a, b) => ITEMS[b].t - ITEMS[a].t), best = comp.find(i => sim.price(i) <= s.cash);
    const hot = s.items.find(i => ITEMS[i.id].t && i.temp > 70);
    const sockets = sim.outlets.reduce((a, o) => a + o.sockets - sim.used(o.id), 0) + s.items.filter(i => ITEMS[i.id].sockets && i.live).reduce((a, i) => a + sim.sockets(i.uid) - sim.used(i.uid), 0);
    const gen = () => { const g = can('power').filter(i => ITEMS[i].gen && sim.price(i) <= s.cash).sort((a, b) => ITEMS[b].gen - ITEMS[a].gen)[0]; let sp = g && (cool(g) || sim.freeSpot(g)); if (g && !sp) { const w = s.items.filter(i => ITEMS[i.id].t && ITEMS[i.id].k !== 'mega').sort((a, b) => ITEMS[a.id].t - ITEMS[b.id].t)[0]; if (w) sim.sell(w.uid); return true; } return !!(sp && sim.buy(g, sp.c, sp.r)); };
    if (sockets < 1 && gen()) continue; // every socket taken: only something that makes power helps
    if (sockets < 2 && sim.unlocked('strip')) { const p = put('strip'); if (p) { const it = s.items.at(-1); if (!sim.outlets.some(o => sim.plug(it.uid, o.id))) { const v = s.items.find(i => i.feed && typeof i.feed === 'string' && i !== it); if (v) { const f = v.feed; sim.unplug(v.uid); sim.plug(it.uid, f) || sim.plug(v.uid, f); } } } continue; }
    if (hot) { const c = can('cool').sort((a, b) => ITEMS[b].cool - ITEMS[a].cool).find(i => sim.price(i) <= s.cash); if (c && s.items.filter(i => ITEMS[i.id].k === 'cool').length < 9) { const sp = sim.freeSpot(c, sim.pos(hot)); if (sp) { sim.buy(c, sp.c, sp.r); continue; } } }
    if (!best) continue;
    { const u = s.items.filter(i => sim.upPrice(i) != null && ITEMS[i.id].t).sort((a, b) => sim.upPrice(a) / ITEMS[a.id].t - sim.upPrice(b) / ITEMS[b.id].t)[0]; if (u && (STAGES[s.stage].goals.some((g, i) => g[0] === 'ups' && !s.ticks[i]) || !sim.freeSpot(best)) && sim.upgrade(u.uid)) continue; }
    const top = comp[0]; if (ITEMS[best].t < ITEMS[top].t / 7 && s.cash < sim.price(top) && s.items.length > 5) continue;
    if (room() < ITEMS[best].watts) { const g = can('power').filter(i => ITEMS[i].gen && sim.price(i) <= s.cash).sort((a, b) => ITEMS[b].gen - ITEMS[a].gen)[0]; if (g && put(g)) continue; if (!g) continue; }
    if (!put(best)) {
      const at = sim.freeSpot(best); if (at) { // there is floor, but it would cook: something cold first, or a smaller one
        const c = can('cool').sort((a, b) => ITEMS[b].cool - ITEMS[a].cool).find(i => sim.price(i) <= s.cash), sp = c && s.items.filter(i => ITEMS[i.id].k === 'cool').length < 9 && sim.freeSpot(c, sim.cellXZ(at.c, at.r, 1, 1));
        if (sp) sim.buy(c, sp.c, sp.r); else comp.filter(i => i !== best && sim.price(i) <= s.cash).some(put); continue; }
      const w = s.items.filter(i => ITEMS[i.id].t && ITEMS[i.id].k !== 'mega').sort((a, b) => ITEMS[a.id].t - ITEMS[b.id].t)[0]; if (w && ITEMS[w.id].t < ITEMS[best].t) sim.sell(w.uid); else { const p = s.items.filter(i => ITEMS[i.id].k !== 'mega' && (ITEMS[i.id].gen || ITEMS[i.id].cool)).sort((a, b) => a.paid - b.paid)[0]; if (p && p.paid < sim.price(best) / 20) sim.sell(p.uid); } }
  }
  if (verbose) { if (!s.over) { console.log(sim.tps|0, s.cash|0, sim.incidents.map(i=>i.kind+':'+(i.uid??i.src)).join(' '), JSON.stringify(sim.net), JSON.stringify(sim.workers.raccoon)); console.log(s.items.map(i=>i.id+'/'+i.state+'/'+(i.live?'L':'-')+(i.temp|0)).join(' ')); } console.log(log.join('\n')); const sum = Object.values(inc).reduce((a, b) => a + b, 0); console.log(JSON.stringify(n), 'traits', s.traits.length, 'use', Object.entries(inc).map(([k, v]) => k + ' ' + (v / sum * 100 | 0) + '%').join(' '), 'apps', Object.entries(s.book).map(x => x.join(':')).join(' ')); } else console.log(log.map(l => l.slice(0, 5) + l.slice(5, 16)).join('').slice(0, 400), fmt(s.t), s.over ? 'done' : 'STUCK at ' + (s.stage + 1));
}

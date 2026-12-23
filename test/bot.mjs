// Plays the game without graphics and prints when each step was reached. node test/bot.mjs [skill 0..1] [runs]
import { Sim, newState } from '../src/sim.js';
import { trayCost, ITEMS, STAGES, STAFF, PLACES, staffUp } from '../src/data.js';
import fs from 'fs';
const L = {}, dims = { alley: [7, 6], laundry: [9, 8], pool: [12, 10], lab: [14, 10], moon: [14, 12] };
for (const k in dims) {
  const f = new URL(`../assets/env/${k}.json`, import.meta.url), [cols, rows] = dims[k];
  L[k] = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f)) : { cols, rows, blocked: [], crumb: [0, 0], door: [cols / 2, 0], outlets: [[-cols / 2, .4, 1], [1, .4, -rows / 2]] };
}
const skill = +(process.argv[2] ?? .6), runs = +(process.argv[3] ?? 1), verbose = runs === 1;
const fmt = t => `${t / 60 | 0}:${String(t % 60 | 0).padStart(2, '0')}`;
for (let run = 0; run < runs; run++) {
  const sim = new Sim(newState(), L), s = sim.s, log = [], n = {};
  sim.on = (e, a, b) => {
    n[e] = (n[e] || 0) + 1; if (e === 'incident') n[a.kind] = (n[a.kind] || 0) + 1;
    if (e === 'stage' || e === 'singularity') log.push(`${fmt(s.t)} ${String(s.stage + 1).padStart(2)} ${a?.title || 'SINGULARITY'}  $${Math.round(s.cash)} ${sim.tps | 0}T brain${s.brain} items${s.items.length} hype${s.hype | 0} inc${s.incidentsDone} jank${sim.jank | 0}`);
    if (e === 'call') { sim.calling = false; setTimeout; sim.pitchDone(Math.random() * .5 + skill * .5); }
  };
  let wait = 0; const dt = .25, room = () => { const f = Object.values(sim.net).reduce((a, x) => a + x.cap - x.load, 0); return f; };
  while (!s.over && s.t < 4 * 3600) {
    sim.tick(dt); wait -= dt; if (wait > 0) continue; wait = 3.5 - skill * 2;
    for (const i of sim.incidents) if (!sim.workers.raccoon.queue.length) sim.handle(i.id, Math.random() < .4);
    if (s.offers.length && s.gigs.length < sim.slots) { sim.accept([...s.offers].sort((a, b) => b.pay / b.work * b.odds - a.pay / a.work * a.odds)[0].id); continue; }
    if (sim.ready) { { const p = ['safe', 'usual', 'send'][Math.random() * 3 | 0], o = sim.roll(p); sim.trained(o, p); n['run' + o] = (n['run' + o] || 0) + 1; } const c = sim.traitChoices(); if (c[0]) sim.addTrait(c[0]); wait = 40; for (let i = 0; i < 100; i++) sim.tick(.25); continue; }
    const np = sim.nextPlace; if (np) { if (s.cash + s.items.reduce((a, i) => a + i.paid * .8, 0) * 0 >= PLACES[np].cost) { sim.moveOut(); } continue; }
    const loose = s.items.find(i => i.state === 'ok' && sim.needsFeed(i) && i.feed == null && !sim.incidents.some(n => n.uid === i.uid));
    if (loose) { const f = sim.bestFeed(loose.uid); if (f != null) { sim.plug(loose.uid, f); continue; }
      // no hole for it: put a strip where a source is, near it. If that cannot work, sell it.
      const srcs = [...sim.outlets.map(o => o.id), ...s.items.filter(i => ITEMS[i.id].sockets && i.live).map(i => i.uid)].filter(x => sim.used(x) < sim.sockets(x)).sort((a, b) => Math.hypot(sim.srcPos(a).x - sim.pos(loose).x, sim.srcPos(a).z - sim.pos(loose).z) - Math.hypot(sim.srcPos(b).x - sim.pos(loose).x, sim.srcPos(b).z - sim.pos(loose).z));
      if (ITEMS[loose.id].k !== 'power' && srcs[0] != null && sim.unlocked('strip')) { const a = sim.srcPos(srcs[0]), b = sim.pos(loose), sp = sim.freeSpot('strip', { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 }); if (sp && sim.buy('strip', sp.c, sp.r)) { sim.plug(s.items.at(-1).uid, srcs[0]); continue; } }
      sim.sell(loose.uid); continue; }
    for (const id in STAFF) if (s.stage + 1 >= STAFF[id].at && (s.staff[id] || 0) < 3 && s.cash > staffUp(id, s.staff[id] || 0) * 1.5) sim.hire(id);
    const M = Object.keys(ITEMS).filter(i => ITEMS[i].k === 'mega' && sim.unlocked(i)); let saving = false;
    for (const id of M) { const it = s.items.find(i => i.id === id); if (!it) { if (s.cash >= sim.price(id)) { let sp = sim.freeSpot(id); if (!sp) { const q = s.items.filter(i => ITEMS[i.id].k !== 'mega').sort((a, b) => a.paid - b.paid).slice(0, 4); q.forEach(i => sim.sell(i.uid)); sp = sim.freeSpot(id); } if (sp) sim.buy(id, sp.c, sp.r, sp.rot); } saving = true; } else if (it.state === 'ok' && !it.on) { saving = true; const P = sim.nextPhase(it); if (!P) { if (Math.random() < .3 + skill * .6) { sim.turnOn(it.uid); s.hype = s.hype; } } else sim.startPhase(it.uid); } }
    if (s.items.some(i => i.id === 'flinger' && i.on) && s.trays < 40) { if (s.cash > trayCost(s.trays)) sim.fling(); saving = Math.random() < .5; }
    if (saving && Math.random() < .7) continue;
    const can = (k) => Object.keys(ITEMS).filter(i => ITEMS[i].k === k && sim.unlocked(i));
    const put = id => { const sp = sim.freeSpot(id); if (sp && sim.buy(id, sp.c, sp.r, sp.rot)) { return true; } return false; };
    const comp = can('compute').sort((a, b) => ITEMS[b].t - ITEMS[a].t), best = comp.find(i => sim.price(i) <= s.cash);
    const hot = s.items.find(i => ITEMS[i.id].t && i.temp > 70);
    const sockets = sim.outlets.reduce((a, o) => a + o.sockets - sim.used(o.id), 0) + s.items.filter(i => ITEMS[i.id].sockets && i.live).reduce((a, i) => a + sim.sockets(i.uid) - sim.used(i.uid), 0);
    if (sockets < 2 && sim.unlocked('strip')) { const p = put('strip'); if (p) { const it = s.items.at(-1); if (!sim.outlets.some(o => sim.plug(it.uid, o.id))) { const v = s.items.find(i => i.feed && typeof i.feed === 'string' && i !== it); if (v) { const f = v.feed; sim.unplug(v.uid); sim.plug(it.uid, f) || sim.plug(v.uid, f); } } } continue; }
    if (hot) { const c = can('cool').sort((a, b) => ITEMS[b].cool - ITEMS[a].cool).find(i => sim.price(i) <= s.cash); if (c && s.items.filter(i => ITEMS[i.id].k === 'cool').length < 9) { const sp = sim.freeSpot(c, sim.pos(hot)); if (sp) { sim.buy(c, sp.c, sp.r); continue; } } }
    if (!best) continue;
    const top = comp[0]; if (ITEMS[best].t < ITEMS[top].t / 7 && s.cash < sim.price(top) && s.items.length > 5) continue;
    if (room() < ITEMS[best].watts) { const g = can('power').filter(i => ITEMS[i].gen && sim.price(i) <= s.cash).sort((a, b) => ITEMS[b].gen - ITEMS[a].gen)[0]; if (g && put(g)) continue; if (!g) continue; }
    if (!put(best)) { const w = s.items.filter(i => ITEMS[i.id].t && ITEMS[i.id].k !== 'mega').sort((a, b) => ITEMS[a.id].t - ITEMS[b.id].t)[0]; if (w && ITEMS[w.id].t < ITEMS[best].t) sim.sell(w.uid); else { const p = s.items.filter(i => ITEMS[i.id].k !== 'mega' && (ITEMS[i.id].gen || ITEMS[i.id].cool)).sort((a, b) => a.paid - b.paid)[0]; if (p && p.paid < sim.price(best) / 20) sim.sell(p.uid); } }
  }
  if (verbose) { if (!s.over) { console.log(sim.tps|0, s.cash|0, sim.incidents.map(i=>i.kind+':'+(i.uid??i.src)).join(' '), JSON.stringify(sim.net), JSON.stringify(sim.workers.raccoon)); console.log(s.items.map(i=>i.id+'/'+i.state+'/'+(i.live?'L':'-')+(i.temp|0)).join(' ')); } console.log(log.join('\n')); console.log(n, 'traits', s.traits.join(',')); } else console.log(fmt(s.t), s.over ? 'done' : 'STUCK at ' + (s.stage + 1));
}

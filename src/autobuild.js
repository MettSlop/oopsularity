// From brain 9 Crumb goes shopping by itself: one sensible thing at a time, with a slice of the money.
import { ITEMS, STAGES, PLACES } from './data.js';
export function autoBuild(sim) {
  const s = sim.s, can = k => Object.keys(ITEMS).filter(i => ITEMS[i].k === k && sim.unlocked(i)), need = can('mega').filter(i => !sim.owns(i)), half = s.items.find(i => i.phase < 3 && !i.on), goal = STAGES[s.stage].goals.find(g => g[0] === 'mega');
  // money that is already meant for something stays in the tin
  const keep = sim.nextPlace ? PLACES[sim.nextPlace].cost : half ? sim.nextPhase(half)?.[1] || 0 : need.length && goal ? sim.price(goal[1]) : 0, purse = (s.cash - keep) * .25, pays = i => sim.price(i) <= purse;
  if (s.items.some(i => i.state === 'box')) return null; // one after the other
  const comp = can('compute').sort((a, b) => ITEMS[b].t - ITEMS[a].t), best = comp.find(pays), src = [...sim.outlets.map(o => o.id), ...s.items.filter(i => ITEMS[i.id].sockets && i.live).map(i => i.uid)].filter(x => sim.used(x) < sim.sockets(x) && sim.root(x) != null), spare = x => { const n = sim.net[sim.root(x)]; return n ? n.cap - n.load : 0; };
  if (!best || ITEMS[best].t < ITEMS[comp[0]].t / 12) return null;
  // whatever goes down, the huge things still have to fit afterwards
  const roomy = (id, p) => { if (!need.length) return true; s.items.push({ id, uid: -1, ...p }); const ok = need.every(m => sim.freeSpot(m)); s.items.pop(); return ok; };
  const spot = (id, from) => { let b = null, bd = 1e9; for (let c = 0; c < sim.L.cols; c++) for (let r = 0; r < sim.L.rows; r++) { if (!sim.fits(id, c, r, 0)) continue; const p = { c, r, rot: 0 }, q = sim.cellXZ(c, r, ITEMS[id].w, ITEMS[id].d), d = from ? Math.min(...from.map(x => { const o = sim.srcPos(x), e = Math.hypot(o.x - q.x, o.z - q.z); return e < 6.4 ? e : 99; })) : -Math.hypot(q.x, q.z); if (d < bd && d < 99) { bd = d; b = p; } } return b && roomy(id, b) ? b : null; };
  const put = (id, p) => p && sim.buy(id, p.c, p.r, p.rot) ? id : null, strong = src.filter(x => spare(x) >= ITEMS[best].watts);
  const swap = t => { const w = s.items.filter(i => i.state === 'ok' && ITEMS[i.id].k === 'compute' && ITEMS[i.id].t * sim.up(i).x < t).sort((a, b) => ITEMS[a.id].t - ITEMS[b.id].t)[0]; if (w) sim.sell(w.uid); return null; };
  if (!strong.length) { const gen = can('power').filter(i => ITEMS[i].gen && pays(i)).sort((a, b) => ITEMS[b].gen - ITEMS[a].gen)[0]; return gen ? put(gen, spot(gen)) || swap(ITEMS[best].t / 2) : null; }
  const p = spot(best, strong); if (p) return put(best, p);
  const up = s.items.filter(i => i.state === 'ok' && sim.upPrice(i) <= purse && sim.upPrice(i) != null && ITEMS[i.id].t).sort((a, b) => sim.upPrice(a) / ITEMS[a.id].t - sim.upPrice(b) / ITEMS[b.id].t)[0]; if (up && ITEMS[up.id].t > ITEMS[best].t / 3 && sim.upgrade(up.uid)) return null;
  return swap(ITEMS[best].t / 2);
}

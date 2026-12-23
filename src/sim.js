// The whole game state and its rules. No rendering, no DOM: the balance bot runs this in Node.
import { PLACES, PLACE_ORDER, ITEMS, STAGES, XP, rate, STAFF, staffUp, TRAITS, MAX_TRAYS, trayCost, INCIDENTS, SPOTS, MAX_COMFY, CABLE, inflate } from './data.js';
import { GIGS } from './lines.js';

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const pick = a => a[Math.random() * a.length | 0];
const dist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

export function newState(prev) {
  return {
    v: 2, t: 0, cash: 60, earned: 0, stage: 0, place: 'alley', brain: 1, xp: 0, split: .35, hype: 20,
    items: [], uid: 1, gigs: [], offers: [], offerT: 0, gigsDone: 0, incidentsDone: 0, tapes: 0, pitches: 0,
    traits: prev?.keep ? [prev.keep] : [], staff: {}, promise: null, callT: 90, incT: 75, ng: prev ? (prev.ng || 0) + 1 : 0,
    nice: 0, odd: 0, over: false, seen: {}, mega: {}, trays: 0, hunger: 60,
  };
}

export class Sim {
  constructor(state, layouts) {
    this.layouts = layouts; this.on = () => {};
    this.incidents = []; this.iid = 1; this.workers = {}; this.net = {}; this.srcs = [];
    this.load(state);
  }
  load(state) {
    if (state.v < 2) { state.v = 2; state.stage = { 20: 22, 21: 24, 22: 26 }[state.stage] ?? state.stage; } // two saves ago there were fewer steps
    state.mega ||= {}; state.trays ||= 0; state.hunger ??= 60;
    this.s = state; this.incidents = []; this.workers = {};
    this.addWorker('raccoon');
    for (const id of Object.keys(state.staff)) this.addWorker(id);
    for (const it of state.items) if (it.state === 'fire') it.state = 'broken';
    for (const it of state.items) if (it.state === 'broken') this.raise('broken', { uid: it.uid }, true);
    this.enterRoom(); this.solve();
  }
  // ---- room -------------------------------------------------------------------------------
  get L() { return this.layouts[this.s.place]; }
  enterRoom() {
    const L = this.L, P = PLACES[this.s.place];
    this.outlets = L.outlets.map((p, i) => ({ id: 'o' + i, x: p[0], y: p[1], z: p[2], cap: P.watts / L.outlets.length, sockets: 4 }));
    this.trip = {}; this.stress = {};
  }
  cellXZ(c, r, w = 1, d = 1) { return { x: c - (this.L.cols - 1) / 2 + (w - 1) / 2, z: r - (this.L.rows - 1) / 2 + (d - 1) / 2 }; }
  size(it) { const I = ITEMS[it.id]; return it.rot % 2 ? [I.d, I.w] : [I.w, I.d]; }
  pos(it) { const [w, d] = this.size(it); return this.cellXZ(it.c, it.r, w, d); }
  get crumbPos() { const [c, r] = this.L.crumb; return this.cellXZ(c, r, 2, 2); }
  occupied(skip) {
    const o = new Set(), L = this.L;
    for (const [c, r] of L.blocked) o.add(c + ',' + r);
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) o.add((L.crumb[0] + i) + ',' + (L.crumb[1] + j));
    for (const it of this.s.items) if (it.uid !== skip) { const [w, d] = this.size(it); for (let i = 0; i < w; i++) for (let j = 0; j < d; j++) o.add((it.c + i) + ',' + (it.r + j)); }
    return o;
  }
  fits(id, c, r, rot, skip) {
    const [w, d] = this.size({ id, rot }), o = this.occupied(skip);
    for (let i = 0; i < w; i++) for (let j = 0; j < d; j++) if (c + i < 0 || r + j < 0 || c + i >= this.L.cols || r + j >= this.L.rows || o.has((c + i) + ',' + (r + j))) return false;
    return true;
  }
  freeSpot(id, near, rot = 0) {
    let best = null, bd = 1e9;
    const [w, d] = this.size({ id, rot });
    for (let c = 0; c < this.L.cols; c++) for (let r = 0; r < this.L.rows; r++) if (this.fits(id, c, r, rot)) {
      const q = near ? dist(this.cellXZ(c, r, w, d), near) : Math.hypot(c - this.L.cols / 2, r - this.L.rows / 2);
      if (q < bd) { bd = q; best = { c, r, rot }; }
    }
    return best;
  }
  item(uid) { return this.s.items.find(i => i.uid === uid); }
  has(t) { return this.s.traits.includes(t); }
  comfy(fx) {
    const n = {}; let a = 0;
    for (const it of this.s.items) { const I = ITEMS[it.id]; if (I.fx === fx && it.live) { n[it.id] = (n[it.id] || 0) + 1; if (n[it.id] <= MAX_COMFY) a += I.amt / n[it.id]; } }
    return a;
  }
  // ---- buying -----------------------------------------------------------------------------
  unlocked(id) { return this.s.stage + 1 >= ITEMS[id].at; }
  owns(id) { return this.s.items.some(i => i.id === id); }
  on_(id) { return this.s.items.some(i => i.id === id && i.on && i.live); }
  price(id) { if (ITEMS[id].k === 'mega') return this.s.mega[id] ? 0 : ITEMS[id].price; const n = this.s.items.filter(i => i.id === id).length; return Math.round(ITEMS[id].price * Math.pow(ITEMS[id].k === 'power' ? 1.07 : inflate, n)); }
  buy(id, c, r, rot = 0) {
    const p = this.price(id);
    if (this.s.cash < p || (ITEMS[id].k === 'mega' && this.owns(id)) || !this.unlocked(id) || !this.fits(id, c, r, rot)) return null;
    this.s.cash -= p;
    const it = { uid: this.s.uid++, id, c, r, rot, feed: null, state: 'box', tape: 0, paid: p, temp: 20, burn: 0 };
    if (ITEMS[id].k === 'mega') { const m = this.s.mega[id]; it.phase = m ? 3 : 0; it.on = !!m; it.work = 0; it.paid = m ? m.paid : p; }
    this.s.items.push(it); this.solve(); this.on('buy', it);
    this.order('raccoon', { kind: 'unbox', uid: it.uid, dur: .7 });
    return it;
  }
  move(uid, c, r, rot) {
    const it = this.item(uid); if (!it || !this.fits(it.id, c, r, rot, uid)) return false;
    it.c = c; it.r = r; it.rot = rot;
    if (it.feed && !this.canFeed(uid, it.feed)) this.unplug(uid);
    for (const o of this.s.items) if (o.feed === uid && !this.reach(o, uid)) this.unplug(o.uid);
    this.solve(); this.on('moved', it); return true;
  }
  sell(uid) {
    const it = this.item(uid); if (!it) return;
    const back = Math.round(it.paid * (this.on_('hole') && it.id !== 'hole' ? 1 : it.state === 'ok' || it.state === 'box' ? .75 : .3)); if (ITEMS[it.id].k === 'mega') delete this.s.mega[it.id];
    for (const o of this.s.items) if (o.feed === uid) this.unplug(o.uid);
    this.s.items = this.s.items.filter(i => i !== it);
    this.incidents = this.incidents.filter(n => n.uid !== uid || (this.on('cleared', n), false));
    this.s.cash += back; this.solve(); this.on('sold', it, back);
  }
  // ---- cables: every device has one feed, which is an outlet id or the uid of a power item ---
  srcOf(id) { return typeof id === 'string' ? this.outlets.find(o => o.id === id) : this.item(id); }
  srcPos(id) { const s = this.srcOf(id); return !s ? null : typeof id === 'string' ? s : this.pos(s); }
  sockets(id) { return typeof id === 'string' ? this.srcOf(id).sockets : ITEMS[this.item(id).id].sockets; }
  used(id) { return this.s.items.filter(i => i.feed === id).length; }
  reach(it, src) { return dist(this.pos(it), this.srcPos(src)) <= CABLE; }
  needsFeed(it) { const I = ITEMS[it.id]; return I.watts > 0 || (I.k === 'power' && !I.gen); }
  canFeed(uid, src) {
    const it = this.item(uid), s = this.srcOf(src); if (!it || !s || src === uid) return false;
    if (typeof src !== 'string' && (!ITEMS[s.id].sockets || s.state === 'box')) return false;
    if (it.feed !== src && this.used(src) >= this.sockets(src)) return false;
    for (let p = src, n = 0; typeof p === 'number' && n < 30; n++) { if (p === uid) return false; p = this.item(p)?.feed; }
    return this.reach(it, src);
  }
  plug(uid, src) { if (!this.canFeed(uid, src)) return false; this.item(uid).feed = src; this.clearFor(uid, 'chewed'); this.solve(); this.on('plug', this.item(uid)); return true; }
  unplug(uid) { const it = this.item(uid); if (it) { it.feed = null; this.solve(); this.on('unplug', it); } }
  root(id) { let n = 0; while (typeof id === 'number' && n++ < 30) { const it = this.item(id); if (!it) return null; if (ITEMS[it.id].gen) return id; if (it.state !== 'ok') return null; id = it.feed; } return id; }
  // the source with the most spare watts that this thing can reach
  bestFeed(uid) {
    const it = this.item(uid), need = this.watts(it); let best = null, bs = -1e9;
    for (const id of [...this.outlets.map(o => o.id), ...this.s.items.filter(i => ITEMS[i.id].sockets).map(i => i.uid)]) {
      if (!this.canFeed(uid, id)) continue;
      const root = this.root(id); if (root == null) continue;
      const n = this.net[root], spare = n ? n.cap - n.load : 0;
      const sc = (spare >= need ? 1e6 : spare / (need + 1)) - dist(this.pos(it), this.srcPos(id)) - (typeof id === 'string' ? 0 : ITEMS[this.item(id).id].gen ? 0 : -2);
      if (sc > bs) { bs = sc; best = id; }
    }
    return best;
  }
  watts(it) { if (ITEMS[it.id].k === 'mega' && !it.on) return 0; return (ITEMS[it.id].watts || 0) * (this.has('polite') ? .8 : 1); }
  // who is powered, how hot, how many thinks. Run after changes and on every tick.
  solve() {
    const s = this.s, net = {};
    for (const o of this.outlets) net[o.id] = { cap: o.cap, load: 0 };
    for (const it of s.items) if (ITEMS[it.id].gen) net[it.uid] = { cap: it.state === 'ok' && (ITEMS[it.id].k !== 'mega' || it.on) ? ITEMS[it.id].gen : 0, load: 0 };
    for (const it of s.items) {
      it.root = it.feed != null ? this.root(it.feed) : null;
      if (it.root != null && net[it.root] && it.state === 'ok') net[it.root].load += this.watts(it);
    }
    this.net = net;
    let total = 0; const mult = (this.has('selfcode') ? 1.18 : 1) * (1 + .5 * s.ng) * (1 + .03 * s.trays) * (this.on_('hole') ? 1.4 : 1);
    const cools = [];
    for (const it of s.items) {
      const I = ITEMS[it.id];
      it.live = it.state === 'ok' && (I.k !== 'mega' || !!it.on) && (!this.needsFeed(it) || (it.root != null && net[it.root].cap > 0 && !this.trip[it.root]));
      if (I.cool && it.live) cools.push([this.pos(it), I]);
    }
    const hot = s.items.filter(i => ITEMS[i.id].heat && i.live).map(i => [this.pos(i), ITEMS[i.id].heat, i]);
    const amb = PLACES[s.place].ambient, hum = this.has('hum') ? .82 : 1;
    this.heatAt = p => {
      let t = amb; for (const [q, h] of hot) { const d = dist(p, q); if (d < 2.4) t += h * hum * (d < .1 ? 1.7 : .62 * (1 - d / 2.9)); }
      for (const [q, I] of cools) { const d = dist(p, q); if (d < I.r + .6) t -= I.cool * (1 - .45 * d / (I.r + .6)); }
      return t;
    };
    for (const it of s.items) {
      const I = ITEMS[it.id];
      it.goal = this.heatAt(this.pos(it));
      if (I.t) { it.eff = !it.live ? 0 : it.temp < 68 ? 1 : clamp(1 - (it.temp - 68) / 45, .35, 1); it.out = I.t * it.eff * mult * (it.id === 'maybe' ? this.flip ?? 1 : 1); total += it.out; }
    }
    this.tps = total;
  }
  // ---- money and thinking -------------------------------------------------------------------
  get payMult() { return (.7 + this.s.hype / 100 * .9) * (this.has('confident') ? 1.25 : 1) * (1 + this.comfy('pay')); }
  get rate() { return rate(this.s.brain); }
  get slots() { return 1 + (this.s.stage >= 2) + (this.s.stage >= 7) + (this.s.stage >= 12) + this.has('friend'); }
  get xpNeed() { return XP[this.s.brain]; }
  get ready() { return this.s.xp >= this.xpNeed && this.s.brain < 12 && !this.finalLocked; }
  get finalLocked() { return this.s.brain === 11 && this.s.stage < STAGES.length - 1; }
  earn(n) { this.s.cash += n; this.s.earned += n; }
  makeOffer() {
    const s = this.s, base = Math.max(1.2, this.tps * (1 - s.split * .5)), hard = Math.random();
    const secs = 18 + Math.random() * 40, mult = 1.15 + hard * 1.5;
    const work = base * secs;
    const [who, what, done, fail] = this.nextGig();
    const need = clamp(1 - hard * .75 + (this.has('predict') ? .2 : 0) + Math.min(.12, s.brain * .012), .3, 1);
    return { id: s.uid++, t: s.t, who, what, done, fail, work, left: work, pay: Math.max(8, Math.round(work * this.rate * mult)), odds: need, limit: Math.round(secs * 3.2 + 25) };
  }
  nextGig() {
    const s = this.s, tier = Math.min(4, PLACE_ORDER.indexOf(s.place));
    const pool = GIGS.filter(g => g[4] <= tier && g[4] >= tier - 1);
    if (!this.deck?.length || this.deckTier !== tier) { this.deck = pool.sort(() => Math.random() - .5); this.deckTier = tier; }
    return this.deck.pop();
  }
  accept(id) {
    const s = this.s, i = s.offers.findIndex(o => o.id === id);
    if (i < 0 || s.gigs.length >= this.slots) return false;
    const g = s.offers.splice(i, 1)[0]; g.end = s.t + g.limit; s.gigs.push(g); this.on('gig', g); return true;
  }
  // ---- jobs: anyone who walks somewhere and does something ------------------------------------
  addWorker(id) { const [x, z] = this.L.door; this.workers[id] = { id, x, z, queue: [], cur: null, path: null, prog: 0, act: 'idle', cool: 1, face: 0 }; }
  speed(w) {
    const s = this.s, base = w.id === 'raccoon' ? 3.1 : ({ pigeon: 1.7, capybara: 1.15, goose: 2.2, possum: 1.7 })[w.id] * (1 + .25 * (s.staff[w.id] - 1)) * (this.has('pigeons') ? 1.4 : 1);
    return base * (1 + this.comfy('speed'));
  }
  order(who, job, front) {
    const w = this.workers[who]; if (!w) return false;
    const same = j => j && j.kind === job.kind && j.uid === job.uid && j.inc === job.inc;
    if (same(w.cur) || w.queue.some(same)) return false;
    if (w.cur?.kind === 'build' && job.kind !== 'build') { w.queue.unshift(w.cur); w.cur = null; w.act = 'idle'; front = true; } // problems first, the reactor can wait
    front ? w.queue.unshift(job) : w.queue.push(job); this.on('queued', w, job); return true;
  }
  target(job) {
    if (job.inc != null) { const n = this.incidents.find(i => i.id === job.inc); return n && this.incPos(n); }
    if (job.uid != null) { const it = this.item(job.uid); return it && { ...this.pos(it), pad: Math.max(...this.size(it)) / 2 + .35 }; }
    return job.at;
  }
  incPos(n) {
    if (n.kind === 'tantrum') return { ...this.crumbPos, pad: 1.25 };
    if (n.src) { const p = this.srcPos(n.src); return p && { x: clamp(p.x, -this.L.cols / 2 + .4, this.L.cols / 2), z: clamp(p.z, -this.L.rows / 2 + .4, this.L.rows / 2), pad: typeof n.src === 'string' ? .5 : .95 }; }
    if (n.uid != null) { const it = this.item(n.uid); return it && { ...this.pos(it), pad: Math.max(...this.size(it)) / 2 + .35 }; }
    return { x: n.x, z: n.z, pad: .75 };
  }
  // grid walk around machines; squeezes through when walled in
  route(from, to) {
    const L = this.L, o = this.occupied(), key = (c, r) => c + ',' + r;
    const cell = p => [clamp(Math.round(p.x + (L.cols - 1) / 2), 0, L.cols - 1), clamp(Math.round(p.z + (L.rows - 1) / 2), 0, L.rows - 1)];
    const [sc, sr] = cell(from), q = [[sc, sr]], prev = { [key(sc, sr)]: null }; let hit = null, bd = 1e9, near = [sc, sr];
    for (let i = 0; i < q.length && !hit; i++) {
      const [c, r] = q[i], p = this.cellXZ(c, r), d = dist(p, to);
      if (d < bd) { bd = d; near = [c, r]; }
      if (d <= to.pad + .45) { hit = [c, r]; break; }
      for (const [a, b] of [[1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]]) {
        const k = key(c + a, r + b); if (k in prev || c + a < 0 || r + b < 0 || c + a >= L.cols || r + b >= L.rows || o.has(k)) continue;
        if (a && b && (o.has(key(c + a, r)) || o.has(key(c, r + b)))) continue;
        prev[k] = [c, r]; q.push([c + a, r + b]);
      }
    }
    const pts = []; let n = hit || near;
    while (n) { pts.unshift(this.cellXZ(...n)); n = prev[key(...n)]; }
    if (pts.length > 1) pts.shift();
    const last = pts[pts.length - 1], d = dist(last, to);
    if (d > to.pad) { const k = to.pad / d; pts.push({ x: to.x + (last.x - to.x) * k, z: to.z + (last.z - to.z) * k }); }
    return pts;
  }
  tickWorker(w, dt) {
    if (!w.cur) {
      w.cur = w.queue.shift() || null;
      if (!w.cur) { this.idle(w, dt); return; }
      const t = this.target(w.cur); if (!t) { w.cur = null; return; }
      w.path = dist(w, t) <= t.pad + .1 ? [] : this.route(w, t); w.prog = 0; w.to = t;
    }
    if (w.path.length) return this.stepPath(w, dt, w.id === 'raccoon' ? 'run' : 'walk');
    const j = w.cur, t = this.target(j); if (!t) { w.cur = null; return; }
    w.face = Math.atan2(t.x - w.x, t.z - w.z);
    if (w.prog === 0) this.on('begin', w, j);
    if (j.kind === 'build') { const it = this.item(j.uid); if (!it || !it.need) { w.cur = null; w.act = 'idle'; return; } w.act = 'build'; w.prog += dt; it.work += dt * (w.id === 'raccoon' ? 2 : 1); if (it.work >= it.need) this.phaseDone(it); return; }
    w.act = j.kind; w.prog += dt * (j.kind === 'fix' && this.has('manual') ? 2 : 1) * (w.id === 'raccoon' ? 1 : .7 + .15 * this.s.staff[w.id]);
    if (w.prog >= j.dur) { w.cur = null; w.act = 'idle'; this.finish(w, j); }
  }
  stepPath(w, dt, act) {
    let go = this.speed(w) * dt * (act === 'stroll' ? .5 : 1); w.act = act;
    while (go > 0 && w.path.length) {
      const p = w.path[0], d = dist(w, p);
      if (d > .01) w.face = Math.atan2(p.x - w.x, p.z - w.z);
      if (d <= go) { w.x = p.x; w.z = p.z; go -= d; w.path.shift(); } else { w.x += (p.x - w.x) / d * go; w.z += (p.z - w.z) / d * go; go = 0; }
    }
  }
  idle(w, dt) {
    if (w.path?.length) return this.stepPath(w, dt, 'stroll');
    w.act = 'idle'; w.cool -= dt;
    if (w.id !== 'raccoon') this.think(w);
    if (!w.cur && w.cool <= 0) {
      w.cool = 3 + Math.random() * 6;
      if (w.id !== 'raccoon' || Math.random() < .5) {
        const o = this.occupied(), c = Math.random() * this.L.cols | 0, r = Math.random() * this.L.rows | 0;
        if (!o.has(c + ',' + r)) w.path = this.route(w, { ...this.cellXZ(c, r), pad: .3 }).slice(0, 5);
      }
    }
  }
  think(w) {
    const s = this.s;
    if (w.id === 'pigeon') {
      if (s.gigs.length < this.slots && s.offers.length && w.cool <= 0) { this.accept(pick(s.offers).id); w.cool = Math.max(1.5, 7 - s.staff.pigeon * 1.5); }
      return;
    }
    const busy = new Set(Object.values(this.workers).flatMap(o => [o.cur, ...o.queue]).filter(Boolean).map(j => j.inc));
    const n = this.incidents.find(i => INCIDENTS[i.kind].who === w.id && !busy.has(i.id) && s.t - i.t > 2.5);
    if (n) this.handle(n.id, false, w.id);
  }
  handle(incId, tape, who = 'raccoon') {
    const n = this.incidents.find(i => i.id === incId); if (!n) return false;
    const D = INCIDENTS[n.kind]; tape = tape && !!D.tape;
    return this.order(who, { kind: tape ? 'tape' : n.kind === 'fire' ? 'douse' : n.kind === 'tantrum' ? 'talk' : n.kind === 'hungry' ? 'feed' : 'fix', inc: incId, dur: tape ? D.tape : D.prop }, n.kind === 'fire' && who === 'raccoon');
  }
  finish(w, j) {
    if (j.kind === 'build') return;
    if (j.kind === 'unbox') { const it = this.item(j.uid); if (it && it.state === 'box') { it.state = 'ok'; this.solve(); this.on('unboxed', it); } return; }
    if (j.kind === 'untape') { const it = this.item(j.uid); if (it) { it.tape = 0; this.on('untaped', it); } return; }
    const n = this.incidents.find(i => i.id === j.inc); if (!n) return;
    const tape = j.kind === 'tape', it = n.uid != null ? this.item(n.uid) : null;
    if (n.kind === 'broken' && it) { it.state = 'ok'; it.temp = Math.min(it.temp, 45); tape ? it.tape++ : it.tape = 0; }
    if (n.kind === 'fire' && it) { it.state = 'broken'; it.temp = 40; it.burn = 0; }
    if (n.kind === 'chewed' && it) { const f = n.feed != null && this.canFeed(it.uid, n.feed) ? n.feed : this.bestFeed(it.uid); if (f != null) it.feed = f; if (tape) it.tape++; }
    if (n.kind === 'tripped') { this.trip[n.src] = false; this.stress[n.src] = 0; }
    if (n.kind === 'tantrum') this.sulk = 0;
    if (n.kind === 'hungry') this.s.hunger = 80 + Math.random() * 60;
    if (tape) this.s.tapes++;
    this.incidents = this.incidents.filter(i => i !== n); this.s.incidentsDone++;
    this.solve(); this.on('solved', n, w, tape);
    if (n.kind === 'fire' && it) this.raise('broken', { uid: it.uid }, true);
  }
  clearFor(uid, kind) { for (const n of this.incidents.filter(n => n.uid === uid && n.kind === kind)) { this.incidents = this.incidents.filter(i => i !== n); this.on('cleared', n); } }
  // ---- huge things ----------------------------------------------------------------------------
  nextPhase(it) { const P = ITEMS[it.id].phases; return it.phase < P.length - 1 ? P[it.phase + 1] : null; }
  startPhase(uid) {
    const it = this.item(uid), P = it && this.nextPhase(it); if (!P || it.need || it.state !== 'ok' || this.s.cash < P[1]) return false;
    this.s.cash -= P[1]; it.paid += P[1]; it.need = P[2]; it.work = 0; this.on('phase', it); this.crew(it); return true;
  }
  crew(it) { for (const id in this.workers) this.order(id, { kind: 'build', uid: it.uid, dur: 1e9 }); }
  phaseDone(it) { it.phase++; it.need = 0; it.work = 0; this.on('built', it, ITEMS[it.id].phases[it.phase]); }
  turnOn(uid) { const it = this.item(uid); if (!it || it.phase < 3) return; it.on = true; this.s.mega[it.id] = { paid: it.paid }; this.s.hype = clamp(this.s.hype + 30, 0, 100); this.solve(); this.on('ignited', it); }
  fling() { const s = this.s, c = trayCost(s.trays); if (!this.on_('flinger') || s.trays >= MAX_TRAYS || s.cash < c || s.t < (this.flingT || 0)) return false; s.cash -= c; s.trays++; this.flingT = s.t + 3; this.solve(); this.on('fling', s.trays); return true; }
  tickHuge(dt) {
    const s = this.s;
    if (this.on_('maybe') && (this.flipT = (this.flipT || 0) - dt) <= 0) { this.flipT = 5 + Math.random() * 5; const o = this.flip; this.flip = pick([.25, .7, 1, 1.4, 2, 3].filter(x => x !== o)); this.on('flip', this.flip); }
    if (this.on_('hole')) {
      s.hunger -= dt; const n = this.incidents.find(i => i.kind === 'hungry'), H = s.items.find(i => i.id === 'hole');
      if (s.hunger <= 0 && !n) this.raise('hungry', { uid: H.uid });
      if (n && s.t - n.t > 40) { // it helps itself
        const p = this.pos(H), prey = s.items.filter(i => ITEMS[i.id].k !== 'mega').sort((a, b) => dist(this.pos(a), p) - dist(this.pos(b), p))[0]; s.hunger = 110; this.incidents = this.incidents.filter(i => i !== n); this.on('cleared', n);
        if (prey) { for (const o of s.items) if (o.feed === prey.uid) this.unplug(o.uid); s.items = s.items.filter(i => i !== prey); this.incidents = this.incidents.filter(i => i.uid !== prey.uid || (this.on('cleared', i), false)); this.solve(); this.on('eaten', prey, H); }
      }
    }
    for (const it of s.items) if (it.need && it.state === 'ok' && (it.work += dt * .45) >= it.need) this.phaseDone(it); // it creeps along even when everybody is busy
    for (const it of s.items) if (it.need) for (const id in this.workers) { const w = this.workers[id]; if (!w.cur && !w.queue.length) this.order(id, { kind: 'build', uid: it.uid, dur: 1e9 }); }
  }
  // ---- trouble ----------------------------------------------------------------------------------
  get jank() {
    let j = this.has('selfcode') ? 8 : 0;
    const per = this.has('tapelove') ? 3.5 : 7;
    for (const it of this.s.items) j += it.tape * per;
    j += (this.s.scars || 0) * per * .5;
    return clamp(j, 0, 100);
  }
  raise(kind, o = {}, quiet) {
    if (o.uid != null && this.incidents.some(i => i.uid === o.uid && i.kind === kind)) return null;
    const n = { id: this.iid++, kind, t: this.s.t, ...o }; this.incidents.push(n); this.on('incident', n, quiet); return n;
  }
  breakItem(it) { it.state = 'broken'; this.solve(); this.raise('broken', { uid: it.uid }); }
  ignite(it) { if (it.state !== 'ok') return; it.state = 'fire'; this.clearFor(it.uid, 'broken'); this.solve(); this.raise('fire', { uid: it.uid }); }
  trouble() {
    const s = this.s, ok = s.items.filter(i => i.state === 'ok' && ITEMS[i.id].k !== 'comfy' && (ITEMS[i.id].k !== 'mega' || i.on));
    const r = Math.random();
    if (r < .42 && ok.length > 1) {
      const w = ok.map(i => 1 + i.tape * 2.5); let k = Math.random() * w.reduce((a, b) => a + b, 0), i = 0; while ((k -= w[i]) > 0) i++;
      return this.breakItem(ok[i]);
    }
    const wired = ok.filter(i => i.feed != null);
    if (r < .62 && wired.length) { const it = pick(wired), feed = it.feed; it.feed = null; this.solve(); this.raise('chewed', { uid: it.uid, feed }); this.on('unplug', it); return; }
    if (r < .74 && s.brain > 1) { this.sulk = 1; return this.raise('tantrum'); }
    if (s.stage < 2) return;
    const o = this.occupied(), free = [];
    for (let c = 0; c < this.L.cols; c++) for (let q = 0; q < this.L.rows; q++) if (!o.has(c + ',' + q)) free.push([c, q]);
    if (free.length) { const p = this.cellXZ(...pick(free)), [text, look] = pick(SPOTS[s.place]); this.raise('spot', { ...p, text, look }); }
  }
  // ---- training -----------------------------------------------------------------------------------
  traitChoices(n = 3) { const a = Object.keys(TRAITS).filter(t => !this.has(t)).sort(() => Math.random() - .5); return a.slice(0, n); }
  // chances in percent: flop, worked, great, breakthrough. Tape hurts, bad luck runs out.
  odds(plan) {
    const s = this.s, b = { safe: [9, 71, 17, 3], usual: [22, 44, 26, 8], send: [40, 14, 26, 20] }[plan], flop = s.brain === 1 ? 0 : Math.min(60, b[0] * (1 + this.jank / 90)) * Math.pow(.5, s.flops || 0) * (s.brain === 11 ? .5 : 1), k = (100 - flop) / (100 - b[0]);
    return [flop, b[1] * k, b[2] * k, b[3] * k];
  }
  keeps(plan) { return { safe: .85, usual: .65, send: .4 }[plan] ?? .65; }
  roll(plan) { const o = this.odds(plan); let r = Math.random() * 100; for (let i = 0; i < 3; i++) if ((r -= o[i]) < 0) return i; return 3; }
  trained(out, plan) {
    const s = this.s; (s.runs ||= []).push(out);
    if (out) { s.flops = 0; s.brain++; s.xp = out === 3 && s.brain < 12 ? this.xpNeed * .4 : 0; s.hype = clamp(s.hype + [0, 9, 18, 34][out], 0, 100); }
    else { s.flops = (s.flops || 0) + 1; s.xp *= this.keeps(plan); s.hype = clamp(s.hype - 6, 0, 100); if (plan === 'send') s.scars = (s.scars || 0) + 1; }
    this.on('trained', out); this.solve(); return out > 0;
  }
  addTrait(t) { this.s.traits.push(t); this.s[TRAITS[t].tone]++; this.solve(); }
  // ---- people ------------------------------------------------------------------------------------
  hire(id) {
    const s = this.s, lvl = s.staff[id] || 0, p = staffUp(id, lvl);
    if (s.cash < p || s.stage + 1 < STAFF[id].at || lvl >= 5) return false;
    s.cash -= p; s.staff[id] = lvl + 1; if (!lvl) this.addWorker(id); this.on('hired', id, lvl + 1); return true;
  }
  pitchDone(score) { // 0..1
    const s = this.s, fear = this.has('fear') ? 1.5 : 1;
    const money = Math.round(Math.max(400, this.tps * this.rate * 130) * (.25 + score) * fear * (.8 + s.hype / 200));
    s.pitches++; this.earn(money); s.callT = 200 + Math.random() * 120;
    if (score > .3) { const n = Math.ceil(this.tps * (1.35 + score * .35)); s.promise = { tps: n, end: s.t + 240, len: 240 }; }
    this.on('invested', money, s.promise); return money;
  }
  // ---- goals -------------------------------------------------------------------------------------
  progress([k, n]) {
    const s = this.s;
    const v = { tps: this.tps, powered: s.items.filter(i => i.live && ITEMS[i.id].t).length, gigs: s.gigsDone, brain: s.brain, earned: s.earned, staff: Object.keys(s.staff).length, pitches: s.pitches, hype: s.hype, incidents: s.incidentsDone, mega: this.s.items.some(i => i.id === n && i.on) || this.s.mega[n] ? 1 : 0, trays: s.trays, place: PLACE_ORDER.indexOf(s.place) >= PLACE_ORDER.indexOf(n) ? 1 : 0 }[k];
    return { v, n: k === 'place' || k === 'mega' ? 1 : n };
  }
  // goals stay ticked once reached, so a fire cannot take them back
  checkGoals() {
    const s = this.s, S = STAGES[s.stage]; if (!S || s.over) return;
    s.ticks ||= {};
    let all = true;
    S.goals.forEach((g, i) => { if (!s.ticks[i]) { const p = this.progress(g); if (p.v >= p.n) { s.ticks[i] = 1; this.on('tick', g); } else all = false; } });
    if (all && s.stage < STAGES.length - 1) { s.stage++; s.ticks = {}; this.earn(S.cash); this.on('stage', STAGES[s.stage], S); }
    else if (all && !s.over) { s.over = true; this.on('singularity'); }
  }
  get nextPlace() { const g = STAGES[this.s.stage].goals.find(g => g[0] === 'place'); return g && !(this.s.ticks || {})[0] ? g[1] : null; }
  moveOut() {
    const s = this.s, id = this.nextPlace; if (!id || s.cash < PLACES[id].cost) return false;
    s.cash -= PLACES[id].cost;
    let back = 0; for (const it of s.items) if (ITEMS[it.id].k === 'mega') { if (it.on) s.mega[it.id] = { paid: it.paid }; else back += it.paid; } else back += Math.round(it.paid * .8);
    s.cash += back; s.items = []; s.scars = Math.floor((s.scars || 0) / 2); this.incidents = []; s.place = id; this.enterRoom(); this.sulk = 0;
    for (const w of Object.values(this.workers)) { [w.x, w.z] = this.L.door; w.queue = []; w.cur = null; w.path = null; w.act = 'idle'; }
    s.offers = []; this.solve(); this.on('moved_out', id, back); return true;
  }
  // ---- the clock ----------------------------------------------------------------------------------
  tick(dt) {
    const s = this.s; if (s.over) return; s.t += dt;
    for (const it of s.items) { if (it.temp == null) it.temp = 20; it.temp += ((it.goal ?? 20) - it.temp) * Math.min(1, dt * .18); }
    this.solve();
    // power that is asked for too much
    for (const id in this.net) {
      const n = this.net[id], r = n.cap ? n.load / n.cap : 0; if (this.trip[id]) continue;
      this.stress[id] = clamp((this.stress[id] || 0) + (r > 1.001 ? (r - 1) * .35 + .05 : -.2) * dt, 0, 1);
      if (this.stress[id] >= 1) { this.trip[id] = true; this.raise('tripped', { src: isNaN(id) ? id : +id }); this.solve(); }
    }
    // heat
    for (const it of s.items) if (ITEMS[it.id].t && it.state === 'ok') { it.burn = it.temp > 88 ? it.burn + dt * (it.temp - 80) / 12 : Math.max(0, it.burn - dt); if (it.burn > 14) { it.burn = 0; this.ignite(it); } }
    for (const n of this.incidents) if (n.kind === 'fire' && s.t - n.t > 16 && !n.spread) {
      n.spread = 1; const a = this.item(n.uid), p = a && this.pos(a), b = a && s.items.find(o => o.state === 'ok' && dist(this.pos(o), p) < 1.6); if (b) this.ignite(b);
    }
    // thinks
    const sulk = this.sulk ? .5 : 1, T = this.tps * sulk;
    if (s.brain < 12) s.xp = Math.min(this.xpNeed, s.xp + T * s.split * (1 + this.comfy('learn')) * (this.has('internet') ? 1.25 : 1) * dt);
    let work = T * (this.ready ? 1 : 1 - s.split) * dt; this.income = 0;
    const share = s.gigs.length ? work / s.gigs.length : 0;
    for (const g of [...s.gigs]) {
      const u = Math.min(g.left, share); g.left -= u; work -= u;
      if (g.left <= 1e-6) {
        s.gigs.splice(s.gigs.indexOf(g), 1); const ok = Math.random() < g.odds, pay = Math.round(g.pay * this.payMult * (ok ? 1 : .3));
        this.earn(pay); s.gigsDone++; s.hype = clamp(s.hype + (ok ? 4.5 : -5), 0, 100); this.on('gigdone', g, ok, pay);
      } else if (s.t > g.end) { s.gigs.splice(s.gigs.indexOf(g), 1); s.hype = clamp(s.hype - 7, 0, 100); this.on('gigfail', g); }
    }
    const slop = work * this.rate * .34 * (this.has('invoice') ? 1.6 : 1); this.slop = slop / dt; this.earn(slop);
    // hype melts towards 15
    s.hype += (15 - s.hype) * .0042 * dt / (1 + this.comfy('hype') * 2) * (this.has('please') ? .5 : 1) * (s.staff.possum ? .5 / (1 + .15 * s.staff.possum) : 1);
    if (s.offers.length && s.t - s.offers[0].t > 80) { s.offers.shift(); this.on('offer'); }
    s.offerT -= dt; if (s.offerT <= 0 && s.offers.length < 3 && this.tps > 0) { s.offers.push(this.makeOffer()); s.offerT = s.offers.length < 2 ? 3 : 9; this.on('offer'); }
    // trouble finds you
    if (s.stage >= 1) {
      s.incT -= dt * (this.has('calm') ? .7 : 1) * (1 - Math.min(.35, this.comfy('calm')));
      if (s.incT <= 0) { const n = s.items.length; s.incT = (62 - this.jank * .4) / (.75 + Math.min(1.1, n * .05)) * (.7 + Math.random() * .6); if (this.incidents.length < 6) this.trouble(); }
    }
    if (s.promise && (this.tps >= s.promise.tps || s.t > s.promise.end)) { const ok = this.tps >= s.promise.tps; s.hype = clamp(s.hype + (ok ? 25 : -18), 0, 100); s.promise = null; this.on('promise', ok); }
    if (s.stage >= 7 && !this.calling) { s.callT -= dt; if (s.callT <= 0) { this.calling = true; this.on('call'); } }
    this.tickHuge(dt);
    for (const w of Object.values(this.workers)) this.tickWorker(w, dt);
    this.checkGoals();
  }
}

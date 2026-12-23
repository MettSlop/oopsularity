import * as THREE from 'three';
import { Sim, newState } from './sim.js';
import { World } from './world.js';
import { UI } from './ui.js';
import { PLACES, PLACE_ORDER, STAGES, STAFF, ITEMS, crumbForm } from './data.js';
import { CRUMB, NEWS, INTRO } from './lines.js';
import * as M from './moments.js';
import * as snd from './audio.js';
import { canInstall, install } from './app.js';
const KEY = 'oopsularity1', pick = a => a[Math.random() * a.length | 0], el = id => document.getElementById(id), wait = s => new Promise(r => setTimeout(r, s * 1000));
const store = { get() { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; } }, set(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch { } }, del() { try { localStorage.removeItem(KEY); } catch { } } };

class Game {
  constructor() { this.pause = 1; this.queue = []; this.idleT = 12; }
  async boot() {
    const bar = el('load').querySelector('i'), json = f => fetch(f, { cache: 'no-cache' }).then(r => { if (!r.ok) throw Error(f + ' is missing'); return r.json(); }), got = store.get(), touch = matchMedia('(pointer:coarse)').matches;
    const L = this.rooms = {}; await Promise.all(PLACE_ORDER.map(async p => { try { L[p] = await json(`assets/env/${p}.json`); } catch { /* room not built yet */ } })); if (got && !L[got.s.place]) throw Error('that room is missing'); bar.style.width = '18%';
    if (got?.vol) Object.assign(snd.vol, got.vol); this.sim = new Sim(got?.s || newState(), L); this.world = new World(el('c'), this.sim, got?.q ?? (touch ? 1 : 2)); this.world.chars = await json('assets/chars/chars.json').catch(() => ({})); this.ui = new UI(this.sim, this.world, this);
    this.listen(); bar.style.width = '35%'; await this.world.enter(this.sim.s.place); bar.style.width = '72%'; await Promise.all(Object.keys(this.sim.workers).map(a => this.world.addActor(a))); this.outfit(); bar.style.width = '100%';
    this.input(); this.last = performance.now(); requestAnimationFrame(t => this.loop(t)); await wait(.3); el('load').style.opacity = 0; setTimeout(() => el('load').remove(), 500); this.title(got);
  }
  outfit() { const i = this.sim.s.stage; this.world.dress(this.sim.s.place === 'moon' ? 'space' : i >= 16 ? 'labcoat' : i >= 7 ? 'blazer' : 'hoodie'); }
  title(got) {
    const d = document.createElement('div'); d.className = 'title'; d.innerHTML = `<div><h1><span>Oopsularity</span></h1><p>From behind the bins to the singularity,<br>by somebody who has no idea.</p></div><nav><button class="btn m">${got ? 'Keep going' : 'Look for dinner'}</button>${canInstall() ? '<button class="btn l inst" style="font-size:16px;padding:10px 18px">Put it on my phone</button>' : ''}</nav>`; d.querySelector('.inst')?.addEventListener('click', install); el('top').append(d); this.world.want.dist *= .8;
    d.querySelector('.btn').onclick = async () => {
      snd.unlock(); this.tune(); d.remove(); this.world.want.dist /= .8; if (!got) await this.intro(); else this.away(got); el('hud').style.display = ''; for (const n of this.sim.incidents) this.ui.addInc(n); this.pause = 0; this.started = true; setTimeout(() => this.ui.say(got ? 'you came back' : 'hello'), 900);
    };
  }
  async intro() { const f = document.createElement('div'); f.className = 'fade on'; el('top').append(f); let skip; f.onclick = () => skip?.(); for (const t of INTRO) { f.innerHTML = `<h1 class="d" style="font-size:34px;max-width:480px">${t}</h1><p style="opacity:.5;font-size:13px">tap</p>`; snd.play('ui_tap'); if (t.includes('hello')) snd.play('ding_toast'); await Promise.race([wait(2.6), new Promise(r => skip = r)]); } f.classList.remove('on'); setTimeout(() => f.remove(), 500); }
  away(got) { const secs = Math.min(4 * 3600, (Date.now() - (got.at || Date.now())) / 1000); if (secs < 90 || !this.sim.tps) return; const n = Math.round(secs * this.sim.tps * this.sim.rate * .34 * .4); this.sim.earn(n); this.sim.s.xp = Math.min(this.sim.xpNeed, this.sim.s.xp + secs * this.sim.tps * this.sim.s.split * .25); M.card('You were asleep', `<p>Crumb kept talking to people. It made <b>$${M.short(n)}</b>. Better not to ask what it said.</p>`, 'I will not ask'); }
  tune() { const p = this.sim.s.place; snd.music('m_' + p); snd.ambience('amb_' + p); }
  save() { if (!this.started || this.sim.s.over || this.wiped) return; const s = this.sim.s; store.set({ at: Date.now(), q: this.world.q, vol: snd.vol, s: { ...s, items: s.items.map(i => ({ uid: i.uid, id: i.id, c: i.c, r: i.r, rot: i.rot, feed: i.feed, state: i.state === 'box' ? 'ok' : i.state, tape: i.tape, paid: i.paid, temp: i.temp, burn: 0 })) } }); }
  wipe() { this.wiped = true; store.del(); location.reload(); }
  // big moments wait for each other, and time stands still meanwhile
  async big(f) { this.queue.push(f); if (this.busy) return; this.busy = true; this.pause++; while (this.queue.length) { this.ui.close(); this.ui.endMode(); await this.queue.shift()(); } this.pause--; this.busy = false; this.save(); }
  train() { this.big(async () => { const r = await M.training(this.sim, this.world.crumb.face); const win = this.sim.trained(r.score); await M.trainResult(this.sim, win, r.score, r.dud); this.tune(); const f = this.world.crumb.face; f.set(win ? 'wow' : 'bad', 5); this.world.crumb.bump = 1; if (win) { const p = this.sim.crumbPos; this.world.fx.confetti({ ...p, y: 1 }); this.ui.say(pick(CRUMB.up)); } this.world.emote('raccoon', win ? 'cheer' : 'think', 3); }); }
  pitch() { this.big(async () => { await M.pitch(this.sim); this.sim.calling = false; }); }
  missed() { this.sim.calling = false; this.sim.s.callT = 100; this.ui.news('You let the shark go to voicemail. Bold.'); }
  move() { const to = this.sim.nextPlace; if (!this.rooms[to]) { snd.play('ui_no'); this.ui.news(`${PLACES[to].name} is still being built. Your save waits for it.`); return; } this.big(async () => {
    const f = document.createElement('div'); f.className = 'fade'; el('top').append(f); await wait(.05); f.classList.add('on'); snd.play('whoosh'); await wait(.5); const n = this.sim.nextPlace; if (!this.sim.moveOut()) { f.remove(); return; } this.ui.clearMarks(); f.innerHTML = `<p>moving to</p><h1>${PLACES[n].name}</h1><p>${PLACES[n].blurb}</p>`; await Promise.all([this.world.enter(n), wait(2.6)]); this.tune(); this.outfit(); f.classList.remove('on'); setTimeout(() => f.remove(), 500); setTimeout(() => this.ui.say(pick(CRUMB.move)), 1500);
  }); }
  listen() {
    const { sim, world: w, ui: u } = this, at = uid => { const it = sim.item(uid); return it ? { ...sim.pos(it), y: w.items.get(uid)?.h || 1 } : sim.crumbPos; };
    w.onLand = () => { snd.play('place'); w.shake = Math.max(w.shake, .25); };
    const on = {
      buy: it => { snd.play('buy'); w.addItem(it); }, unboxed: it => { w.look(it); const m = w.items.get(it.uid); m.bump = 1; w.fx.puff(m.root.position, 12, '#c69664'); snd.play('pickup'); w.syncCables(); }, moved: it => { w.placeItem(it); w.items.get(it.uid).bump = 1; w.syncCables(); snd.play('place'); }, sold: (it, b) => { const p = w.items.get(it.uid)?.root.position; if (p) { w.fx.puff(p); u.float(p, '+$' + M.short(b)); } snd.play('sell'); w.removeItem(it.uid); },
      plug: it => { snd.play('cable_plug'); w.syncCables(); const p = w.plugPos(it.uid); w.fx.sparks(p, 6); w.look(it); w.items.get(it.uid).bump = .8; }, unplug: it => { w.syncCables(); w.look(it); },
      gig: () => snd.play('ui_tap'), gigdone: (g, ok, pay) => { const p = sim.crumbPos; u.float({ ...p, y: w.crumb.h }, '+$' + M.short(pay), !ok); w.fx.coins({ ...p, y: w.crumb.h * .6 }); snd.play(ok ? 'coin' : 'wind_down'); u.news(`<b>${g.who}:</b> ${ok ? g.done : g.fail}`, ok ? 'good' : 'bad'); w.crumb.bump = 1; w.crumb.face.set(ok ? 'happy' : 'bad', 2.5); if (ok && Math.random() < .2) setTimeout(() => u.say(pick(CRUMB.gig)), 700); if (!ok && Math.random() < .5) setTimeout(() => u.say(pick(CRUMB.bad)), 700); u.e.box.classList.remove('bump'); void u.e.box.offsetWidth; u.e.box.classList.add('bump'); }, gigfail: g => { u.news(`<b>${g.who}:</b> ${pick(NEWS.gigfail)}`, 'bad'); snd.play('wind_down'); },
      incident: (n, q) => { if (n.kind === 'spot') w.addSpot(n); if (this.started) u.addInc(n); if (n.uid) { const it = sim.item(n.uid); w.look(it); } if (q) return; snd.play({ broken: 'zap', fire: 'explosion_small', tripped: 'breaker', chewed: 'cable_pop', tantrum: 'alarm', spot: 'whoosh' }[n.kind]); if (n.kind === 'fire') { w.shake = .8; snd.play('alarm'); if (sim.s.staff.possum) snd.play('possum_scream'); if (Math.random() < .5) u.say(pick(CRUMB.fire)); w.crumb.face.set('fire', 3); } if (n.kind === 'tripped') { w.shake = .4; if (Math.random() < .6) u.say(pick(CRUMB.power)); } if (n.kind === 'tantrum') u.say(pick(CRUMB.sulk)); w.emote('raccoon', 'panic', 1.2); },
      solved: (n, a, tape) => { u.unmark('i' + n.id); w.removeSpot(n.id); if (n.uid) { const it = sim.item(n.uid), m = w.items.get(n.uid); if (it) { w.look(it); m.bump = 1; } w.syncCables(); } const p = a; w.fx.puff({ x: p.x, z: p.z }, 8); snd.play(n.kind === 'fire' ? 'extinguish' : tape ? 'tape3' : 'fix_done'); if (n.kind === 'tantrum') { if (a.id === 'raccoon') u.talk(); } else if (a.id === 'raccoon' && !sim.incidents.length) w.emote('raccoon', 'cheer', 1.4); },
      cleared: n => { u.unmark('i' + n.id); w.removeSpot(n.id); }, begin: (a, j) => { if (j.kind === 'tape') { snd.any('tape', 3); setTimeout(() => snd.any('tape', 3), 450); } else if (j.kind === 'fix' || j.kind === 'untape') { snd.any('wrench', 2, { vol: a.id === 'raccoon' ? 1 : .4 }); if (j.dur > 3) setTimeout(() => snd.any('wrench', 2, { vol: .7 }), 1500); } else if (j.kind === 'douse') snd.play('extinguish'); if (a.id === 'goose') snd.play('goose_honk'); if (a.id === 'capybara') snd.play('capy_hum'); if (a.id === 'goose') w.emote('goose', 'honk', 1); },
      queued: a => { if (a.id === 'raccoon' && this.started) snd.any('rac_chitter', 3, { vol: .6, gap: .5 }); }, hired: (id, l) => { snd.play('levelup'); if (l === 1) { w.addActor(id); u.news(`<b>${STAFF[id].name}</b> works here now. Nobody signed anything.`, 'good'); setTimeout(() => u.say(STAFF[id].quit, id), 1200); if (id === 'pigeon') snd.play('pigeon_coo'); } },
      tick: g => { if (this.started) { snd.play('levelup'); u.news(`${g[2]}: done`, 'good'); } }, stage: (S, prev) => this.big(async () => { w.fx.confetti({ x: sim.workers.raccoon.x, z: sim.workers.raccoon.z, y: 0 }); w.emote('raccoon', 'cheer', 3); await wait(.7); await M.stageCard(S, prev, sim.s.stage + 1); this.outfit(); const n = crumbForm(sim.s.place, sim.s.stage); if (n !== w.crumb.form) { await w.setCrumb(n); w.crumb.bump = 1; w.fx.puff(w.crumb.root.position, 20); setTimeout(() => u.say('i am in the microwave now. it is roomy'), 900); } }),
      promise: ok => { u.news(ok ? NEWS.promiseOk : NEWS.promiseBad, ok ? 'good' : 'bad'); snd.play(ok ? 'hype' : 'wind_down'); }, call: () => u.call(), offer: () => { },
      singularity: () => this.big(async () => { u.clearMarks(); el('hud').style.display = 'none'; store.del(); await M.ending(sim, w, async keep => { const n = newState({ keep, ng: sim.s.ng }); this.wiped = false; store.set({ at: Date.now(), q: w.q, vol: snd.vol, s: n }); this.wiped = true; location.reload(); }); }),
    };
    sim.on = (e, ...a) => on[e]?.(...a);
  }
  input() {
    const c = el('c'), P = new Map(), w = this.world, u = this.ui; let start = null, moved = 0, pinch = null, long = false; const cell = e => { const p = w.floor(e.clientX, e.clientY); return p; };
    c.addEventListener('contextmenu', e => e.preventDefault());
    c.addEventListener('pointerdown', e => { if (!this.started) return; try { c.setPointerCapture(e.pointerId); } catch { } P.set(e.pointerId, [e.clientX, e.clientY]); moved = 0; start = [e.clientX, e.clientY, e.button]; if (P.size === 2) { const [a, b] = [...P.values()]; pinch = [Math.hypot(a[0] - b[0], a[1] - b[1]), Math.atan2(b[1] - a[1], b[0] - a[0])]; } else if (u.mode?.type === 'place') { const g = w.screen(w.ghost.position.clone()); this.off = e.pointerType !== 'mouse' && Math.hypot(g.x - e.clientX, g.y - e.clientY) < 90 ? [g.x - e.clientX, g.y - e.clientY] : [0, 0]; } });
    c.addEventListener('pointermove', e => {
      const o = P.get(e.pointerId); if (u.mode?.type === 'place' && e.pointerType === 'mouse' && !P.size) { const p = cell(e); if (p) u.ghostTo(p); return; } if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; P.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.hypot(dx, dy);
      if (P.size === 2) { const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), r = Math.atan2(b[1] - a[1], b[0] - a[0]); if (pinch) { w.zoom(pinch[0] / d); let t = r - pinch[1]; t = Math.atan2(Math.sin(t), Math.cos(t)); w.turn(t); } pinch = [d, r]; w.pan(dx / 2, dy / 2); return; }
      if (P.size > 2) return; if (moved < 9 && !u.mode) return;
      if (u.mode?.type === 'place' && start[2] !== 2) { const p = w.floor(e.clientX + this.off[0], e.clientY + this.off[1]); if (p) u.ghostTo(p); return; }
      if (u.mode?.type === 'cable' && start[2] !== 2) { const n = u.near(e.clientX, e.clientY), p = n != null ? w.srcPos(n) : cell(e); if (p) { p.y = Math.max(.1, p.y); w.dragCable(u.mode.uid, p, n != null && this.sim.canFeed(u.mode.uid, n)); } return; }
      if (start[2] === 2) w.turn(-dx * .006); else w.pan(dx, dy);
    });
    const up = e => {
      if (!P.delete(e.pointerId)) return; const two = pinch; if (P.size < 2) pinch = null; if (e.type === 'pointercancel' || two) return;
      if (u.mode?.type === 'cable') { const n = u.near(e.clientX, e.clientY); if (n != null) u.plug(n); else w.dragCable(u.mode.uid, null); return; }
      if (u.mode?.type === 'place') { if (e.pointerType === 'mouse' && e.button === 0) u.confirm(); else if (moved < 9) { const p = cell(e); if (p) u.ghostTo(p); } return; }
      if (moved > 9 || e.button === 2) return; if (u.sheet) { u.close(); return; } const pop = u.marks.has('pop'); u.pop(); const h = w.pickAt(e.clientX, e.clientY); if (!h) { if (pop) return; const p = cell(e), L = this.sim.L; if (p && Math.abs(p.x) < L.cols / 2 && Math.abs(p.z) < L.rows / 2) { const R = this.sim.workers.raccoon; if (!R.cur) R.path = this.sim.route(R, { x: p.x, z: p.z, pad: .3 }); w.fx.puff({ x: p.x, z: p.z }, 6, '#9fe0c4'); } return; }
      if (h.uid) u.tapItem(h.uid); else if (h.inc) { const n = this.sim.incidents.find(i => i.id === h.inc); if (n) u.tapInc(n); } else if (h.crumb) { const n = this.sim.incidents.find(i => i.kind === 'tantrum'); if (n) return u.tapInc(n); if (this.sim.ready) return u.open('crumb'); w.crumb.bump = 1; w.crumb.face.set('happy', 1.5); u.say(pick(CRUMB.poke)); snd.play('ding_toast'); } else if (h.actor) { w.emote(h.actor, h.actor === 'raccoon' ? 'think' : 'cheer', 2); snd.play({ raccoon: 'rac_chitter1', pigeon: 'pigeon_coo', goose: 'goose_honk', capybara: 'capy_hum', possum: 'possum_scream' }[h.actor]); if (h.actor === 'raccoon') u.say(pick(['?', 'i have a plan. it is mostly tape', 'nobody look at the cables', 'is it supposed to hum']), 'raccoon'); }
    };
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up); c.addEventListener('wheel', e => { e.preventDefault(); w.zoom(Math.exp(e.deltaY * .001)); }, { passive: false });
    this.keys = new Set(); addEventListener('keydown', e => { const k = e.key.toLowerCase(); this.keys.add(k); if (!this.started || this.busy) return; if (k === 'escape') { u.close(); u.endMode(); u.pop(); } if (k === 'r' && u.mode?.type === 'place') { u.mode.rot = (u.mode.rot + 1) % 4; u.ghost(); } const n = { 1: 'build', 2: 'gigs', 3: 'crumb', 4: 'team' }[k]; if (n) u.sheet === n ? u.close() : u.open(n); }); addEventListener('keyup', e => this.keys.delete(e.key.toLowerCase())); addEventListener('blur', () => this.keys.clear());
    document.addEventListener('gesturestart', e => e.preventDefault()); document.addEventListener('visibilitychange', () => { if (document.hidden) this.save(); }); addEventListener('pagehide', () => this.save());
  }
  loop(now) {
    requestAnimationFrame(t => this.loop(t)); const real = (now - this.last) / 1000, dt = Math.min(.1, Math.max(0, real)); this.last = now; this.time = (this.time || 0) + dt; const w = this.world, s = this.sim;
    if (!this.pause) { s.tick(dt); this.ui.incState(); if ((this.saveT = (this.saveT || 0) + dt) > 8) { this.saveT = 0; this.save(); } if ((this.idleT -= dt) < 0) { this.idleT = 22 + Math.random() * 25; if (!s.sulk) this.ui.say(pick(CRUMB.idle[Math.min(5, (s.s.brain - 1) / 2 | 0)])); } }
    const k = this.keys, v = dt * 420; if (k?.size && this.started && !this.busy) { if (k.has('w') || k.has('arrowup')) w.pan(0, v); if (k.has('s') || k.has('arrowdown')) w.pan(0, -v); if (k.has('a') || k.has('arrowleft')) w.pan(v, 0); if (k.has('d') || k.has('arrowright')) w.pan(-v, 0); if (k.has('q')) w.turn(dt); if (k.has('e')) w.turn(-dt); }
    if ((this.hudT = (this.hudT || 0) + dt) > .15) { this.hudT = 0; if (this.started) this.ui.hud(); }
    if (this.busy && !w.finale && (this.skip = !this.skip)) { this.owed = (this.owed || 0) + dt; return; }
    w.frame(Math.min(.1, dt + (this.owed || 0)), this.time); this.owed = 0; this.ui.frame(); this.watch(real);
  }
  // step the picture down once if this device cannot keep up
  watch(dt) { if (document.hidden || dt > .5) return; this.n = (this.n || 0) + 1; this.acc = (this.acc || 0) + dt; if (this.n === 150) { const f = this.n / this.acc; if (f < 33 && this.world.q > 0 && !this.noauto) this.world.setQuality(this.world.q - 1); this.n = this.acc = 0; } }
}
const g = window.game = new Game(); g.boot().catch(e => { console.error(e); const p = el('load').querySelector('p'); if (!p) return; p.textContent = 'It broke before you could break it: ' + e.message; const b = document.createElement('button'); b.className = 'btn m'; b.textContent = 'Turn it off and on again'; b.onclick = async () => { try { for (const r of await navigator.serviceWorker?.getRegistrations() || []) await r.unregister(); for (const k of await caches.keys()) await caches.delete(k); } catch { } location.replace(location.pathname + '?fresh=' + Date.now()); }; el('load').append(b); });

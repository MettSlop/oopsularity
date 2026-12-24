import * as THREE from 'three';
import { Sim, newState } from './sim.js';
import { World } from './world.js';
import { UI } from './ui.js';
import { PLACES, PLACE_ORDER, STAGES, STAFF, ITEMS, SKILLS, crumbForm } from './data.js';
import { NEWS, INTRO, IGNITE, HUGE, TRAIN } from './lines.js';
import * as M from './moments.js';
import { ignite } from './ignite.js';
import { training, trainResult, pickBook } from './training.js';
import { launch, overtake, visit } from './shows.js';
import { check, box } from './fridge.js';
import { CROWDS, TRENDS } from './apps.js';
import { RIVALS } from './rivals.js';
import { icon } from './icons.js';
import { msg, say } from './people.js';
import { play as playToy } from './toycards.js';
import { STORM, PORTS, CRUMB_ON } from './toys.js';
import * as snd from './audio.js';
import { canInstall, install } from './app.js';
const KEY = 'oopsularity1', pick = a => a[Math.random() * a.length | 0], el = id => document.getElementById(id), wait = s => new Promise(r => setTimeout(r, s * 1000));
const store = { get() { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; } }, set(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch { } }, del() { try { localStorage.removeItem(KEY); } catch { } } };

// a picture that is missing should leave a gap, not a broken frame
addEventListener('error', e => { if (e.target.tagName === 'IMG') e.target.style.visibility = 'hidden'; }, true);

class Game {
  constructor() { this.pause = 1; this.queue = []; this.idleT = 12; this.rate = 1; }
  async boot() {
    const bar = el('load').querySelector('i'), json = f => fetch(f, { cache: 'no-cache' }).then(r => { if (!r.ok) throw Error(f + ' is missing'); return r.json(); }), got = store.get(), touch = matchMedia('(pointer:coarse)').matches;
    const L = this.rooms = {}; await Promise.all(PLACE_ORDER.map(async p => { try { L[p] = await json(`assets/env/${p}.json`); } catch { /* room not built yet */ } })); if (got && !L[got.s.place]) throw Error('that room is missing'); bar.style.width = '18%';
    if (got?.vol) Object.assign(snd.vol, got.vol); this.sim = new Sim(got?.s || newState(), L); this.world = new World(el('c'), this.sim, got?.q ?? (touch ? 1 : 2)); this.world.chars = await json('assets/chars/chars.json').catch(() => ({})); this.ui = new UI(this.sim, this.world, this);
    this.listen(); bar.style.width = '35%'; await this.world.enter(this.sim.s.place); bar.style.width = '72%'; await Promise.all(Object.keys(this.sim.workers).map(a => this.world.addActor(a))); this.outfit(); bar.style.width = '100%';
    this.input(); this.last = performance.now(); requestAnimationFrame(t => this.loop(t)); await wait(.3); el('load').style.opacity = 0; setTimeout(() => el('load').remove(), 500); this.title(got);
  }
  outfit() { const i = this.sim.s.stage; this.world.dress(this.sim.s.place === 'moon' ? 'space' : i >= 24 ? 'labcoat' : i >= 7 ? 'blazer' : 'hoodie'); }
  title(got) {
    const d = document.createElement('div'); d.className = 'title'; d.innerHTML = `<div><h1><span>Oopsularity</span></h1><p>A raccoon finds a talking toaster in the bins.<br>It gets out of hand.</p></div><nav><button class="btn m">${got ? 'Keep going' : 'Look for dinner'}</button>${canInstall() ? '<button class="btn l inst" style="font-size:16px;padding:10px 18px">Put it on my phone</button>' : ''}</nav>`; d.querySelector('.inst')?.addEventListener('click', install); el('top').append(d); this.world.want.dist *= .8;
    d.querySelector('.btn').onclick = async () => {
      snd.unlock(); this.tune(); d.remove(); this.world.want.dist /= .8; if (!got) await this.intro(); el('hud').style.display = ''; this.ui.reveal(true); for (const n of this.sim.incidents) this.ui.addInc(n); this.pause = 0; this.started = true; setTimeout(() => this.ui.say(got ? 'you came back' : 'hello'), 900);
    };
  }
  async intro() { const f = document.createElement('div'); f.className = 'fade on'; el('top').append(f); let skip; f.onclick = () => skip?.(); for (const t of INTRO) { f.innerHTML = `<h1 class="d" style="font-size:34px;max-width:480px">${t}</h1><p style="opacity:.5;font-size:13px">tap</p>`; snd.play('ui_tap'); if (t.includes('hello')) snd.play('ding_toast'); await Promise.race([wait(2.6), new Promise(r => skip = r)]); } f.classList.remove('on'); setTimeout(() => f.remove(), 500); }
  tune() { const p = this.sim.s.place; snd.music('m_' + p); snd.ambience('amb_' + p); }
  save() { if (!this.started || this.sim.s.over || this.wiped) return; const s = this.sim.s; store.set({ q: this.world.q, vol: snd.vol, s: { ...s, items: s.items.map(i => ({ uid: i.uid, id: i.id, c: i.c, r: i.r, rot: i.rot, feed: i.feed, state: i.state === 'box' ? 'ok' : i.state, tape: i.tape, paid: i.paid, temp: i.temp, burn: 0, ...(i.up ? { up: i.up } : {}), ...(i.phase != null ? { phase: i.phase, on: i.on, need: i.need || 0, work: i.work || 0 } : {}) })) } }); }
  wipe() { this.wiped = true; store.del(); location.reload(); }
  // big moments wait for each other, and time stands still meanwhile
  async big(f) { this.queue.push(f); if (this.busy) return; this.busy = true; this.pause++; while (this.queue.length) { this.ui.close(); this.ui.endMode(); await this.queue.shift()(); } this.pause--; this.busy = false; this.save(); }
  train() { this.big(async () => { const f = this.world.crumb.face; if (this.sim.canRead) { const k = await pickBook(this.sim, TRAIN.bored); if (k) { this.sim.read(k); f.set('think', 4); this.world.crumb.bump = 1; } return; } const r = await training(this.sim, f); if (!r) return; const had = this.sim.s.skills[r.skill], win = this.sim.trained(r.out, r.plan, r.skill); await trainResult(this.sim, r.out, r.plan, r.skill, this.sim.s.skills[r.skill] - had, r.test); this.tune(); f.set(['bad', 'happy', 'happy', 'wow'][r.out], 5); this.world.crumb.bump = 1; if (win) { const p = this.sim.crumbPos; this.world.fx.confetti({ ...p, y: 1 }, r.out === 3 ? 140 : 60); this.world.awake(); this.ui.pump(); this.ui.crumb('up'); } this.world.emote('raccoon', win ? 'cheer' : 'think', 3); }); }
  // a small game, then the camera goes there and it comes alive
  light(uid) { this.big(async () => {
    const it = this.sim.item(uid), w = this.world, v = w.want, T = IGNITE[it.id]; if (!await ignite(it.id)) { w.emote('raccoon', 'panic', 2); this.sim.s.hype = Math.max(0, this.sim.s.hype - 4); await M.card(T.lose[0], `<p>${T.lose[1]}</p>`, 'Later'); return; }
    const was = { ...v }, H = w.items.get(uid).huge, p = this.sim.pos(it); this.cine = 1; el('hud').style.visibility = el('marks').style.visibility = 'hidden'; Object.assign(v, { x: p.x, z: p.z, pitch: .5, dist: (innerWidth < innerHeight ? 15 : 11.5) * (it.id === 'flinger' ? 1.35 : 1) }); w.view.y = 1; snd.duck(6);
    snd.play('plasma_charge'); for (let i = 0; i < 9; i++) { await wait(.2); w.shake = .12 + i * .05; w.fx.suck({ x: p.x + Math.sin(i * 2.4) * 3, y: 2, z: p.z + Math.cos(i * 2.4) * 3 }, { x: p.x, y: 1.2, z: p.z }, 6); }
    this.sim.turnOn(uid); w.look(it); H.ignite(); snd.play('plasma_ignite'); const f = document.createElement('div'); f.className = 'flash'; el('top').append(f); setTimeout(() => f.remove(), 900); w.emote('raccoon', 'cheer', 5); w.fx.confetti({ x: p.x, y: 1.5, z: p.z }, 90); w.crumb.face.set('wow', 5); if (it.id === 'flinger') { await wait(.6); this.sim.s.trays++; H.fling(this.sim.s.trays); snd.play('fling'); v.dist = was.dist; v.pitch = .62; }
    for (let i = 0; i < 40; i++) { await wait(.1); v.yaw = Math.min(1.45, v.yaw + .012); } el('hud').style.visibility = el('marks').style.visibility = ''; w.view.y = .4; Object.assign(v, was); this.cine = 0; await M.card(T.win[0], `<p>${T.win[1]}</p>`, 'Nobody touch it');
  }); }
  visit(v) { this.big(async () => { if (this.sim.visitor?.v !== v) return; const r = await visit(this.sim, v, this.world.crumb.face); this.world.emote('raccoon', r.ok ? 'cheer' : 'think', 2); }); }
  toy() { if (!this.sim.toy) return; this.big(async () => { const place = this.sim.s.place, r = await playToy(this.sim, this.world); if (!r) return; const good = !r.did || r.ok !== false && !r.did.some(([k, n]) => k === 'broken' || n < 0); this.world.emote('raccoon', good ? 'cheer' : 'think', 2); if (r.did && good) this.world.fx.confetti({ ...this.sim.crumbPos, y: 1 }, 40); if (Math.random() < .5) setTimeout(() => this.ui.say(pick(CRUMB_ON[place])), 900); }); }
  notYet() { return { alley: 'Empty. People need time to throw things away.', lab: 'The hall\'s still being swept.', ferry: 'The captain\'s asleep. Give him a moment.', moon: 'Only noise right now.' }[this.sim.s.place]; }
  hatSay() { this.world.crumb.bump = 1; this.ui.crumb('hat'); }
  // play, twice as fast, stop
  speed(n) { this.rate = n ?? { 1: 2, 2: 0, 0: 1 }[this.rate]; const b = this.ui.e.spd; b.innerHTML = icon(['pause', 'play', 'fast'][this.rate]); b.classList.toggle('on', this.rate !== 1); document.body.classList.toggle('stop', !this.rate); snd.play(this.rate ? 'speed' : 'pause'); }
  magnets() { for (const [, n, , , hat] of check(this.sim)) { this.ui.news(`${icon('fridge')} New magnet: <b>${n}</b>${hat ? '. It came with a hat!' : ''}`, 'good'); snd.play('magnet'); if (hat) setTimeout(() => this.ui.crumb('hat'), 1500); } }
  pitch() { this.big(async () => { await M.pitch(this.sim); this.sim.calling = false; }); }
  missed() { this.sim.calling = false; this.sim.s.callT = 100; this.ui.news('You missed the shark. It\'ll call again soon.'); }
  move() { const to = this.sim.nextPlace; if (!this.rooms[to]) { snd.play('ui_no'); this.ui.news(`${PLACES[to].name} is still being built. Your save will be fine until then.`); return; } this.big(async () => {
    const f = document.createElement('div'); f.className = 'fade'; el('top').append(f); await wait(.05); f.classList.add('on'); snd.play('whoosh'); await wait(.5); const n = this.sim.nextPlace; if (!this.sim.moveOut()) { f.remove(); return; } if (n === 'ferry') setTimeout(() => snd.play('foghorn'), 900); this.ui.clearMarks(); f.innerHTML = `<p>moving to</p><h1>${PLACES[n].name}</h1><p>${PLACES[n].blurb}</p>`; await Promise.all([this.world.enter(n), wait(2.6)]); this.tune(); this.outfit(); f.classList.remove('on'); setTimeout(() => f.remove(), 500); setTimeout(() => this.ui.crumb('move'), 1500);
  }); }
  listen() {
    const { sim, world: w, ui: u } = this, at = uid => { const it = sim.item(uid); return it ? { ...sim.pos(it), y: w.items.get(uid)?.h || 1 } : sim.crumbPos; };
    w.onLand = () => { snd.play('place'); w.shake = Math.max(w.shake, .25); };
    w.onOrbit = () => snd.play('orbit_ping'); w.onGulp = () => { snd.play('hole_gulp'); setTimeout(() => snd.play('hole_burp'), 900); };
    const on = {
      phase: it => { w.look(it); snd.any('build_clank', 3); w.emote('raccoon', 'cheer', 1); }, built: (it, P) => { w.items.get(it.uid).huge?.built(); snd.play('build_done'); u.news(`<b>${ITEMS[it.id].name}:</b> ${P[0]}, done`, 'good'); w.emote('raccoon', 'cheer', 2); setTimeout(() => u.say(pick(HUGE.built)), 900); }, ignited: () => { }, flip: v => { const it = sim.s.items.find(i => i.id === 'maybe'); w.items.get(it?.uid)?.huge?.flip(v); snd.play('quantum_flip', { vol: .35 }); },
      fling: n => { const it = sim.s.items.find(i => i.id === 'flinger'); w.items.get(it.uid)?.huge?.fling(n); snd.play('fling'); if (Math.random() < .3) u.say(pick(HUGE.fling)); }, eaten: (it, H) => { u.news(`${pick(HUGE.eaten)} ${ITEMS[it.id].name}.`, 'bad'); w.eat(it.uid, H.uid); snd.play('whoosh'); w.emote('raccoon', 'panic', 2); },
      buy: it => { snd.play('buy'); w.addItem(it); }, unboxed: it => { w.look(it); const m = w.items.get(it.uid); m.bump = 1; w.fx.puff(m.root.position, 12, '#c69664'); snd.play('pickup'); w.syncCables(); }, moved: it => { w.placeItem(it); w.items.get(it.uid).bump = 1; w.syncCables(); snd.play('place'); }, sold: (it, b) => { const p = w.items.get(it.uid)?.root.position; if (p) { w.fx.puff(p); u.float(p, '+$' + M.short(b)); } snd.play('sell'); w.removeItem(it.uid); },
      plug: it => { snd.play('cable_plug'); w.syncCables(); const p = w.plugPos(it.uid); w.fx.sparks(p, 6); w.look(it); w.items.get(it.uid).bump = .8; }, unplug: it => { w.syncCables(); w.look(it); },
      gig: () => snd.play('ui_tap'), gigdone: (g, ok, pay) => { const p = sim.crumbPos; u.float({ ...p, y: w.crumb.h }, '+$' + M.short(pay), !ok); w.fx.coins({ ...p, y: w.crumb.h * .6 }); snd.play(ok ? 'coin' : 'wind_down'); u.news(msg(g, ok ? g.done : g.fail), ok ? 'raw good' : 'raw bad'); w.crumb.bump = 1; w.crumb.face.set(ok ? 'happy' : 'bad', 2.5); if (ok && Math.random() < .2) setTimeout(() => u.crumb('gig'), 700); if (!ok && Math.random() < .5) setTimeout(() => u.crumb('bad'), 700); u.e.box.classList.remove('bump'); void u.e.box.offsetWidth; u.e.box.classList.add('bump'); }, gigfail: g => { u.news(`<b>${g.who}:</b> ${pick(NEWS.gigfail)}`, 'bad'); snd.play('wind_down'); },
      incident: (n, q) => { if (n.kind === 'spot') w.addSpot(n); if (this.started) u.addInc(n); if (n.uid) { const it = sim.item(n.uid); w.look(it); } if (q) return; snd.play({ broken: 'zap', fire: 'explosion_small', tripped: 'breaker', chewed: 'cable_pop', tantrum: 'alarm', spot: 'whoosh', hungry: 'hole_hungry' }[n.kind]); if (n.kind === 'fire') { w.shake = .8; snd.play('alarm'); if (sim.s.staff.possum) snd.play('possum_scream'); if (Math.random() < .5) u.crumb('fire'); w.crumb.face.set('fire', 3); } if (n.kind === 'tripped') { w.shake = .4; if (Math.random() < .6) u.crumb('power'); } if (n.kind === 'tantrum') u.crumb('sulk'); w.emote('raccoon', 'panic', 1.2); },
      solved: (n, a, tape) => { u.unmark('i' + n.id); w.removeSpot(n.id); if (n.uid) { const it = sim.item(n.uid), m = w.items.get(n.uid); if (it) { w.look(it); m.bump = 1; } w.syncCables(); } const p = a; w.fx.puff({ x: p.x, z: p.z }, 8); snd.play(n.kind === 'fire' ? 'extinguish' : tape ? 'tape3' : 'fix_done'); if (n.kind === 'hungry') { const H = w.items.get(n.uid)?.huge; if (H) H.gulp = 1; w.onGulp(); } if (n.kind === 'tantrum') { if (a.id === 'raccoon') u.talk(); } else if (a.id === 'raccoon' && !sim.incidents.length) w.emote('raccoon', 'cheer', 1.4); },
      cleared: n => { u.unmark('i' + n.id); w.removeSpot(n.id); }, begin: (a, j) => { if (j.kind === 'tape') { snd.any('tape', 3); setTimeout(() => snd.any('tape', 3), 450); } else if (j.kind === 'fix' || j.kind === 'untape') { snd.any('wrench', 2, { vol: a.id === 'raccoon' ? 1 : .4 }); if (j.dur > 3) setTimeout(() => snd.any('wrench', 2, { vol: .7 }), 1500); } else if (j.kind === 'douse') snd.play('extinguish'); if (a.id === 'goose') snd.play('goose_honk'); if (a.id === 'capybara') snd.play('capy_hum'); if (a.id === 'goose') w.emote('goose', 'honk', 1); },
      queued: a => { if (a.id === 'raccoon' && this.started) snd.any('rac_chitter', 3, { vol: .6, gap: .5 }); }, hired: (id, l) => { snd.play('levelup'); if (l === 1) { w.addActor(id); u.news(`<b>${STAFF[id].name}</b> works here now. The contract is a napkin.`, 'good'); setTimeout(() => u.say(STAFF[id].quit, id), 1200); if (id === 'pigeon') snd.play('pigeon_coo'); } },
      tick: g => { if (this.started) { snd.play('levelup'); u.news(`${g[2]}: done`, 'good'); } }, stage: (S, prev) => this.big(async () => { w.fx.confetti({ x: sim.workers.raccoon.x, z: sim.workers.raccoon.z, y: 0 }); w.emote('raccoon', 'cheer', 3); await wait(.7); await M.stageCard(S, prev, sim.s.stage + 1); this.outfit(); const n = crumbForm(sim.s.place, sim.s.stage); if (n !== w.crumb.form) { await w.setCrumb(n); w.crumb.bump = 1; w.fx.puff(w.crumb.root.position, 20); setTimeout(() => u.say(sim.s.brain < 3 ? 'new box. it has a light' : sim.s.brain < 5 ? 'i live in the microwave now! it has a light' : 'A microwave. It has a light, that\'s nice.'), 900); } }),
      toy: () => { }, sail: () => { u.news('We\'re moving!', 'good'); w.emote('raccoon', 'cheer', 2); }, storm: () => { u.news(pick(STORM), 'vv v-captain'); say('captain', 6); w.storm = 9; w.shake = .8; snd.play('whoosh'); snd.play('explosion_small', { vol: .4 }); w.emote('raccoon', 'panic', 2); }, ahoy: p => { u.news(`Land! That must be <b>${PORTS[p][0]}</b>.`, 'good'); snd.play('foghorn'); }, splash: () => { w.shake = .3; u.news('A socket got wet. Less water would help. Or fewer sockets.', 'bad'); },
      byitself: n => { const p = sim.incPos(n) || sim.crumbPos, c = sim.crumbPos; w.crumb.bump = 1; w.fx.suck({ x: c.x, y: w.crumb.h * .5, z: c.z }, { x: p.x, y: .8, z: p.z }, 7, '#9fe0c4'); u.float({ x: p.x, y: 1.4, z: p.z }, 'fixed itself'); },
      autobuy: id => { w.crumb.bump = 1; if (sim.s.autoN === 1) u.say('I bought something. It was on offer.'); if (this.time > (this.told || 0)) { this.told = this.time + 45; u.news(`Crumb bought <b>${ITEMS[id].name}</b>.`); } },
      promise: ok => { u.news(ok ? NEWS.promiseOk : NEWS.promiseBad, ok ? 'good' : 'bad'); snd.play(ok ? 'hype' : 'wind_down'); }, call: () => u.call(), offer: () => { },
      upgraded: it => { w.dressItem(it); w.items.get(it.uid).bump = 1; snd.play(it.up === 1 ? 'googly' : 'upgrade'); w.fx.confetti({ ...sim.pos(it), y: 1 }, 24); }, taped: it => w.look(it), untaped: it => w.look(it),
      shed: l => { u.news(`Too many plugs in there. I pulled out ${l.length > 1 ? l.length + ' of them' : `the ${ITEMS[l[0].id].name}`}.`, 'bad'); w.emote('raccoon', 'think', 1.5); },
      appstart: () => { w.crumb.bump = 1; w.crumb.face.set('think', 3); }, launch: (a, was) => this.big(async () => { await launch(sim, a, was, w.crumb.face); if (a.stars >= 4) w.fx.confetti({ ...sim.crumbPos, y: 1 }, 80); setTimeout(() => u.crumb(a.stars >= 2.5 ? 'app' : 'bad'), 900); }),
      passed: (id, cash) => this.big(async () => { await overtake(sim, id, cash, w.crumb.face); w.fx.confetti({ ...sim.crumbPos, y: 1 }, 70); setTimeout(() => u.crumb('rank'), 900); }),
      rival: id => { const R = RIVALS.find(x => x.id === id); if (Math.random() < .5) u.news(pick(R.move), 'bad'); else { u.news(`<small>${R.name}</small>${pick(R.taunt)}`, 'vv v-' + id); say(id, 5); } snd.play('rank_down'); }, trend: c => { if (sim.s.launched) u.news(`${TRENDS[c]} Good time for a <b>${CROWDS[c].name.toLowerCase()}</b> app.`); },
      knock: v => { if (this.started) u.knock(v); }, left: () => u.unknock(), skill: (k, n) => { snd.play('skill_up'); u.news(`${icon(SKILLS[k].icon)} ${SKILLS[k].name} is <b>${n}</b> now`, 'good'); },
      singularity: () => this.big(async () => { u.clearMarks(); el('marks').style.display = el('hud').style.display = 'none'; store.del(); await M.ending(sim, w, async keep => { const n = newState({ keep, ng: sim.s.ng }); this.wiped = false; store.set({ q: w.q, vol: snd.vol, s: n }); this.wiped = true; location.reload(); }); }),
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
      if (h.uid) u.tapItem(h.uid); else if (h.inc) { const n = this.sim.incidents.find(i => i.id === h.inc); if (n) u.tapInc(n); } else if (h.crumb) { const n = this.sim.incidents.find(i => i.kind === 'tantrum'); if (n) return u.tapInc(n); if (this.sim.ready) return u.open('crumb'); w.crumb.bump = 1; w.crumb.face.set('happy', 1.5); u.crumb('poke'); snd.play('ding_toast'); } else if (h.actor) { w.emote(h.actor, h.actor === 'raccoon' ? 'think' : 'cheer', 2); snd.play({ raccoon: 'rac_chitter1', pigeon: 'pigeon_coo', goose: 'goose_honk', capybara: 'capy_hum', possum: 'possum_scream' }[h.actor]); if (h.actor === 'raccoon') u.say(pick(['?', 'i have a plan. it\'s tape', 'don\'t look at the cables', 'is it meant to hum']), 'raccoon'); }
    };
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up); c.addEventListener('wheel', e => { e.preventDefault(); w.zoom(Math.exp(e.deltaY * .001)); }, { passive: false });
    this.keys = new Set(); addEventListener('keydown', e => { const k = e.key.toLowerCase(); this.keys.add(k); if (!this.started || this.busy) return; if (k === 'escape') { u.close(); u.endMode(); u.pop(); } if (k === 'r' && u.mode?.type === 'place') { u.mode.rot = (u.mode.rot + 1) % 4; u.ghost(); } if (k === ' ') { e.preventDefault(); this.speed(); } const n = { 1: 'build', 2: 'gigs', 3: 'apps', 4: 'crumb', 5: 'team', 6: 'chart' }[k]; if (n && !u.e[n === 'chart' ? 'rk' : n].hidden) u.sheet === n ? u.close() : u.open(n); }); addEventListener('keyup', e => this.keys.delete(e.key.toLowerCase())); addEventListener('blur', () => this.keys.clear());
    document.addEventListener('gesturestart', e => e.preventDefault()); document.addEventListener('visibilitychange', () => { if (document.hidden) this.save(); }); addEventListener('pagehide', () => this.save());
  }
  loop(now) {
    requestAnimationFrame(t => this.loop(t)); const real = (now - this.last) / 1000, dt = Math.min(.1, Math.max(0, real)); this.last = now; this.time = (this.time || 0) + dt; const w = this.world, s = this.sim;
    if (!this.pause) { for (let i = 0; i < this.rate && !this.pause; i++) s.tick(dt); this.ui.incState(); if ((this.magT = (this.magT || 0) + dt) > 1.2) { this.magT = 0; this.magnets(); } if (this.rate && s.appPay > 0 && (this.coinT = (this.coinT || 0) - dt) < 0) { this.coinT = 2.4 + Math.random(); const p = s.crumbPos; w.fx.coins({ ...p, y: w.crumb.h * .7 }, 3); this.ui.float({ ...p, y: w.crumb.h }, '+$' + M.short(s.appPay * 3)); } if ((this.saveT = (this.saveT || 0) + dt) > 8) { this.saveT = 0; this.save(); } if (s.s.place === 'ferry' && (this.gullT = (this.gullT ?? 12) - dt) < 0) { this.gullT = 25 + Math.random() * 50; snd.play(Math.random() < .8 ? 'gull' : 'foghorn', { vol: .4 }); } if ((this.idleT -= dt) < 0) { this.idleT = 22 + Math.random() * 25; if (!s.sulk) this.ui.crumb('idle'); } }
    const k = this.keys, v = dt * 420; if (k?.size && this.started && !this.busy) { if (k.has('w') || k.has('arrowup')) w.pan(0, v); if (k.has('s') || k.has('arrowdown')) w.pan(0, -v); if (k.has('a') || k.has('arrowleft')) w.pan(v, 0); if (k.has('d') || k.has('arrowright')) w.pan(-v, 0); if (k.has('q')) w.turn(dt); if (k.has('e')) w.turn(-dt); }
    if ((this.hudT = (this.hudT || 0) + dt) > .15) { this.hudT = 0; if (this.started) this.ui.hud(); }
    if (this.started && (this.purrT = (this.purrT || 0) - dt) < 0) { this.purrT = .3; const near = { donut: ['plasma_loop', .4], maybe: ['quantum_loop', .25], hole: ['hole_loop', .35] }; for (const id in near) { const it = s.s.items.find(i => i.id === id && i.live && i.on), p = it && s.pos(it), d = p ? Math.hypot(p.x - w.view.x, p.z - w.view.z) + w.view.dist * .35 : 99; snd.purr(near[id][0], it && !this.busy || it && this.cine ? near[id][1] * Math.max(0, 1 - d / 17) : 0); } }
    if (this.busy && !this.cine && !w.finale && (this.skip = !this.skip)) { this.owed = (this.owed || 0) + dt; return; }
    w.frame(Math.min(.1, dt + (this.owed || 0)), this.time); this.owed = 0; this.ui.frame(); this.watch(real);
  }
  // step the picture down once if this device cannot keep up
  watch(dt) { if (document.hidden || dt > .5) return; this.n = (this.n || 0) + 1; this.acc = (this.acc || 0) + dt; if (this.n === 150) { const f = this.n / this.acc; if (f < 33 && this.world.q > 0 && !this.noauto) this.world.setQuality(this.world.q - 1); this.n = this.acc = 0; } }
}
const g = window.game = new Game(); g.boot().catch(e => { console.error(e); const p = el('load').querySelector('p'); if (!p) return; p.textContent = 'Sorry, it won\'t start. It says: ' + e.message; const b = document.createElement('button'); b.className = 'btn m'; b.textContent = 'Turn it off and on again'; b.onclick = async () => { try { for (const r of await navigator.serviceWorker?.getRegistrations() || []) await r.unregister(); for (const k of await caches.keys()) await caches.delete(k); } catch { } location.replace(location.pathname + '?fresh=' + Date.now()); }; el('load').append(b); });

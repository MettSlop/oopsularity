import * as THREE from 'three';
import { icon } from './icons.js';
import { ITEMS, STAGES, STAFF, PLACES, INCIDENTS, MAX_TRAYS, trayCost, UPS, BRAINS } from './data.js';
import { crumbSays, TALKS, TALKS_BIG, HUGE } from './lines.js';
import { short, face, tap, full } from './moments.js';
import { Sheets } from './sheets.js';
import { box } from './fridge.js';
import { HOW } from './howto.js';
import * as snd from './audio.js';
import { canInstall, install } from './app.js';
const $ = (h, c) => { const d = document.createElement(h); if (c) d.className = c; return d; }, pick = a => a[Math.random() * a.length | 0], el = id => document.getElementById(id);
const INC = { broken: 'fix', fire: 'fire', tripped: 'zap', chewed: 'plug', tantrum: 'sad', spot: 'spot', hungry: 'comfy' };

export class UI {
  constructor(sim, world, game) {
    this.sim = sim; this.w = world; this.game = game; this.marks = new Map(); this.mode = null; this.tab = 'compute'; this.quiet = 0;
    const DOCK = [['build', 'Build', 'build'], ['gigs', 'Gigs', 'gig'], ['apps', 'Apps', 'app'], ['crumb', 'Crumb', 'crumb'], ['team', 'Team', 'team']];
    el('hud').innerHTML = `<div class="bar"><div class="cash paper"><b></b><small></small></div><button class="stats" aria-label="How is it going?"><span class="stat">${icon('think')}<span class="tp"></span></span><span class="stat h">${icon('hype')}<span class="t"><i></i></span><span>Hype</span></span><span class="stat j">${icon('tape')}<span class="t"><i></i></span><span>Tape</span></span></button><div class="side"><button class="round gear" aria-label="Settings">${icon('gear')}</button><button class="round spd" aria-label="Speed">${icon('play')}</button><button class="round rk" aria-label="The Chart" hidden>${icon('chart')}<b></b></button></div></div><div class="left"><button class="goal paper"></button><div class="gigs"></div></div><div class="news" role="status"></div><div class="dock">${DOCK.map(([a, b, c]) => `<button class="paper" data-s="${a}" hidden>${icon(c)}${b}</button>`).join('')}</div>`;
    const h = this.h = el('hud'), q = s => h.querySelector(s); this.e = { cash: q('.cash b'), slop: q('.cash small'), box: q('.cash'), tps: q('.tp'), hype: q('.h i'), tape: q('.j i'), goal: q('.goal'), glist: q('.gigs'), news: q('.news'), spd: q('.spd'), rk: q('.rk') };
    const toggle = n => () => this.sheet === n ? this.close() : this.open(n); h.querySelectorAll('.dock button').forEach(b => { this.e[b.dataset.s] = b; b.onclick = toggle(b.dataset.s); });
    q('.stats').onclick = toggle('info'); this.e.rk.onclick = toggle('chart'); this.e.spd.onclick = () => this.game.speed();
    this.e.goal.onclick = e => { const l = e.target.closest('li'); snd.play('ui_tap'); if (l) { this.sim.s.seen.how = 1; this.how(+l.dataset.i); } else this.e.goal.classList.toggle('min'); }; q('.gear').onclick = () => this.settings(); h.style.display = 'none';
  }
  // menus show up when they start to matter
  reveal(quiet) {
    const n = this.sim.s.stage, on = { build: 1, gigs: n >= 1, apps: n >= 4, crumb: n >= 3 || this.sim.s.brain > 1 || this.sim.ready, team: n >= 4, rk: n >= 9 };
    for (const k in on) if (on[k] && this.e[k].hidden) { this.e[k].hidden = false; if (!quiet && k !== 'build') { this.e[k].classList.add('new'); snd.play('unlock'); setTimeout(() => this.e[k].classList.remove('new'), 9000); } }
  }
  // ---- numbers, a few times a second --------------------------------------------------------------
  hud() {
    const s = this.sim.s, e = this.e, S = STAGES[s.stage], set = (n, v) => { if (n._v !== v) { n._v = v; n.innerHTML = v; } };
    set(e.cash, '$' + short(s.cash)); set(e.slop, s.flow > .02 && s.earned > 0 ? `+$${short(s.flow * 60)}/min` : 'no income yet'); set(e.tps, `<b>IQ ${s.brain > 11 ? '∞' : short(2 * BRAINS[s.brain].x)}</b> ${short(this.sim.tps)} thinks/s`); e.hype.style.width = s.hype + '%'; e.tape.style.width = this.sim.jank + '%'; e.hype.closest('.stat').hidden = s.stage < 2; e.tape.closest('.stat').hidden = s.stage < 4 && !s.tapes;
    set(e.goal, `<h3>${S.title}</h3><span class="no">${s.stage + 1}/${STAGES.length}</span><ul>${S.goals.map((g, i) => { const p = this.sim.progress(g), y = s.ticks?.[i]; return `<li data-i="${i}" class="${y ? 'y' : ''}"><span>${g[2]}</span>${y || p.n === 1 ? '' : `<em>${g[0] === 'rank' ? '#' + this.sim.rank : short(Math.min(p.v, p.n)) + '/' + short(p.n)}</em>`}</li>`; }).join('')}${s.promise ? `<li style="color:var(--bad)"><span>You promised ${short(s.promise.tps)} thinks/s</span><em>${Math.max(0, s.promise.end - s.t) | 0}s</em></li>` : ''}</ul>`);
    set(e.glist, s.gigs.map(g => `<div class="gg ${s.t > g.end - 15 ? 'late' : ''}"><div>${g.who}</div><div class="t"><i style="width:${100 - g.left / g.work * 100 | 0}%"></i></div></div>`).join(''));
    this.reveal(); this.toy(); if (!e.rk.hidden) set(e.rk.querySelector('b'), '#' + this.sim.rank);
    const badge = (b, n, hot) => { b.classList.toggle('hot', !!hot); let x = b.querySelector('b'); if (n) { x ||= b.appendChild($('b')); x.textContent = n; } else x?.remove(); };
    badge(e.gigs, s.offers.length, s.offers.length && !s.gigs.length); badge(e.crumb, 0, this.sim.ready); badge(e.apps, 0, this.sim.appSlots > s.apps.length && !s.apps.some(a => a.left > 0) && (!s.launched || s.apps.length === 0)); badge(e.team, Object.keys(STAFF).filter(i => s.stage + 1 >= STAFF[i].at && !s.staff[i] && s.cash >= STAFF[i].price).length); badge(e.build, 0, this.sim.nextPlace && s.cash >= PLACES[this.sim.nextPlace].cost);
    el('vig').classList.toggle('hot', this.sim.incidents.some(i => i.kind === 'fire')); snd.fire(this.sim.incidents.some(i => i.kind === 'fire') && !this.game.pause); this.coach(); if (this.sheet && this.live) this.live();
  }
  how(i) { const S = this.sim.s, g = STAGES[S.stage].goals[i]; if (!g || S.ticks?.[i]) return; this.hint = [HOW[g[0]]?.(this.sim, g) || '', this.sim.s.t + 9 * Math.max(1, this.game.rate), S.stage, i]; }
  coach() {
    const sim = this.sim, s = sim.s, it = s.items[0], idle = s.items.find(i => i.state === 'ok' && sim.needsFeed(i) && i.feed == null && !sim.incidents.some(n => n.uid === i.uid)); let t = '';
    const tips = [
      [s.stage === 0 && !it, 'Tap <b>Build</b> and buy a Number Pizza. It counts as a computer.'],
      [s.stage === 0 && it && it.feed == null, 'It needs power. Tap the pizza, then <b>Plug in</b>.'],
      [s.stage < 3 && idle, 'Tap the <b>plug sign</b>. That one isn\'t plugged in.'],
      [sim.incidents.length && s.incidentsDone < 2, 'Something broke! <b>Tap the red bubble.</b> Tape is fast, but too much tape makes more things break.'],
      [s.stage === 1 && !s.gigsDone && !s.gigs.length && s.offers.length, 'Someone wants to pay you! Tap <b>Gigs</b> and take one that says Easy.'],
      [s.stage === 1 && sim.tps < 2, 'More machines, more thinks. Tap <b>Build</b>.'],
      [sim.ready && s.brain === 1, 'Crumb is ready to train. Tap <b>Crumb</b>.'],
      [s.stage === 3 && !sim.ready && s.split < .3, 'Tap <b>Crumb</b> and pull the slider to Study.'],
      [s.stage === 4 && !s.apps.length, 'Tap <b>Apps</b> and invent one. You pick what it does and who it\'s for.'],
      [s.stage === 2 && s.gigsDone > 1 && !s.seen.how, 'Not sure what to do? Tap a <b>goal</b> up there.'],
      [this.visiting && s.visits < 1, 'Somebody\'s at the door! Tap them.'],
      [this.sim.toyReady && !s.toy.used[s.place] && !sim.incidents.length && s.t - (s.base.t0 || 0) > 12, this.sim.toy?.tip],
      [s.stage === 9 && !s.seen.h_chart, 'Tap the <b>#10</b> up there. That\'s you.'],
    ]; const H = this.hint; if (H && (s.t > H[1] || s.stage !== H[2] || s.ticks[H[3]])) this.hint = null; t = (this.sheet || this.mode ? null : this.hint ? [1, H[0]] : tips.find(x => x[0]))?.[1] || '';
    if (s.t - (s.base.t0 ?? s.t) > 150 && !this.hint && !t && !this.sheet && !this.mode && s.t > (this.nag || 0)) { this.nag = s.t + 200; const i = STAGES[s.stage].goals.findIndex((g, i) => !s.ticks[i]); if (i >= 0) this.how(i); }
    if (!t && !this.sheet && !this.mode) { const g = STAGES[s.stage].goals.find(g => g[0] === 'mega'), m = g && s.items.find(i => i.id === g[1]); if (g && !m) t = 'Tap <b>Build</b>, then <b>Huge</b>. It takes up a lot of floor, so make some room first.'; else if (m && !m.need && !m.on && (!sim.nextPhase(m) || s.cash >= sim.nextPhase(m)[1])) t = `Tap <b>${ITEMS[m.id].name}</b> for the next step.`; }
    if (t === this.ct) return; this.ct = t; this.ce?.remove(); this.ce = null; if (t) { this.ce = $('div', 'coach paper taped'); this.ce.innerHTML = t; this.h.append(this.ce); }
  }
  news(t, c = '') { const d = $('div', c); d.innerHTML = t; this.e.news.append(d); while (this.e.news.children.length > 3) this.e.news.firstChild.remove(); setTimeout(() => d.remove(), 3200 + d.textContent.length * 28); }
  // the number on top gets a kick when Crumb got cleverer
  pump() { const b = this.sim.s.brain, k = BRAINS[b].x / BRAINS[b - 1].x, e = this.e.tps; this.hud(); e.classList.remove('pump'); void e.offsetWidth; e.classList.add('pump'); const c = this.w.crumb; if (b < 12) this.float({ ...this.sim.crumbPos, y: c.h + .5 }, `<b class="times">x${k % 1 ? k.toFixed(1) : k}</b>`); }
  // ---- things pinned to the world --------------------------------------------------------------------
  mark(key, pos, html) { let m = this.marks.get(key); if (!m) { m = { el: $('div', 'mk') }; el('marks').append(m.el); this.marks.set(key, m); } m.pos = pos; if (html != null) m.el.innerHTML = html; return m.el; }
  unmark(k) { const m = this.marks.get(k); if (m) { m.el.remove(); this.marks.delete(k); } }
  clearMarks() { for (const k of [...this.marks.keys()]) this.unmark(k); }
  frame() { for (const [k, m] of this.marks) { const p = m.pos(); if (!p) { this.unmark(k); continue; } const q = this.w.screen(p); if (/^(i|s|pop|door|n\d|z)/.test(k)) { const a = k === 'pop' ? Math.min(this.w.w / 2, (m.el.firstChild.offsetWidth || 200) / 2 + 6) : k.startsWith('say') ? 95 : k === 'door' || k[0] === 'z' ? 62 : k[0] === 's' ? 52 : 30; q.x = Math.max(a, Math.min(this.w.w - a, q.x)); q.y = Math.max(k === 'pop' ? 230 : k === 'door' ? 220 : 130, Math.min(this.w.h - 90, q.y)); } m.el.style.transform = `translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px)`; if (m.tick) m.tick(); } }
  float(p, text, bad) { const k = 'f' + Math.random(), v = new THREE.Vector3(p.x, p.y ?? 1.2, p.z); this.mark(k, () => v, `<div class="fl ${bad ? 'bad' : ''}">${text}</div>`); setTimeout(() => this.unmark(k), 1200); }
  // Crumb says something, as clever as it is by now
  crumb(kind) { this.say(crumbSays(kind, this.sim.s.brain)); }
  say(text, who = 'crumb') {
    const w = this.w, pos = who === 'crumb' ? () => w.crumb && new THREE.Vector3(w.crumb.root.position.x, w.crumb.h + .25, w.crumb.root.position.z) : () => { const a = this.sim.workers[who]; return a && new THREE.Vector3(a.x, 1.25, a.z); };
    if (who === 'crumb') { w.crumb.face.talk = Math.min(2.4, .4 + text.length * .045); for (let i = 0; i < Math.min(6, 1 + text.length / 7); i++) setTimeout(() => snd.any('crumb_blip', 5, { rate: 1.25 - this.sim.s.brain * .045 + Math.random() * .2, vol: .7 }), i * 92); }
    this.mark('say' + who, pos, `<div class="say ${who === 'crumb' ? '' : 'rac'}">${text}</div>`); clearTimeout(this['st' + who]); this['st' + who] = setTimeout(() => this.unmark('say' + who), 2200 + text.length * 45);
  }
  incPos(n) { if (n.kind === 'tantrum') { const c = this.w.crumb; return c && new THREE.Vector3(c.root.position.x, c.h + .1, c.root.position.z); } if (n.uid != null) return this.w.items.has(n.uid) ? this.w.top(n.uid) : null; if (n.src) { if (typeof n.src === 'number') return this.w.items.has(n.src) ? this.w.top(n.src) : null; const o = this.sim.srcOf(n.src); return o && new THREE.Vector3(o.x, o.y + .35, o.z); } return new THREE.Vector3(n.x, .55, n.z); }
  addInc(n) { this.mark('i' + n.id, () => this.incPos(n), `<button class="inc" aria-label="${n.text || INCIDENTS[n.kind].name}">${icon(INC[n.kind])}</button>`).firstChild.onclick = () => this.tapInc(n); }
  // signs over things that wait for you: no plug, or a socket that is about to blow
  signs() {
    const sim = this.sim, want = new Set();
    for (const it of sim.s.items) if (it.state === 'ok' && sim.needsFeed(it) && it.feed == null && (it.phase == null || it.on) && !sim.incidents.some(n => n.uid === it.uid) && this.mode?.uid !== it.uid) { const k = 'n' + it.uid; want.add(k); if (!this.marks.has(k)) this.mark(k, () => this.w.items.has(it.uid) ? this.w.top(it.uid) : null, `<button class="inc no" aria-label="Not plugged in">${icon('plug')}</button>`).firstChild.onclick = () => { snd.play('ui_tap'); this.pop(); this.cable(it.uid); }; }
    for (const id in sim.net) { const N = sim.net[id], src = isNaN(id) ? id : +id; if (sim.trip[id] || !N.cap || N.load <= N.cap * 1.001) continue; const k = 'z' + id; want.add(k); if (!this.marks.has(k)) this.mark(k, () => { const p = this.w.srcPos(src); return p && p.add({ x: 0, y: typeof src === 'string' ? .35 : (this.w.items.get(src)?.h || 1), z: 0 }); }, `<button class="over">${icon('zap')} <b></b><small>too much!</small></button>`).firstChild.onclick = () => { snd.play('cable_pop'); sim.shed(src); }; const b = this.marks.get(k).el.querySelector('b'), t = Math.round(N.load / N.cap * 100) + '%'; if (b.textContent !== t) b.textContent = t; }
    for (const k of [...this.marks.keys()]) if (/^[nz](\d|o\d)/.test(k) && !want.has(k)) this.unmark(k);
  }
  knock(v) { this.visiting = v; const L = this.sim.L.door; this.mark('door', () => new THREE.Vector3(L[0], 1.5, L[1]), `<button class="knock"><img src="${face(v.who)}" alt=""><b>Knock knock</b></button>`).firstChild.onclick = () => { snd.play('door_open'); this.unknock(); this.close(); this.endMode(); this.game.visit(v); }; snd.play('knock'); }
  // the one thing you can only do here
  toy() {
    const T = this.sim.toy, y = this.sim.s.toy; if (!T) return this.unmark('toy'); const rdy = this.sim.toyReady, pos = () => new THREE.Vector3(...T.at);
    const lab = y.sail ? y.sail.t > 0 ? `${Math.ceil(y.sail.t)}s` : 'Land ahoy!' : '', p = y.sail ? 100 - y.sail.t / y.sail.len * 100 : 100 - y.t / T.wait * 100, k = [this.sim.s.place, rdy, y.sail ? 1 : 0, T.dial && !rdy].join();
    if (this.tk !== k || !this.marks.has('toy')) { this.tk = k; this.mark('toy', pos, `<button class="tb ${rdy ? 'rdy' : T.dial ? 'dl' : 'zz'}" aria-label="${T.name}">${icon(y.sail && !rdy ? 'ferry' : T.icon)}<small></small></button>`).firstChild.onclick = () => { if (!rdy && !T.dial && !y.sail) { snd.play('ui_no'); this.news(this.game.notYet()); return; } snd.play('ui_tap'); this.pop(); this.close(); this.game.toy(); }; }
    const b = this.marks.get('toy').el.firstChild, s = b.querySelector('small'); if (!T.dial) b.style.setProperty('--p', p | 0); if (s.textContent !== lab) s.textContent = lab;
  }
  unknock() { this.visiting = null; this.unmark('door'); }
  incState() { this.signs(); for (const it of this.sim.s.items) if (it.phase != null) { const k = 'b' + it.uid; if (it.need) { const m = this.marks.get(k) || (this.mark(k, () => this.w.items.has(it.uid) ? this.w.top(it.uid) : null, '<div class="pg big"><i></i></div>'), this.marks.get(k)); m.el.querySelector('i').style.width = Math.min(100, it.work / it.need * 100) + '%'; } else this.unmark(k); } const R = this.sim.workers.raccoon, q = [R.cur, ...R.queue].filter(j => j?.inc != null), busy = new Set(Object.values(this.sim.workers).flatMap(w => w.cur?.inc ?? [])); for (const n of this.sim.incidents) { const b = this.marks.get('i' + n.id)?.el.firstChild; if (!b) continue; const i = q.findIndex(j => j.inc === n.id), on = i >= 0 || busy.has(n.id); if (b._q !== i + '' + on) { b._q = i + '' + on; b.classList.toggle('q', on); b.querySelector('i')?.remove(); if (i >= 0 && q.length > 1) { const x = $('i'); x.textContent = i + 1; b.append(x); } } } for (const w of Object.values(this.sim.workers)) { const j = w.cur, k = 'p' + w.id; if (j && j.kind !== 'build' && w.prog > 0 && j.dur > .5) { const m = this.marks.get(k); if (!m) this.mark(k, () => new THREE.Vector3(w.x, 1.3, w.z), '<div class="pg"><i></i></div>'); else m.el.querySelector('i').style.width = Math.min(100, w.prog / j.dur * 100) + '%'; } else this.unmark(k); } }
  tapInc(n) {
    snd.play('ui_tap'); this.pop(); const D = INCIDENTS[n.kind];
    if (n.kind === 'tantrum') { this.talkTo = n.id; }
    if (!D.tape) { this.sim.handle(n.id); return; }
    const f = this.sim.has('manual') && n.kind !== 'x' ? D.prop / 2 : D.prop;
    const e = this.mark('pop', () => this.sim.incidents.includes(n) ? this.incPos(n) : null, `<div class="act paper taped"><button class="btn">${n.kind === 'spot' ? 'Deal with it' : 'Repair'}<small>${f.toFixed(f % 1 ? 1 : 0)} s, properly</small></button><button class="btn t">Tape it<small>${D.tape.toFixed(0)} s, probably fine</small></button></div>`);
    const b = e.querySelectorAll('.btn'); b[0].onclick = () => { this.sim.handle(n.id); this.unmark('pop'); }; b[1].onclick = () => { this.sim.handle(n.id, true); this.unmark('pop'); };
    if (n.text) this.say(n.text + '.', 'raccoon');
  }
  pop() { this.unmark('pop'); }
  tapItem(uid) {
    const sim = this.sim, it = sim.item(uid); if (!it || it.state === 'box') return; const n = sim.incidents.find(i => i.uid === uid); if (n) return this.tapInc(n); snd.play('ui_tap'); const I = ITEMS[it.id]; if (I.k === 'mega') return this.tapHuge(it, I);
    const bits = []; if (I.t) bits.push(`${short(it.out || 0)} thinks/s`, `${it.temp | 0}°${it.temp > 68 ? ' too hot' : ''}`); if (I.gen || I.k === 'power') { const N = sim.net[I.gen ? uid : it.root]; if (N) bits.push(`${short(N.load)}/${short(N.cap)} W`); bits.push(`${sim.used(uid)}/${I.sockets} plugs`); } else if (I.watts) bits.push(`${short(sim.watts(it))} W`); if (it.tape) bits.push(`taped ×${it.tape}`); if (it.up) bits.push(`<b style="color:var(--good)">×${sim.up(it).x} from ${UPS[it.up].name.toLowerCase()}</b>`); const up = sim.upPrice(it); if (sim.needsFeed(it) && !it.live) bits.unshift('<b style="color:var(--bad)">no power</b>');
    const e = this.mark('pop', () => this.w.items.has(uid) ? this.w.top(uid) : null, `<div class="act paper taped" style="flex-direction:column"><p style="max-width:250px"><b class="d" style="font-size:18px">${I.name}</b><br>${bits.join(' · ')}</p><div style="display:flex;gap:6px;flex-wrap:wrap;justify-content:center">${sim.needsFeed(it) ? `<button class="btn ${it.feed == null ? '' : 'l'}" data-a="plug">${it.feed == null ? 'Plug in' : 'Cable'}</button>` : ''}${it.tape ? '<button class="btn t" data-a="untape">Un-tape<small>properly</small></button>' : ''}${up != null ? `<button class="btn" data-a="up" ${sim.s.cash < up ? 'disabled' : ''}>${UPS[(it.up || 0) + 1].name}<small>$${short(up)}</small></button>` : ''}<button class="btn m" data-a="move">Move</button><button class="btn r" data-a="sell">Sell<small>$${short(it.paid * .75)}</small></button></div></div>`);
    e.querySelectorAll('.btn').forEach(b => { b.style.minWidth = '66px'; b.onclick = () => { this.pop(); ({ plug: () => this.cable(uid), move: () => this.place(it.id, it), sell: () => sim.sell(uid), up: () => sim.upgrade(uid) || snd.play('ui_no'), untape: () => sim.order('raccoon', { kind: 'untape', uid, dur: 4 + it.tape * 2 }) })[b.dataset.a](); }; });
  }
  tapHuge(it, I) {
    const sim = this.sim, uid = it.uid, P = sim.nextPhase(it), done = it.phase + 1, all = I.phases.length; let main = '', line = I.does;
    if (it.need) { line = `Building: ${P[0]}. Everyone who\'s free is helping.`; main = ''; } else if (P) { line = `Next: <b>${P[0]}</b>`; main = `<button class="btn" data-a="phase">Build it<small>$${short(P[1])}</small></button>`; } else if (!it.on) { line = 'It\'s finished! Now one of us has to switch it on.'; main = `<button class="btn t" data-a="light">Switch it on<small>good luck</small></button>`; }
    else if (it.id === 'flinger') { const n = sim.s.trays; line = `<b>${n}</b> trays in orbit, +${n * 10}% thinks`; main = n < MAX_TRAYS ? `<button class="btn" data-a="fling">Fling one<small>$${short(trayCost(n))}</small></button>` : ''; }
    else if (it.id === 'maybe') { line = `Thinking ×${(sim.flip ?? 1)} right now. ${short(it.out || 0)} thinks/s`; main = '<button class="btn t" data-a="peek">Peek<small>don\'t</small></button>'; }
    else if (it.id === 'donut') { const N = sim.net[uid]; line = N ? `${short(N.load)}/${short(N.cap)} W · ${sim.used(uid)}/${I.sockets} plugs` : line; }
    else if (it.id === 'hole') line = sim.s.hunger > 40 ? 'It\'s full. I think it\'s purring.' : 'It\'s hungry. It keeps looking at the furniture.';
    const e = this.mark('pop', () => this.w.items.has(uid) ? this.w.top(uid) : null, `<div class="act paper taped" style="flex-direction:column"><p style="max-width:260px"><b class="d" style="font-size:20px">${I.name}</b><br>${line}${it.on && sim.needsFeed(it) && !it.live ? '<br><b style="color:var(--bad)">no power</b>' : ''}</p>${it.on ? '' : `<div class="steps">${I.phases.map((_, i) => `<i class="${i < done ? 'y' : ''}"></i>`).join('')}</div>`}<div style="display:flex;gap:6px;flex-wrap:wrap">${main}${sim.needsFeed(it) && it.phase === all - 1 ? `<button class="btn" data-a="plug">${it.feed == null ? 'Plug in' : 'Re-plug'}</button>` : ''}<button class="btn m" data-a="move">Move</button><button class="btn r" data-a="sell">Sell<small>$${short(it.paid * .75)}</small></button></div></div>`);
    const shut = () => this.pop(), again = () => { this.pop(); this.tapHuge(it, I); }; e.querySelectorAll('.btn').forEach(b => { b.style.minWidth = '66px'; b.onclick = () => ({
      phase: () => { if (sim.startPhase(uid)) shut(); else snd.play('ui_no'); }, light: () => { shut(); if (sim.needsFeed(it) && it.feed == null) { this.news('It needs a plug first.', 'bad'); return this.cable(uid); } this.game.light(uid); }, plug: () => { shut(); this.cable(uid); }, move: () => { shut(); this.place(it.id, it); },
      fling: () => { if (sim.fling()) setTimeout(() => { if (this.marks.has('pop')) again(); }, 100); else snd.play('ui_no'); }, peek: () => { sim.flipT = 0; this.w.items.get(uid).huge.peeked(); snd.play('quantum_peek'); this.say(pick(HUGE.peek)); setTimeout(() => { if (this.marks.has('pop')) again(); }, 500); },
      sell: () => { if (!b.dataset.sure) { b.dataset.sure = 1; b.innerHTML = 'Really?'; return; } shut(); sim.sell(uid); },
    })[b.dataset.a](); });
  }
  // ---- placing and cabling --------------------------------------------------------------------------------
  async place(id, it) {
    this.close(); this.pop(); const sim = this.sim, v = this.w.view, sp = it ? { c: it.c, r: it.r, rot: it.rot } : sim.freeSpot(id, { x: v.x, z: v.z }) || sim.freeSpot(id, null, 1); if (!sp) { this.news('No room left. Sell or move something first.', 'bad'); snd.play('ui_no'); return; }
    this.endMode(); this.mode = { type: 'place', id, uid: it?.uid, ...sp }; const M = this.mode; await this.w.showGhost(id); if (this.mode !== M) return this.w.hideGhost(); this.w.layGrid(it?.uid); if (it) this.w.items.get(it.uid).root.visible = false;
    const b = this.bar = $('div', 'place paper taped'); b.innerHTML = `<button class="btn l" aria-label="Cancel">${icon('no')}</button><button class="btn m" aria-label="Turn">${icon('turn')}</button><p class="warm"></p><button class="btn">${it ? 'Put here' : `Buy $${short(sim.price(id))}`}</button>`; this.h.append(b); const [x, t, , y] = b.children; x.onclick = () => { snd.play('ui_close'); this.endMode(); }; t.onclick = () => { M.rot = (M.rot + 1) % 4; snd.play('ui_tap'); this.ghost(); }; y.onclick = () => this.confirm(); this.h.querySelector('.dock').style.display = 'none'; this.ghost();
  }
  ghost() { const M = this.mode; M.ok = this.sim.fits(M.id, M.c, M.r, M.rot, M.uid); this.w.setGhost(M.id, M.c, M.r, M.rot, M.ok); this.bar.lastChild.disabled = !M.ok; const I = ITEMS[M.id], e = this.bar.querySelector('.warm'), p = this.sim.pos(M);
    if (I.heat) { const t = this.sim.warmth(M.id, M.c, M.r, M.rot, M.uid), [w, c] = t > 88 ? ['on fire soon', 'bad'] : t > 68 ? ['too hot', 'bad'] : t > 52 ? ['warm', 'risky'] : ['nice', 'good']; e.innerHTML = `<b class="${c}">${t | 0}°</b> ${w}`; }
    else if (I.cool) { const n = this.sim.s.items.filter(i => ITEMS[i.id].t && Math.hypot(this.sim.pos(i).x - p.x, this.sim.pos(i).z - p.z) < I.r + .3).length; e.innerHTML = `cools <b>${n}</b>`; } else e.innerHTML = '';
    if (this.sim.needsFeed({ id: M.id }) && I.k !== 'mega' && !this.sim.socketNear(M.id, M.c, M.r, M.rot, M.uid)) e.innerHTML = '<b class="bad">?</b> no free socket near here'; }
  ghostTo(p) { const M = this.mode, L = this.sim.L, [w, d] = this.sim.size(M), c = Math.max(0, Math.min(L.cols - w, Math.round(p.x + (L.cols - w) / 2))), r = Math.max(0, Math.min(L.rows - d, Math.round(p.z + (L.rows - d) / 2))); if (c !== M.c || r !== M.r) { M.c = c; M.r = r; snd.play('ui_tap', { vol: .35, gap: .06 }); this.ghost(); } }
  confirm() {
    const M = this.mode, sim = this.sim; if (!M.ok) { snd.play('ui_no'); return; }
    if (M.uid) { sim.move(M.uid, M.c, M.r, M.rot); this.endMode(); const it = sim.item(M.uid); if (it.feed == null && sim.needsFeed(it) && (it.phase == null || it.phase === 3) && !(sim.can('plug') && sim.findSocket(it))) this.cable(M.uid); return; }
    const it = sim.buy(M.id, M.c, M.r, M.rot); this.endMode(); if (!it) { snd.play('ui_no'); return; } if (ITEMS[M.id].k === 'mega' && !it.on) this.news('Tap it to build the rest.'); else if (sim.needsFeed(it) && !(sim.can('plug') && sim.findSocket(it))) this.cable(it.uid);
  }
  cable(uid) {
    this.endMode(); const sim = this.sim, it = sim.item(uid); if (!it) return; this.mode = { type: 'cable', uid }; snd.play('cable_grab'); this.h.querySelector('.dock').style.display = 'none'; const ids = [...sim.outlets.map(o => o.id), ...sim.s.items.filter(i => ITEMS[i.id].sockets && i.uid !== uid && (ITEMS[i.id].k !== 'mega' || i.on)).map(i => i.uid)]; let any = 0;
    for (const id of ids) { const ok = sim.canFeed(uid, id), root = sim.root(id), N = sim.net[root], far = !sim.reach(it, id); if (ok) any++; const over = N && N.load + sim.watts(it) > N.cap; const e = this.mark('s' + id, () => { const p = this.w.srcPos(id); return p && p.add({ x: 0, y: typeof id === 'string' ? .3 : (this.w.items.get(id)?.h || .5) + .2, z: 0 }); }, `<button class="sock ${ok ? '' : 'no'}">${icon('plug')} ${ok ? (N ? `${short(Math.max(0, N.cap - N.load))} W free` : 'no power') + (over ? ' (risky)' : '') : far ? 'too far' : 'full'}</button>`); e.firstChild.onclick = () => this.plug(id); }
    const b = this.bar = $('div', 'place paper taped'); b.innerHTML = `<button class="btn l" aria-label="Later">${icon('no')}</button><p>${any ? 'Drag the cable to a socket, or:' : 'No socket is close enough. Put a Plug Family nearby.'}</p>${any ? '<button class="btn m">Pick one for me</button>' : ''}`; this.h.append(b); b.children[0].onclick = () => this.endMode(); if (any) b.lastChild.onclick = () => this.plug(sim.bestFeed(uid) ?? ids.find(i => sim.canFeed(uid, i)));
  }
  plug(id) { const M = this.mode; if (M?.type !== 'cable') return; if (this.sim.plug(M.uid, id)) this.endMode(); else { snd.play('ui_no'); this.w.dragCable(M.uid, null); } }
  // nearest socket to a point on screen
  near(x, y) { let best = null, bd = 62; for (const [k, m] of this.marks) if (k[0] === 's' && !k.startsWith('say')) { const id = isNaN(k.slice(1)) ? k.slice(1) : +k.slice(1), p = this.w.screen(this.w.srcPos(id)), q = this.w.screen(m.pos()), d = Math.min(Math.hypot(p.x - x, p.y - y), Math.hypot(q.x - x, q.y - 14 - y)); if (d < bd) { bd = d; best = id; } } return best; }
  endMode() { const M = this.mode; this.mode = null; this.bar?.remove(); this.bar = null; this.w.hideGhost(); if (M?.uid) { this.w.dragCable(M.uid, null); const m = this.w.items.get(M.uid); if (m) m.root.visible = true; } for (const k of [...this.marks.keys()]) if (k[0] === 's' && !k.startsWith('say')) this.unmark(k); this.h.querySelector('.dock').style.display = ''; }
  async talk(done) { const big = this.sim.s.brain > 6, [q, ...a] = pick(big ? TALKS_BIG : TALKS), d = full(`<h1 class="d" style="max-width:440px">"${q}"</h1><div class="pick">${a.map(x => `<button class="paper" data-v="${x[1]}"><h3>${x[0]}</h3></button>`).join('')}</div>`); this.game.pause++; const v = await tap(d, 'button'); d.remove(); this.game.pause--; const ok = +v; this.w.crumb.face.set(ok ? 'happy' : 'bad', 4); ok ? this.crumb('calm') : this.say(big ? 'I see. I\'ll be over here, being right.' : 'oh. ok. i\'ll just be over here then'); if (!ok) { this.sim.s.hype = Math.max(0, this.sim.s.hype - 6); } else { this.sim.s.xp = Math.min(this.sim.xpNeed, this.sim.s.xp + this.sim.xpNeed * .05); if (Math.random() < .25) this.sim.learn('people', 1); } }
  call() { this.ring?.remove(); const b = this.ring = $('button', 'call paper'); b.innerHTML = `${icon('phone')} The shark is calling`; this.h.append(b); snd.play('phone_ring'); snd.duck(2); const iv = setInterval(() => snd.play('phone_ring'), 4000); const off = () => { clearInterval(iv); b.remove(); this.ring = null; }; b.onclick = () => { off(); this.close(); this.endMode(); this.game.pitch(); }; setTimeout(() => { if (this.ring === b) { off(); this.game.missed(); } }, 40000); }
  settings() {
    this.game.pause++; snd.play('ui_open'); const q = this.w.q, d = full(`<div class="paper taped"><h1>Settings</h1><p>Music</p><input type="range" class="m" min="0" max="100" value="${snd.vol.music * 100}" aria-label="Music"><p>Sounds</p><input type="range" class="s" min="0" max="100" value="${snd.vol.sfx * 100}" aria-label="Sounds"><p>Prettiness</p><div class="tabs">${['Fast', 'Nice', 'Fancy'].map((n, i) => `<button data-q="${i}" class="${i === q ? 'on' : ''}">${n}</button>`).join('')}</div><p style="font-size:12.500px;color:var(--soft)">Drag to look around, pinch to zoom, two fingers (or right mouse, or Q and E) to turn. Space changes the speed. Saves by itself.</p>${canInstall() ? '<button class="btn l inst" style="margin-bottom:10px">Put it on my phone</button>' : ''}<div style="display:flex;gap:8px;justify-content:center"><button class="btn r">Start over</button><button class="btn ok">Back to it</button></div></div>`);
    d.querySelector('.inst')?.addEventListener('click', install); d.querySelector('.m').oninput = e => { snd.vol.music = e.target.value / 100; snd.levels(); }; d.querySelector('.s').oninput = e => { snd.vol.sfx = e.target.value / 100; snd.levels(); }; d.querySelectorAll('[data-q]').forEach(b => b.onclick = () => { this.w.setQuality(+b.dataset.q); d.querySelectorAll('[data-q]').forEach(x => x.classList.toggle('on', x === b)); }); const r = d.querySelector('.r'); r.onclick = () => { if (r.dataset.sure) this.game.wipe(); else { r.dataset.sure = 1; r.textContent = 'Really? All of it?'; } }; d.querySelector('.ok').onclick = () => { d.remove(); this.game.pause--; this.game.save(); };
  }
}
Object.assign(UI.prototype, Sheets);

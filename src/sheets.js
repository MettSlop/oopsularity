// The menus that slide up: shop, gigs, apps, Crumb, team, the Chart, the fridge and "how is it going".
import { icon } from './icons.js';
import { ITEMS, KINDS, STAGES, STAFF, staffUp, TRAITS, PLACES, SKILLS, SKILL_MAX, CHART, BRAINS } from './data.js';
import { APP_KINDS, CROWDS, TRENDS } from './apps.js';
import { RIVALS } from './rivals.js';
import { ENDINGS, END_HINTS } from './lines.js';
import { MAGNETS, HATS, box, keep, hats } from './fridge.js';
import { short, pic, face } from './moments.js';
import { msg } from './people.js';
import * as snd from './audio.js';

const el = id => document.getElementById(id), clock = n => { n = Math.ceil(n); return n < 60 ? n + 's' : `${n / 60 | 0}m ${n % 60}s`; };
export const stars = n => `<span class="stars" aria-label="${n} stars">${[1, 2, 3, 4, 5].map(i => `<i class="${n >= i ? 'y' : n >= i - .5 ? 'h' : ''}">${icon('star')}</i>`).join('')}</span>`;
export const tile = (kind, crowd, c = '') => `<span class="tile ${c}" style="--h:${Object.keys(CROWDS).indexOf(crowd) * 36 + 12}">${icon(SKILLS[APP_KINDS[kind].skill].icon)}</span>`;
// how sure Crumb is
export const vibe = o => o > .8 ? ['Easy', 'good'] : o > .55 ? ['Should be fine', 'fine'] : o > .25 ? ['Risky', 'risky'] : ['No idea', 'bad'];
const skill = (k, n) => `<span class="sk">${icon(SKILLS[k].icon)} ${SKILLS[k].name}${n == null ? '' : ' ' + n}</span>`;

const HELP = {
  build: 'Machines make <b>thinks</b>, and thinks make everything else. Each one needs a plug and gets warm, so mix in power and something cold. The floor turns red where it\'s hot.',
  gigs: 'Every gig needs one of Crumb\'s <b>skills</b>. If Crumb is good enough you get the full pay. If it gets it wrong, you get a third and a complaint.',
  apps: 'An app is <b>something Crumb does</b> for <b>a certain crowd</b>. Some pairs are great and some are a terrible idea. Apps earn money by themselves until people get bored, so update them.',
  crumb: '<b>Study</b> fills the bar for the next training run. <b>Work</b> pays the bills. Each training run makes every machine think <b>2 to 10 times as much</b>, and Crumb learns to do something by itself.',
  team: 'Everybody has one job and does it without being asked. Snacks make them faster.',
  chart: 'All the AIs, best one on top. Your points come from Crumb\'s <b>brain</b>, its <b>skills</b> and how many <b>people use your apps</b>.',
  fridge: 'You get a magnet for doing something special. Some come with a hat. The fridge stays, even when you start over.',
  info: '',
};

export const Sheets = {
  close() { if (this.sheet) snd.play('ui_close'); this.sheet = null; this.live = null; el('sheet').innerHTML = ''; },
  open(n) { this.endMode(); this.pop(); this.sheet = n; this.live = null; snd.play('ui_open'); const s = document.createElement('div'); s.className = 'sh paper sh-' + n; el('sheet').innerHTML = ''; el('sheet').append(s); this.body = s; this.help = HELP[n] && !this.sim.s.seen['h_' + n]; this.sim.s.seen['h_' + n] = 1; this['s_' + n](s); },
  head(t) { const h = HELP[this.sheet]; return `<header><h2>${t}</h2>${h ? `<button class="x q" aria-label="What is this?">${icon('help')}</button>` : ''}<button class="x c" aria-label="Close">${icon('no')}</button></header>${h ? `<p class="help" ${this.help ? '' : 'hidden'}>${h}</p>` : ''}`; },
  wire() { const b = this.body; b.querySelector('.c').onclick = () => this.close(); const q = b.querySelector('.q'); if (q) q.onclick = () => { const h = b.querySelector('.help'); this.help = h.hidden; h.hidden = !h.hidden; snd.play('page'); }; },

  // ---- shop ----
  s_build(s) {
    const sim = this.sim, np = sim.nextPlace, tab = this.tab, tabs = Object.entries(KINDS).filter(([k]) => Object.values(ITEMS).some(I => I.k === k && sim.s.stage + 1 >= I.at)), ids = Object.keys(ITEMS).filter(i => ITEMS[i].k === tab).sort((a, b) => ITEMS[a].at - ITEMS[b].at), open = ids.filter(i => sim.unlocked(i)).reverse(), next = ids.find(i => !sim.unlocked(i));
    const fx = I => (I.k === 'mega' ? [`<b>${I.does}</b>`] : []).concat([I.t && `${icon('think')}${short(I.t * (sim.boost || 1))}/s`, I.gen && `${icon('zap')}+${short(I.gen)} W`, I.sockets && `${icon('plug')}${I.sockets}`, I.cool && `${icon('cold')}-${I.cool}°`, I.watts && `${icon('zap')}${short(I.watts)} W`, I.heat && `${icon('fire')}${I.heat}`].filter(Boolean)).map(x => `<span>${x}</span>`).join('');
    s.innerHTML = this.head('Get stuff') + (np ? `<div class="row next"><div><h3>${PLACES[np].name}</h3><p>${PLACES[np].blurb} You sell your machines when you move. Crumb and the staff come with you.</p></div><button class="btn m mv">Move<small>$${short(PLACES[np].cost)}</small></button></div>` : '')
      + `<div class="tabs">${tabs.map(([k, n]) => `<button data-k="${k}" class="${k === tab ? 'on' : ''}">${n}</button>`).join('')}</div><div class="scroll"><div class="shop">${open.map(i => { const I = ITEMS[i]; return `<button class="it" data-i="${i}"><img src="${pic(i)}" alt="" loading="lazy"><h3>${I.name}</h3><p>${I.desc}</p><div class="sp">${fx(I)}</div><span class="pr"></span></button>`; }).join('')}${next ? `<div class="it lock"><h3>${icon('lock')}</h3><p style="flex:none">Unlocks at "${STAGES[ITEMS[next].at - 1].title}"</p></div>` : ''}</div></div>`;
    this.wire(); s.querySelectorAll('.tabs button').forEach(b => b.onclick = () => { this.tab = b.dataset.k; snd.play('ui_tap'); this.s_build(s); });
    s.querySelectorAll('.it[data-i]').forEach(b => b.onclick = () => { const i = b.dataset.i; if (ITEMS[i].k === 'mega' && sim.owns(i)) { this.close(); return this.tapItem(sim.s.items.find(x => x.id === i).uid); } if (sim.s.cash < sim.price(i)) { snd.play('ui_no'); return; } snd.play('ui_tap'); this.place(i); });
    const mv = s.querySelector('.mv'); if (mv) mv.onclick = () => { this.close(); this.game.move(); };
    this.live = () => { s.querySelectorAll('.it[data-i]').forEach(b => { const p = sim.price(b.dataset.i), own = ITEMS[b.dataset.i].k === 'mega' && sim.owns(b.dataset.i); b.classList.toggle('poor', sim.s.cash < p); const e = b.querySelector('.pr'), t = own ? 'yours' : p ? '$' + short(p) : 'in a crate'; if (e.textContent !== t) e.textContent = t; }); if (mv) mv.disabled = sim.s.cash < PLACES[np].cost; }; this.live();
  },

  // ---- gigs ----
  s_gigs(s) {
    const sim = this.sim;
    const bars = () => {
      const S = sim.s, U = sim.use, speed = U ? (sim.tps * (sim.sulk ? .5 : 1) * (U.gigs + U.slop)) / (S.gigs.length || 1) : 0;
      for (const g of S.gigs) {
        const b = s.querySelector(`[data-on="${g.id}"]`); if (!b) continue; const p = 100 - g.left / g.work * 100, need = g.left / speed, left = Math.max(0, g.end - S.t), late = need > left, eta = b.querySelector('.eta');
        b.querySelector('.meter i').style.width = p + '%'; b.querySelector('.meter span').textContent = (p | 0) + '%'; eta.classList.toggle('late', late);
        eta.textContent = !sim.tps ? 'Nothing is running. Plug something in.' : speed <= 0 ? 'Crumb is only studying. Give it some work time.' : late ? `Too slow! They leave in ${clock(left)}` : `Done in about ${clock(need)}`;
      }
    };
    const draw = () => {
      const S = sim.s, key = S.offers.map(o => o.id) + '/' + S.gigs.map(o => o.id) + JSON.stringify(S.skills); if (key === this.gk && s.childNodes.length) return bars(); this.gk = key; const free = sim.slots - S.gigs.length, top = s.querySelector('.scroll')?.scrollTop || 0;
      const chip = o => { const have = S.skills[o.skill] || 0; if (!o.need) return `<p class="need">${skill(o.skill)}, but <b class="good">anyone could do it</b></p>`; return `<p class="need">${skill(o.skill)} needs <b class="${have >= o.need ? 'good' : 'bad'}">${o.need}</b>, Crumb has <b>${have}</b></p>`; };
      s.innerHTML = this.head('Gigs') + `<div class="scroll">${S.gigs.length ? `<h4>Working on</h4>${S.gigs.map(g => `<div class="job on" data-on="${g.id}">${msg(g)}<div class="ft"><div><div class="meter"><i></i><span></span></div><p class="eta"></p></div><b class="pay">$${short(g.pay * sim.payMult)}</b></div></div>`).join('')}` : ''}<h4>${free > 0 ? `Waiting for a yes <em>room for ${free} more</em>` : 'Waiting <em>Crumb has its hands full</em>'}</h4>`
        + (S.offers.map(o => { const [t, c] = vibe(sim.odds4(o.skill, o.need)); return `<div class="job">${msg(o)}<div class="ft"><div>${chip(o)}</div><button class="btn v-${c}" data-g="${o.id}" ${free > 0 ? '' : 'disabled'}>$${short(o.pay * sim.payMult)}<small>${t}</small></button></div></div>`; }).join('') || '<div class="row"><div><h3>Nobody right now</h3><p>Give it a minute. It\'s usually Dave.</p></div></div>') + '</div>';
      this.wire(); bars(); s.querySelector('.scroll').scrollTop = top; s.querySelectorAll('[data-g]').forEach(b => b.onclick = () => { if (sim.accept(+b.dataset.g)) { draw(); s.querySelector('.scroll').scrollTop = 0; } });
    };
    this.gk = null; draw(); this.live = draw;
  },

  // ---- apps ----
  s_apps(s) {
    const sim = this.sim, S = sim.s;
    const bars = () => {
      for (const a of S.apps) {
        const b = s.querySelector(`[data-a="${a.id}"]`); if (!b) continue; const m = b.querySelector('.meter i'), t = b.querySelector('.eta');
        if (a.left > 0) { const p = 100 - a.left / a.work * 100; m.style.width = p + '%'; t.textContent = `Making version ${a.v + 1}... ${p | 0}%`; } else { m.style.width = a.nov * 100 + '%'; t.innerHTML = `<b>${short(a.users)}</b> users · <b>$${short(a.pay || 0)}/s</b>${sim.crowded ? ' · <b class="bad">too slow, more thinks!</b>' : a.nov < .5 ? ' · people are bored' : ''}`; }
      }
    };
    const list = () => {
      const key = S.apps.map(a => [a.id, a.v, a.left > 0, a.nov < .75 || S.brain > a.brain]).join() + sim.appSlots + S.trend?.crowd; if (key === this.ak && s.childNodes.length) return bars(); this.ak = key;
      const busy = S.apps.some(a => a.left > 0), free = sim.appSlots - S.apps.length;
      s.innerHTML = this.head('Apps') + (S.trend ? `<p class="trend">${icon('hype')} <span>${TRENDS[S.trend.crowd]} <b>${CROWDS[S.trend.crowd].name}</b> apps do better right now.</span></p>` : '') + `<div class="scroll">${S.apps.map(a => `<div class="row app" data-a="${a.id}">${tile(a.kind, a.crowd)}<div><h3>${a.name}${a.v > 1 ? ` <small>${a.v}.0</small>` : ''}</h3><p>${APP_KINDS[a.kind].name}, for ${CROWDS[a.crowd].name.toLowerCase()}</p>${a.v ? stars(a.stars) : ''}<div class="meter thin"><i></i></div><p class="eta"></p></div>${a.left > 0 ? '' : `<div class="btns"><button class="btn ${a.nov < .75 || S.brain > a.brain ? 'm' : 'l'}" data-u="${a.id}" ${busy ? 'disabled' : ''}>Update</button><button class="btn l" data-x="${a.id}" aria-label="Shut it down">${icon('bin')}</button></div>`}</div>`).join('')}`
        + (free > 0 ? `<button class="btn m big" data-new ${busy ? 'disabled' : ''}>${busy ? 'One at a time' : S.apps.length ? 'Make another app' : 'Make your first app'}</button>` : `<p class="hint">${sim.appSlots < 4 ? 'You\'ll be able to run more apps later.' : 'Four apps is plenty.'} Shut one down to try something new.</p>`) + '</div>';
      this.wire(); bars();
      const n = s.querySelector('[data-new]'); if (n) n.onclick = () => { snd.play('page'); this.newApp(s, list); };
      s.querySelectorAll('[data-u]').forEach(b => b.onclick = () => { snd.play('ui_tap'); sim.updateApp(+b.dataset.u); list(); });
      s.querySelectorAll('[data-x]').forEach(b => b.onclick = () => { if (!b.dataset.sure) { b.dataset.sure = 1; b.textContent = 'Sure?'; return; } snd.play('sell'); sim.killApp(+b.dataset.x); list(); });
    };
    this.ak = null; list(); this.live = list;
  },
  newApp(s, back) {
    const sim = this.sim, S = sim.s, P = this.pickApp ||= {}; this.live = null; const kinds = sim.appKinds(), crowds = sim.crowds(); if (!kinds.includes(P.kind)) P.kind = kinds[0]; if (!crowds.includes(P.crowd)) P.crowd = null;
    const draw = () => {
      const top = s.querySelector('.scroll')?.scrollTop || 0, key = P.kind + '+' + P.crowd, had = S.book[key], dup = S.apps.some(a => a.kind === P.kind && a.crowd === P.crowd), sk = APP_KINDS[P.kind].skill;
      s.innerHTML = this.head('New app') + `<div class="scroll"><h4>What does it do?</h4><div class="opts">${kinds.map(k => `<button data-k="${k}" class="${k === P.kind ? 'on' : ''}">${icon(SKILLS[APP_KINDS[k].skill].icon)}<b>${APP_KINDS[k].name}</b><small>${SKILLS[APP_KINDS[k].skill].name} ${S.skills[APP_KINDS[k].skill]}</small></button>`).join('')}</div><h4>Who is it for?</h4><div class="opts who">${crowds.map(c => { const b = S.book[P.kind + '+' + c]; return `<button data-c="${c}" class="${c === P.crowd ? 'on' : ''}">${S.trend?.crowd === c ? `<u>${icon('hype')}</u>` : ''}<b>${CROWDS[c].name}</b>${b ? stars(b) : '<small>never tried</small>'}</button>`; }).join('')}</div></div><div class="foot"><p>${P.crowd ? dup ? 'You\'ve got that one already.' : had ? `Last time that got ${had} stars.` : `Nobody has tried that. ${S.skills[sk] >= sim.usual ? `Crumb is good at ${SKILLS[sk].name.toLowerCase()}, that helps.` : `Crumb isn't great at ${SKILLS[sk].name.toLowerCase()} yet.`}` : 'Pick one of each.'}</p><button class="btn l" data-b>Back</button><button class="btn m" data-go ${P.crowd && !dup ? '' : 'disabled'}>Make it</button></div>`;
      this.wire(); s.querySelector('.scroll').scrollTop = top;
      s.querySelectorAll('[data-k]').forEach(b => b.onclick = () => { P.kind = b.dataset.k; snd.play('ui_tap'); draw(); }); s.querySelectorAll('[data-c]').forEach(b => b.onclick = () => { P.crowd = b.dataset.c; snd.play('ui_tap'); draw(); });
      const out = () => { this.ak = null; back(); this.live = back; }; s.querySelector('[data-b]').onclick = () => { snd.play('page'); out(); }; s.querySelector('[data-go]').onclick = () => { if (sim.makeApp(P.kind, P.crowd)) { snd.play('buy'); P.crowd = null; out(); } };
    }; draw();
  },

  // ---- Crumb ----
  s_crumb(s) {
    const sim = this.sim, S = sim.s, last = S.brain >= 12, F = this.w.crumb.face;
    s.innerHTML = this.head('Crumb') + `<div class="scroll"><div class="row who"><canvas width="${F.c.width}" height="${F.c.height}"></canvas><div><h3>Brain ${S.brain} <small class="iqs">IQ ${BRAINS[S.brain].iq}</small></h3><p>${BRAINS[S.brain].than}. ${BRAINS[S.brain].say}</p><div class="meter" style="margin-top:7px"><i></i><span></span></div></div></div>`
      + `<button class="btn m big go">Start training run</button><div class="row" style="display:block"><div class="split"><b>${icon('coin')} Work</b><span class="pc"></span><b>Study ${icon('learn')}</b></div><input type="range" min="0" max="100" value="${S.split * 100 | 0}" aria-label="Work or study"><div class="use"></div></div>`
      + `<h4>Skills</h4><div class="skills">${Object.entries(SKILLS).map(([k, K]) => `<div>${icon(K.icon)}<b>${K.name}</b><span class="pips">${Array.from({ length: SKILL_MAX }, (_, i) => `<i class="${i < S.skills[k] ? 'y' : ''}"></i>`).join('')}</span><em>${S.skills[k]}</em></div>`).join('')}</div>`
      + `<h4>By itself</h4><div class="cando">${BRAINS.slice(2, 12).map((B, i) => S.brain >= i + 2 ? `<p class="y">${icon('star')}<b>${B.new[0]}</b></p>` : S.brain === i + 1 ? `<p>${icon('lock')}<span><b>${B.new[0]}</b> with the next brain</span></p>` : '').join('') || ''}${S.brain < 10 ? `<p>${icon('lock')}and ${10 - S.brain} more</p>` : ''}</div>${sim.can('build') ? `<button class="btn l big" data-auto>${S.auto === false ? 'It isn\'t allowed to buy machines' : 'It\'s allowed to buy machines'}<small>tap to change</small></button>` : ''}`
      + (S.traits.length ? `<h4>Habits it picked up</h4><div class="tr">${S.traits.map(t => `<span>${icon(TRAITS[t].icon)} ${TRAITS[t].name}: <b>${TRAITS[t].fx}</b></span>`).join('')}</div>` : '') + `<button class="btn l big" data-f>${icon('fridge')} The fridge<small>magnets and hats</small></button></div>`;
    this.wire(); const q = x => s.querySelector(x), m = q('.meter i'), mt = q('.meter span'), go = q('.go'), r = q('input'), pc = q('.pc'), g = q('canvas').getContext('2d'); r.oninput = () => { S.split = r.value / 100; this.live(); }; go.onclick = () => { this.close(); this.game.train(); }; q('[data-f]').onclick = () => this.open('fridge'); const au = q('[data-auto]'); if (au) au.onclick = () => { S.auto = S.auto === false; snd.play('ui_tap'); au.firstChild.textContent = S.auto ? 'It\'s allowed to buy machines' : 'It isn\'t allowed to buy machines'; };
    this.live = () => {
      const lock = sim.finalLocked, need = sim.xpNeed * (lock ? .25 : 1), p = last ? 1 : Math.min(1, S.xp / need), eta = (need - S.xp) / (sim.tps * (sim.sulk ? .5 : 1) * S.split); m.style.width = p * 100 + '%'; mt.textContent = last ? 'everything' : p >= 1 ? lock ? 'ready to read' : 'ready to train' : `${p * 100 | 0}%${isFinite(eta) ? ` · ${eta < 90 ? Math.ceil(eta) + ' s' : Math.ceil(eta / 60) + ' min'}` : ''}`;
      go.disabled = !sim.ready && !sim.canRead; go.textContent = last ? 'Nothing left to learn' : sim.ready ? 'Start training run' : lock ? sim.canRead ? 'Read one more book' : 'It wants another book' : 'Needs more study'; pc.textContent = `${100 - S.split * 100 | 0} / ${S.split * 100 | 0}`; q('.use').innerHTML = this.useBar(); g.drawImage(F.c, 0, 0);
    }; this.live();
  },
  useBar() { const u = this.sim.use; if (!u || !this.sim.tps) return '<p>Crumb isn\'t thinking about anything. It needs machines.</p>'; const N = [['study', 'Study'], ['apps', 'Apps'], ['gigs', 'Gigs'], ['slop', 'Junk articles']].filter(([k]) => u[k] > .005); return `<div class="stack">${N.map(([k]) => `<i class="u-${k}" style="flex:${u[k]}"></i>`).join('')}</div><p class="key">${N.map(([k, n]) => `<span><i class="u-${k}"></i>${n} ${Math.round(u[k] * 100)}%</span>`).join('')}</p>`; },

  // ---- team ----
  s_team(s) {
    const sim = this.sim, S = sim.s, draw = () => {
      s.innerHTML = this.head('Team') + `<div class="scroll">${Object.entries(STAFF).map(([id, A]) => { const l = S.staff[id] || 0, ok = S.stage + 1 >= A.at, p = staffUp(id, l); return ok ? `<div class="row"><img src="${pic(id)}" alt=""><div><h3>${A.name} <small>${A.role}</small></h3><p>${A.does}</p>${l ? `<span class="pips">${[1, 2, 3, 4, 5].map(i => `<i class="${i <= l ? 'y' : ''}"></i>`).join('')}</span>` : ''}</div>${l >= 5 ? '<p>Full</p>' : `<button class="btn ${l ? 'm' : ''}" data-h="${id}" data-p="${p}">${l ? 'Snacks' : 'Hire'}<small>$${short(p)}</small></button>`}</div>` : `<div class="row" style="opacity:.55"><div><h3>${icon('lock')} Something rustled</h3><p>It might apply for a job at "${STAGES[A.at - 1].title}".</p></div></div>`; }).join('')}</div>`;
      this.wire(); s.querySelectorAll('[data-h]').forEach(b => b.onclick = () => { if (sim.hire(b.dataset.h)) { draw(); this.live(); } else snd.play('ui_no'); });
    }; draw(); this.live = () => s.querySelectorAll('[data-h]').forEach(b => b.disabled = S.cash < +b.dataset.p); this.live();
  },

  // ---- the Chart ----
  s_chart(s) {
    const sim = this.sim, S = sim.s, draw = () => {
      const me = Math.max(S.chart, sim.points), next = sim.nextRival, top = CHART.halcyon * 1.12, sk = Object.values(S.skills).reduce((a, b) => a + b, 0) * 12, us = Math.round(17 * Math.log10(1 + sim.users)), all = RIVALS.map(R => ({ ...R, n: sim.rival(R.id), beat: S.passed.includes(R.id) })).filter(R => !R.beat).sort((a, b) => b.n - a.n), down = S.passed.map(i => RIVALS.find(R => R.id === i)).reverse();
      const row = (R, i, n, c = '') => `<div class="rank ${c}"><em>${i}</em><img src="${R.pic || face(R.id)}" alt="" loading="lazy"><div><h3>${R.name}</h3><p>${c === 'me' ? 'That\'s us!' : R.line}</p><div class="meter thin"><i style="width:${Math.min(100, n / top * 100)}%"></i></div></div><b>${n}</b></div>`;
      s.innerHTML = this.head('The Chart') + `<div class="scroll">${all.map((R, i) => row(R, i + 1, R.n, R.id === next ? 'next' : '')).join('')}${row({ name: 'Crumb', pic: this.w.crumb.face.c.toDataURL() }, sim.rank, me, 'me')}${down.map((R, i) => row(R, sim.rank + i + 1, Math.min(me - 3 - i * 4, sim.rival(R.id)), 'down')).join('')}</div><div class="foot"><p>Our points: brain <b>${S.brain * 40}</b>, skills <b>${sk}</b>, users <b>${us}</b>${next ? `. <b>${Math.max(1, sim.rival(next) - me + 1)}</b> more to pass ${RIVALS.find(R => R.id === next).name}.` : '.'}</p></div>`;
      this.wire(); const m = s.querySelector('.me'); if (m) s.querySelector('.scroll').scrollTop = Math.max(0, m.offsetTop - 220);
    }; let k = ''; this.live = () => { const n = sim.rank + '/' + Math.max(S.chart, sim.points); if (n !== k) { k = n; const y = s.querySelector('.scroll')?.scrollTop; draw(); if (y != null) s.querySelector('.scroll').scrollTop = y; } }; this.live();
  },

  // ---- the fridge ----
  s_fridge(s) {
    const own = hats(), draw = () => {
      s.innerHTML = this.head('The fridge') + `<div class="scroll"><h4>Hats <em>${own.length} of ${Object.keys(HATS).length}</em></h4><div class="hats"><button data-w="" class="${box.hat ? '' : 'on'}"><span class="i">${icon('no')}</span>No hat</button>${own.map(h => `<button data-w="${h}" class="${box.hat === h ? 'on' : ''}"><img src="${pic('hat_' + h)}" alt="">${HATS[h]}</button>`).join('')}</div><h4>Magnets <em>${Object.keys(box.got).length} of ${MAGNETS.length}</em></h4><div class="mags">${MAGNETS.map(([id, n, how, , hat], i) => `<div class="${box.got[id] ? 'y' : ''}" style="--r:${(i * 47 % 9) - 4}deg;--h:${i * 53 % 360}"><b>${box.got[id] ? n : '?'}</b><p>${how}</p>${hat ? icon('hat') : ''}</div>`).join('')}</div><h4>Endings <em>${Object.keys(box.ends).length} of ${Object.keys(ENDINGS).length}</em></h4><div class="ends">${Object.entries(ENDINGS).map(([k, E]) => `<div class="${box.ends[k] ? 'y' : ''}"><b>${box.ends[k] ? E.title : '???'}</b><p>${END_HINTS[k]}</p></div>`).join('')}</div></div>`;
      this.wire(); s.querySelectorAll('[data-w]').forEach(b => b.onclick = () => { box.hat = b.dataset.w; keep(); this.w.setHat(box.hat); snd.play(box.hat ? 'hat' : 'ui_tap'); const y = s.querySelector('.scroll').scrollTop; draw(); s.querySelector('.scroll').scrollTop = y; if (box.hat) this.game.hatSay(); });
    }; draw();
  },

  // ---- how is it going: what the three bars mean, and where the money comes from ----
  s_info(s) {
    const sim = this.sim, S = sim.s; this.live = () => {
      const f = sim.net, load = Object.values(f).reduce((a, n) => a + n.load, 0), cap = Object.values(f).reduce((a, n) => a + n.cap, 0), hot = S.items.filter(i => i.temp > 68).length, off = S.items.filter(i => sim.needsFeed(i) && !i.live && i.state === 'ok').length;
      const h = `<div class="scroll"><div class="row fact">${icon('think')}<div><h3>${short(sim.tps)} thinks a second</h3>${this.useBar()}</div></div><div class="row fact">${icon('coin')}<div><h3>About $${short(S.flow * 60)} a minute</h3><p>Apps $${short(sim.appPay || 0)}/s, junk articles $${short(sim.slop || 0)}/s, and the gigs on top.</p></div></div><div class="row fact">${icon('hype')}<div><h3>Hype ${S.hype | 0}</h3><p>Everything pays <b>×${sim.payMult.toFixed(2)}</b> right now. Good gigs, good apps and training raise it. It fades by itself.</p></div></div><div class="row fact">${icon('tape')}<div><h3>Tape ${sim.jank | 0}</h3><p>${sim.jank < 5 ? 'Lovely and tidy. Every quick tape repair pushes this up.' : 'Taped machines break more often and training flops more. Tap a taped machine to do it properly.'}</p></div></div><div class="row fact">${icon('zap')}<div><h3>${short(load)} of ${short(cap)} W used</h3><p>${off ? `<b class="bad">${off} machine${off > 1 ? 's have' : ' has'} no power.</b>` : 'Everything has power.'} ${hot ? `<b class="bad">${hot} ${hot > 1 ? 'are' : 'is'} too hot</b> and running slowly.` : 'Nothing is too hot.'}</p></div></div></div>`;
      if (h !== this.ik) { this.ik = h; const y = s.querySelector('.scroll')?.scrollTop || 0; s.innerHTML = this.head('How it\'s going') + h; this.wire(); s.querySelector('.scroll').scrollTop = y; }
    }; this.ik = null; this.live();
  },
};

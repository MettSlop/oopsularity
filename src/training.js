// Training: pick how brave you are, look at the odds, then watch the graphs and hope.
import { icon } from './icons.js';
import { TRAITS, SKILLS, SKILL_MAX, BRAINS } from './data.js';
import { TRAIN } from './lines.js';
import { full, tap, card, pic, face as portrait } from './moments.js';
import * as snd from './audio.js';
const pick = a => a[Math.random() * a.length | 0], clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k, ease = k => 1 - (1 - k) ** 3, step = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const C = { bg: '#0c2226', grid: '#17393e', mint: '#9fe0c4', must: '#f0b13c', tom: '#ff7a52', cream: '#f6e7c8', dim: '#5f9a94' }, ZONE = ['#e4572e', '#3f9f97', '#f0b13c', '#d9f7ea'];
const oddsBar = o => `<div class="odds">${o.map((v, i) => v < .5 ? '' : `<i style="flex:${v};background:${ZONE[i]}">${v >= 9 ? Math.round(v) + '%' : ''}</i>`).join('')}</div>`;

export async function pickBook(sim, text) {
  const s = sim.s, b = full(`<h1 class="d">What should it read?</h1><p style="max-width:360px">${text}</p><div class="pick books">${Object.entries(SKILLS).map(([k, K]) => `<button class="paper" data-v="${k}" ${s.skills[k] >= SKILL_MAX ? 'disabled' : ''}>${icon(K.icon)}<div><h3>${K.name} <em>${s.skills[k]}</em></h3><p>${K.book}. ${K.does}.</p></div></button>`).join('')}</div><button class="btn l" data-v="no">Not yet</button>`);
  const v = await tap(b, 'button'); b.remove(); return v === 'no' ? null : v;
}
export async function training(sim, face) {
  const s = sim.s, last = s.brain === 11, runs = s.runs || []; let skill = null;
  if (!last) { // first a subject, then how brave
    skill = await pickBook(sim, TRAIN.read); if (!skill) return null;
  }
  const d = full(`<h1 class="d">${last ? 'The last training run' : 'Training run ' + (runs.length + 1)}</h1><p style="max-width:360px">${last ? TRAIN.last : s.brain === 1 ? TRAIN.first : pick(TRAIN.intro)}</p><div class="pick plans">${['safe', 'usual', 'send'].map(p => { const o = sim.odds(p), T = TRAIN.plans[p]; return `<button class="paper" data-v="${p}"><h3>${T[0]}</h3><p>${T[1]}</p>${oddsBar(o)}<small>If it flops you keep ${Math.round(sim.keeps(p) * 100)}% of the study</small></button>`; }).join('')}</div><div class="key">${TRAIN.out.map((n, i) => `<span><i style="background:${ZONE[i]}"></i>${n}</span>`).join('')}</div>${sim.jank > 25 ? `<p style="font-size:13px;color:#ffb59c">All that tape is making it worse.</p>` : ''}<button class="btn l" data-v="no">Not yet</button>`);
  const plan = await tap(d, 'button'); d.remove(); if (plan === 'no') return null;
  const out = sim.roll(plan), test = pick(TRAIN.tests); await show(sim, face, out, sim.odds(plan), last, skill, test); return { out, plan, skill, test };
}

// what the wrongness does on its way: every run wobbles in the middle, the end depends on the dice
function curve(out, seed) {
  const n = (x, f) => Math.sin(x * f + seed) * .5 + Math.sin(x * f * 2.3 + seed * 3) * .3 + Math.sin(x * f * 5.1 + seed * 7) * .2, bump = .3 + (seed % 1) * .1;
  return u => {
    let v = .2 + .74 * Math.exp(-u * 5) + .05 * (1 - u) + n(u, 40) * .028 * (1.3 - u) + (u > bump ? .34 * Math.exp(-(u - bump) * 22) * Math.min(1, (u - bump) * 90) : 0); const k = u - .8; if (k < 0) return v;
    if (out === 0) return v + k * k * 9 + Math.abs(n(u, 160)) * k * 2.6; if (out === 1) return mix(v, .13, step(0, .12, k)); if (out === 2) return mix(v, .06, step(.02, .07, k)); return mix(v, -.3, step(.03, .15, k));
  };
}
// words that are still coming out of the noise: n is how much of it is wrong
const MESS = 'aeiouxzkw?#%*7~';
const mess = (s, n, tick) => n <= 0 ? s : [...s].map((c, i) => c === ' ' || (Math.sin(i * 91.7 + 3) * 999 % 1 + 1) % 1 > n ? c : MESS[Math.abs(Math.sin(i * 12.9 + tick * 7.3) * 1e4 | 0) % MESS.length]).join('');
function show(sim, face, out, odds, last, skill, S) {
  const LEN = window.TRAIN_LEN || (last ? 17 : 12.5), seed = Math.random() * 50 + 1, L = curve(out, seed), brain = sim.s.brain, skills = Object.entries(SKILLS).map(([k, K]) => { const a = sim.s.skills[k] / SKILL_MAX, up = k === skill ? out : last ? 10 : 0; return { n: K.name, a, to: Math.min(1, a + up / SKILL_MAX), hot: k === skill || last }; });
  const d = full(`<div class="run"><canvas></canvas><div class="wheel">${oddsBar(odds)}<b></b></div><p>${TRAIN.hurry}</p></div>`), box = (d.style.background = '#0f1b21f5', d.firstChild), cv = box.querySelector('canvas'), g = cv.getContext('2d'), mark = box.querySelector('.wheel b');
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, W = cv.clientWidth, H = cv.clientHeight, q = Math.min(2, devicePixelRatio || 1); cv.width = W * q; cv.height = H * q; g.scale(q, q);
  // the marker drifts over the odds and comes to rest where the dice already fell
  const sum = odds.reduce((a, b) => a + b, 0), from = odds.slice(0, out).reduce((a, b) => a + b, 0) / sum, end = from + odds[out] / sum * (.25 + Math.random() * .5), marker = u => { const k = step(.5, .97, u), w = .5 + .46 * Math.sin(u * 23 + seed); return mix(w, end + Math.sin(u * 60) * .05 * (1 - k), k); };
  const layers = clamp(3 + (brain / 3 | 0), 3, 6), rows = clamp(3 + (brain / 2 | 0), 3, 8), net = []; for (let i = 0; i < layers; i++) { const m = i === 0 || i === layers - 1 ? Math.max(2, rows - 2) : rows; net.push(Array.from({ length: m }, (_, j) => ({ y: (j + .5) / m, h: 0, w: Math.random() }))); }
  const pulses = [], bits = [], low = H < 330, GW = low ? W * .48 : W, O = low ? GW : 0, PW = W - O, GH = low ? H : H * .46, NY = low ? 14 : GH + 16, NH = H * (low ? .5 : .29), TY = NY + NH + 12; let t = 0, prev = performance.now(), fast = 1, stage = -1, typed = 0, text = '', done = 0, shake = 0, beat = 0;
  d.onpointerdown = () => { fast = 3.2; }; snd.music('m_training');
  const say = i => { stage = i; text = i === 0 ? S[1][brain - 1] : i === 1 ? S[1][brain] : S[2]; typed = i === 1 ? 99 : 0; snd.any('crumb_blip', 5, { rate: .7 + i * .15 }); };
  return new Promise(end_ => {
    const tick = now => {
      const dt = Math.min(.1, (now - prev) / 1000); prev = now; t += dt * fast; const u = Math.min(1, t / LEN), v = L(u), late = u > .8, heat = clamp(1 - v, 0, 1);
      const want = u < .24 ? 0 : out === 0 && u > .9 ? 2 : 1; if (want !== stage) say(want); const fog = stage !== 1 ? 0 : out ? mix(1, 0, step(.24, .93, u) ** 1.6) : mix(1, .3, step(.24, .8, u)) + step(.8, .9, u); typed += dt * fast * 34; shake = Math.max(0, shake - dt * 2);
      face.set(late ? ['fire', 'happy', 'happy', 'wow'][out] : u > .28 && u < .44 ? 'bad' : 'think', .3); if (u > .3 && !beat) { beat = 1; snd.play('zap', { vol: .5 }); shake = .5; } if (late && beat === 1) { beat = 2; snd.play(out === 0 ? 'alarm' : out === 3 ? 'plasma_charge' : 'whoosh'); } if (late && out === 0) shake = Math.max(shake, .35); if (late && out === 3) shake = Math.max(shake, (u - .8) * 3);
      g.setTransform(q, 0, 0, q, 0, 0); g.fillStyle = C.bg; g.fillRect(0, 0, W, H); if (!calm && shake) g.translate((Math.random() - .5) * shake * 12, (Math.random() - .5) * shake * 12);
      // the graph
      const span = Math.max(.25, u), X = a => 12 + a / span * (GW - 40), Y = a => 14 + (GH - 30) * (1 - Math.min(a, 1.3) / 1.08), col = late && out === 0 ? C.tom : v < .16 ? C.mint : v < .5 ? C.must : C.tom;
      g.strokeStyle = C.grid; g.lineWidth = 1; g.beginPath(); for (let i = 0; i < 6; i++) { const y = Y(i * .2); g.moveTo(0, y); g.lineTo(GW, y); } for (let i = 0; i < 9; i++) { const x = ((i / 8 * GW - (u > .25 ? u * GW * 1.6 : 0)) % GW + GW) % GW; g.moveTo(x, 0); g.lineTo(x, GH); } g.stroke();
      const line = f => { g.beginPath(); for (let i = 0; i <= 220; i++) { const a = u * i / 220; g[i ? 'lineTo' : 'moveTo'](X(a), Y(f(a))); } }; g.lineJoin = 'round'; if (sim.s.lastSeed) { g.setLineDash([4, 7]); g.strokeStyle = '#3d7672'; g.lineWidth = 2; line(this_(sim)); g.stroke(); g.setLineDash([]); }
      line(L); g.lineTo(X(u), GH); g.lineTo(X(0), GH); const fill = g.createLinearGradient(0, 0, 0, GH); fill.addColorStop(0, col + '55'); fill.addColorStop(1, col + '05'); g.fillStyle = fill; g.fill(); line(L); g.shadowColor = col; g.shadowBlur = 14; g.strokeStyle = col; g.lineWidth = 4; g.stroke(); g.fillStyle = C.cream; g.beginPath(); g.arc(X(u), Y(v), 6 + Math.sin(t * 9) * 1.5, 0, 7); g.fill(); g.shadowBlur = 0;
      if (Math.random() < .6) bits.push({ x: X(u), y: Y(v), vx: -30 - Math.random() * 70, vy: (Math.random() - .5) * 90, l: 1, c: col });
      for (const b of bits) { b.l -= dt * 1.5; b.x += b.vx * dt; b.y += b.vy * dt; g.globalAlpha = Math.max(0, b.l); g.fillStyle = b.c; g.fillRect(b.x, b.y, 3, 3); } g.globalAlpha = 1; while (bits.length && (bits[0].l <= 0 || bits.length > 90)) bits.shift();
      g.fillStyle = C.dim; g.font = '14px D'; g.textAlign = 'left'; g.fillText('how wrong it is', 14, 24); g.textAlign = 'right'; g.fillStyle = col; g.font = '26px D'; g.fillText(late && out === 0 && u > .93 ? 'NaN' : (v * 9.4).toFixed(2), GW - 14, 34); g.fillStyle = C.dim; g.font = '13px D'; g.fillText('step ' + (u * 48000 * brain | 0).toLocaleString('en'), GW - 14, 54);
      // the net, firing
      const NX = i => O + 26 + i / (layers - 1) * (PW * .56 - 52), P = (i, j) => [NX(i), NY + net[i][j].y * NH]; if (Math.random() < dt * (14 + brain * 3) * (1 + u)) { const back = Math.random() < .35, i = Math.random() * (layers - 1) | 0; pulses.push({ i, a: Math.random() * net[i].length | 0, b: Math.random() * net[i + 1].length | 0, k: 0, back }); }
      g.lineWidth = 1; g.strokeStyle = '#1d4c4a'; g.beginPath(); for (let i = 0; i < layers - 1; i++) for (let a = 0; a < net[i].length; a++) for (let b = 0; b < net[i + 1].length; b++) { g.moveTo(...P(i, a)); g.lineTo(...P(i + 1, b)); } g.stroke();
      for (const p of pulses) { p.k += dt * 3.4 * fast; const A = P(p.i, p.a), B = P(p.i + 1, p.b), k = p.back ? 1 - p.k : p.k, x = mix(A[0], B[0], k), y = mix(A[1], B[1], k); g.strokeStyle = p.back ? C.tom : C.mint; g.globalAlpha = .5; g.lineWidth = 2; g.beginPath(); g.moveTo(...(p.back ? B : A)); g.lineTo(x, y); g.stroke(); g.globalAlpha = 1; g.fillStyle = C.cream; g.beginPath(); g.arc(x, y, 2.6, 0, 7); g.fill(); if (p.k >= 1) { p.end = 1; net[p.back ? p.i : p.i + 1][p.back ? p.a : p.b].h = 1; } } for (let i = pulses.length; i--;) if (pulses[i].end) pulses.splice(i, 1);
      net.forEach((l, i) => l.forEach((n, j) => { n.h = Math.max(0, n.h - dt * 2.4); const [x, y] = P(i, j), on = Math.max(n.h, late && out ? .8 : 0); g.fillStyle = late && out === 0 ? (Math.sin(t * 30 + j * 3 + i) > 0 ? C.tom : '#3a2320') : on > .1 ? C.must : '#2f7f7a'; g.beginPath(); g.arc(x, y, 5 + on * 3, 0, 7); g.fill(); }));
      // report card
      const SX = O + PW * .6, SW = W - SX - 14; skills.forEach((k, i) => { const y = NY + 13 + i * NH / 4, p = clamp(k.hot ? late ? mix(k.a, k.to, step(0, .16, u - .8)) : k.a + (k.to === k.a && !last ? .06 : .04) * Math.abs(Math.sin(t * 3)) : k.a, 0, 1); g.textAlign = 'left'; g.font = '13px D'; g.fillStyle = k.hot ? C.cream : C.dim; g.fillText(k.n, SX, y); g.fillStyle = '#17393e'; g.fillRect(SX, y + 5, SW, 8); g.fillStyle = k.hot ? late && out ? C.mint : C.must : '#3d7672'; g.fillRect(SX, y + 5, SW * p, 8); });
      // Crumb trying the same question again and again
      const fs = Math.min(H - TY - 12, PW * .27), FX = O + 12, fw = fs * face.c.width / face.c.height; g.save(); g.beginPath(); g.roundRect(FX, TY, fw, fs, 10); g.clip(); g.drawImage(face.c, FX, TY, fw, fs); g.restore(); g.strokeStyle = '#2f7f7a'; g.lineWidth = 3; g.beginPath(); g.roundRect(FX, TY, fw, fs, 10); g.stroke();
      g.textAlign = 'left'; g.fillStyle = C.dim; g.font = '500 13px R'; g.fillText(S[0], FX + fw + 14, TY + 16); g.fillStyle = C.cream; g.font = '500 16px R'; if (stage === 1 && fog > .02) g.fillStyle = fog > .5 ? C.dim : C.must; else if (stage === 1) g.fillStyle = C.mint; wrap(g, text, FX + fw + 14, TY + 38, PW - fw - 40, 20, s => mess(s, fog, t * 14 | 0), typed | 0);
      mark.style.left = clamp(marker(u), .01, .99) * 100 + '%';
      if (u < 1) return requestAnimationFrame(tick); if (!done) { done = 1; sim.s.lastSeed = [out, seed]; const f = document.createElement('div'); f.className = 'stamp'; f.style.color = ZONE[out]; f.textContent = TRAIN.out[out] + (out ? '!' : ''); box.append(f); snd.play(out ? 'train_good' : 'train_bad'); if (out === 3) { snd.play('plasma_ignite'); const x = document.createElement('div'); x.className = 'flash'; d.append(x); } if (out === 0) shake = 1; setTimeout(() => { done = 2; }, 1900); }
      done === 2 ? (d.remove(), end_()) : requestAnimationFrame(tick);
    }; requestAnimationFrame(tick);
  });
}
let ghost, ghostOf; const this_ = sim => { const k = sim.s.lastSeed; if (ghostOf !== k) { ghostOf = k; ghost = curve(...k); } return ghost; };
function wrap(g, s, x, y, w, lh, fx = s => s, most = 999) { let l = '', n = 0; const put = () => { const a = l.slice(0, Math.max(0, most - n)); n += l.length; if (a) g.fillText(fx(a), x, y); }; for (const word of s.split(' ')) { if (g.measureText(l + word).width > w && l) { put(); y += lh; l = ''; } l += word + ' '; } put(); }

const nice = k => 'x' + (k > 1e3 ? '∞' : k % 1 ? k.toFixed(1) : k), num = n => n >= 1e15 ? '∞' : Math.round(n).toLocaleString('en');
// Before and after: how clever it was, how clever it is, who it has just overtaken and what it can do now.
async function grown(sim, out, skill, got, S) {
  const b = sim.s.brain, A = BRAINS[b - 1], B = BRAINS[b], T = TRAIN.result[out], last = b === 12, img = B.face ? portrait(B.face) : B.pic ? pic(B.pic) : '', from = 2 * A.x, to = last ? 1e15 : 2 * B.x;
  const d = full(`<div class="grow"><div class="l"><h1 class="d">${T[0]}</h1><div class="iq"><small>IQ</small><b>${num(from)}</b><em>${nice(B.x / A.x)}</em></div><p class="tp">Every machine now thinks <b>${last ? 'as much as it likes' : (B.x / A.x % 1 ? (B.x / A.x).toFixed(1) : B.x / A.x) + ' times as much'}</b>.</p><div class="than">${img ? `<img src="${img}" alt="">` : ''}<div><h2>${B.than}</h2><p>${B.say}</p></div></div></div><div class="r"><div class="paper qa"><small>${S[0]}</small><p class="old"><i>before</i>${S[1][b - 2]}</p><p class="now"><i>now</i><span></span></p></div>${B.can ? `<div class="paper can"><small>From now on it</small><h2>${B.new[0].replace(/^(Is|Does|Plugs|Updates|Flips|Whispers|Fixes|Buys)/, w => w.toLowerCase())}</h2><p>${B.new[1]}</p></div>` : ''}${got ? `<p class="gain">${icon(SKILLS[skill].icon)} <b>${SKILLS[skill].name} +${got}</b>, now ${sim.s.skills[skill]}${out === 3 && !last ? '. The next run is 40% full.' : ''}</p>` : ''}<button class="btn">${last ? 'Hello' : T[2]}</button></div></div>`);
  let quick = 0; const nap = async s => { const end = performance.now() + s * 1000; while (performance.now() < end && !quick) await new Promise(r => setTimeout(r, 40)); }, q = s => d.querySelector(s), on = (s, sound) => { q(s)?.classList.add('on'); if (sound) snd.play(sound); }, done = tap(d, '.btn'); d.addEventListener('pointerdown', e => { if (!e.target.closest('.btn')) quick = 1; });
  await nap(.5); snd.play('users_up'); for (let T0 = performance.now(), u = 0; u < 1; await new Promise(r => setTimeout(r, 30))) { u = quick ? 1 : Math.min(1, (performance.now() - T0) / (last ? 2600 : 1300)); q('.iq b').textContent = num(from * Math.pow(to / from, ease(u))); } q('.iq b').textContent = num(to);
  on('.iq', 'train_good'); on('.tp'); await nap(.55); on('.than', 'rank_up'); await nap(.8); on('.qa', 'page'); await nap(.7); const s = S[1][b - 1], o = q('.now span'); for (let i = 0; i <= s.length; i++) { o.textContent = quick ? s : s.slice(0, i); if (quick) break; if (i % 3 === 0) snd.any('crumb_blip', 5, { rate: 1.25 - b * .045, vol: .6 }); await nap(.032); }
  on('.now'); await nap(.4); on('.can', 'unlock'); await nap(.25); on('.gain'); on('.btn'); await done; d.remove();
}
export async function trainResult(sim, out, plan, skill, got, test) {
  if (!out) { const [title, text, btn] = TRAIN.result[0]; await card(title, `<p>${text}</p><p>You kept <b>${Math.round(sim.keeps(plan) * 100)}%</b> of the study. The next try has better odds.</p>`, btn); return; }
  await grown(sim, out, skill, got, test);
  if (sim.s.brain >= 12) return; const c = sim.traitChoices(out === 1 ? 2 : 3); if (!c.length) return;
  const d = full(`<h1 class="d">It also picked up a habit</h1><p>${TRAIN.trait}</p><div class="pick">${c.map(t => { const T = TRAITS[t]; return `<button class="paper" data-v="${t}"><h3>${icon(T.icon)} ${T.name}</h3><p>"${T.say}"</p><b>${T.fx}</b></button>`; }).join('')}</div>`);
  sim.addTrait(await tap(d, 'button')); snd.play('levelup'); d.remove();
}

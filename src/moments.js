// The big full-screen moments: training, pitching, stage cards, the end.
import { icon } from './icons.js';
import { TRAITS, ITEMS, STAFF, STAGES, PLACES } from './data.js';
import { KNOBS, TRAIN_HINT, TRAIN_SAY, PITCH, SHARK, SHARK_END, ENDINGS } from './lines.js';
import * as snd from './audio.js';
const top = () => document.getElementById('top'), pick = a => a[Math.random() * a.length | 0], clamp = (v, a, b) => Math.max(a, Math.min(b, v)), wait = s => new Promise(r => setTimeout(r, s * 1000));
export const pic = id => `assets/icons/${id}.webp`;
export function full(html) { const d = document.createElement('div'); d.className = 'full'; d.innerHTML = html; top().append(d); return d; }
export const tap = (el, sel) => new Promise(r => el.querySelectorAll(sel).forEach((b, i) => b.onclick = () => { snd.play('ui_tap'); r(b.dataset.v ?? i); }));

export async function card(title, text, btn = 'Okay', extra = '') { const d = full(`<div class="paper taped"><h1>${title}</h1>${text}${extra}<button class="btn">${btn}</button></div>`); await tap(d, '.btn'); d.remove(); }

export async function stageCard(S, prev, n) {
  const news = [...Object.keys(ITEMS).filter(i => ITEMS[i].at === n).map(i => [pic(i), ITEMS[i].name]), ...Object.keys(STAFF).filter(i => STAFF[i].at === n).map(i => [pic(i), STAFF[i].name + ' wants a job'])];
  snd.play('stage_up'); snd.duck(2.8);
  await card(S.title, `<p style="color:#8a786b;font-weight:700;font-size:13px">You are now, officially:</p><p>${S.note}</p>${prev.cash ? `<p><b>+$${short(prev.cash)}</b>, from somewhere</p>` : ''}`, n === STAGES.length ? 'Oh no' : 'Sure', news.length ? `<div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-bottom:12px">${news.map(([p, t]) => `<div style="width:92px;font:500 12px R"><img src="${p}" alt="" style="width:76px;height:64px;object-fit:contain"><br>${t}</div>`).join('')}</div>` : '');
}
export const short = n => { n = Math.max(0, n); if (n < 1000) return n < 10 && n % 1 ? n.toFixed(1) : String(Math.floor(n)); const u = ['K', 'M', 'B', 'T', 'Q']; let i = -1; while (n >= 1000 && i < 4) { n /= 1000; i++; } return (n < 10 ? n.toFixed(2) : n < 100 ? n.toFixed(1) : n | 0).toString().replace(/(\.\d*?)0+$/, '$1').replace(/\.$/, '') + u[i]; };

// Three knobs. Two do something. One was never connected.
export async function training(sim, face) {
  const last = sim.s.brain === 11, LEN = window.TRAIN_LEN || (last ? 32 : 24), names = [...KNOBS].sort(() => Math.random() - .5).slice(0, 3), dud = Math.random() * 3 | 0;
  const d = full(`<h1 class="d">${last ? 'The last training run' : 'Training run'}</h1><p>${sim.s.brain === 1 ? TRAIN_HINT[0] : pick(TRAIN_HINT)}</p><canvas class="graph" width="900" height="420"></canvas><div class="time"><i></i></div><div class="knobs">${names.map((n, i) => `<div class="knob" data-k="${i}"><div></div>${n}</div>`).join('')}</div>`);
  const g = d.querySelector('canvas').getContext('2d'), bar = d.querySelector('.time i'), k = [.5, .5, .5].map(() => Math.random()), goal = k.map(v => (v + .3 + Math.random() * .4) % 1), line = [], el = [...d.querySelectorAll('.knob')];
  const paint = i => el[i].firstChild.style.transform = `rotate(${k[i] * 270 - 135}deg)`; k.forEach((_, i) => paint(i));
  el.forEach((e, i) => {
    let p = null, n = 0; e.onpointerdown = v => { p = [v.clientX, v.clientY]; e.setPointerCapture(v.pointerId); v.preventDefault(); };
    e.onpointermove = v => { if (!p) return; const m = (v.clientX - p[0] - (v.clientY - p[1])) / 190; p = [v.clientX, v.clientY]; k[i] = clamp(k[i] + m, 0, 1); paint(i); if ((n += Math.abs(m)) > .045) { n = 0; snd.play('knob', { rate: .8 + k[i] * .5 }); } };
    e.onpointerup = e.onpointercancel = () => p = null; e.onwheel = v => { k[i] = clamp(k[i] - Math.sign(v.deltaY) * .04, 0, 1); paint(i); };
  });
  snd.music('m_training');
  let t = 0, prev = performance.now(), sum = 0, w = 0, say = '', sayT = 2, spikes = [LEN * .34, LEN * .68], sp = null, spT = 0, kick = 0, off = [Math.random() * 9, Math.random() * 9, Math.random() * 9];
  await new Promise(done => {
    const step = now => {
      const dt = Math.min(.12, (now - prev) / 1000); prev = now; t += dt; kick = Math.max(0, kick - dt * .5);
      let err = 0; for (let i = 0; i < 3; i++) if (i !== dud) { goal[i] = clamp(goal[i] + Math.sin(t * .7 + off[i]) * dt * (.018 + sim.s.brain * .004), .04, .96); err += Math.abs(k[i] - goal[i]) / 2; }
      const loss = clamp(.1 + err * 1.55 + kick + (1 - t / LEN) * .1 + (Math.random() - .5) * (.02 + err * .1), .03, 1.1); line.push(loss); if (t > 3) { sum += Math.min(.5, err + kick * .5) * dt; w += dt; }
      if (spikes.length && t > spikes[0]) { spikes.shift(); sp = document.createElement('button'); sp.className = 'spike'; sp.textContent = pick(['Unplug it. Plug it in.', 'Hit the side!', 'Blow on it!', 'Say something nice!']); sp.style.top = 26 + Math.random() * 26 + '%'; sp.style.left = 12 + Math.random() * 30 + '%'; spT = 2.6; kick = .35; snd.play('alarm'); sp.onpointerdown = () => { snd.play('coin'); kick = 0; sp.remove(); sp = null; }; d.append(sp); }
      if (sp && (spT -= dt) < 0) { sp.remove(); sp = null; kick = .8; for (let i = 0; i < 3; i++) goal[i] = Math.random() * .9 + .05; snd.play('zap'); }
      if ((sayT -= dt) < 0) { say = pick(TRAIN_SAY[err < .13 ? 'good' : 'bad']); sayT = 1.8; snd.any('crumb_blip', 5, { rate: err < .13 ? 1.2 : .7 }); }
      g.fillStyle = '#0c2226'; g.fillRect(0, 0, 900, 420); g.strokeStyle = '#1c4247'; g.lineWidth = 2; for (let y = 60; y < 420; y += 70) { g.beginPath(); g.moveTo(0, y); g.lineTo(900, y); g.stroke(); }
      const n = line.length, X = i => i / n * (880 * Math.min(1, t / LEN * .75 + .25)), Y = v => 395 - v * 345; g.lineWidth = 9; g.lineJoin = 'round'; g.strokeStyle = loss < .33 ? '#9fe0c4' : loss < .58 ? '#f0b13c' : '#ff7a52'; g.beginPath(); const st = Math.max(1, n / 300 | 0); for (let i = 0; i < n; i += st) g[i ? 'lineTo' : 'moveTo'](X(i), Y(line[i])); g.stroke(); g.fillStyle = '#f6e7c8'; g.beginPath(); g.arc(X(n - 1), Y(loss), 13, 0, 7); g.fill();
      g.font = '34px D'; g.fillText(say, 26, 48); g.font = '24px D'; g.fillStyle = '#5f9a94'; g.fillText('wrongness', 756, 40); bar.style.width = Math.min(100, t / LEN * 100) + '%'; t < LEN ? requestAnimationFrame(step) : done();
    }; requestAnimationFrame(step);
  });
  sp?.remove(); const avg = sum / w, score = clamp(1.12 - avg / .3, 0, 1); d.remove(); return { score, dud: names[dud] };
}
export async function trainResult(sim, win, score, dud) {
  snd.play(win ? 'train_good' : 'train_bad');
  const g = win ? (score > .8 ? 'Suspiciously good' : score > .5 ? 'It worked?' : 'Technically a success') : 'It forgot spoons';
  await card(g, `<p>${win ? `Crumb is now <b>brain ${sim.s.brain}</b>. ${score > .5 ? 'It looked at you for a long time.' : 'Something rattles in there now. Do not shake it.'}` : 'It came out worse. That can happen. You kept about half of the numbers.'}</p><p style="font-size:13px;color:#6d5f58">The knob "${dud}" was not connected to anything.</p>`, win ? 'And now?' : 'Fine');
  if (!win) return; const c = sim.traitChoices(); if (!c.length || sim.s.brain >= 12) return;
  const d = full(`<h1 class="d">Crumb learned something</h1><p>You get to decide what. You were not told this was your job.</p><div class="pick">${c.map(t => { const T = TRAITS[t]; return `<button class="paper" data-v="${t}"><h3>${icon(T.icon)} ${T.name}</h3><p>"${T.say}"</p><b>${T.fx}</b></button>`; }).join('')}</div>`);
  sim.addTrait(await tap(d, 'button')); snd.play('levelup'); d.remove();
}
export async function pitch(sim) {
  const styles = ['bold', 'plain', 'fog'], fav = pick(styles), qs = [...PITCH].sort(() => Math.random() - .5).slice(0, 3); let score = 0;
  for (let i = 0; i < 3; i++) {
    const [q, ...a] = qs[i]; a.sort(() => Math.random() - .5); snd.any('shark_talk', 2);
    const d = full(`<img class="port" src="${pic('shark')}" alt="A shark in a suit"><p style="max-width:380px"><i>${i ? '' : pick(SHARK[fav])}</i></p><h1 class="d" style="font-size:30px;max-width:460px">"${q}"</h1><div class="time"><i style="width:100%"></i></div><div class="pick">${a.map(x => `<button class="paper" data-v="${x[1]}"><h3>${x[0]}</h3></button>`).join('')}</div>`);
    const bar = d.querySelector('.time i'); bar.style.transition = 'width 11s linear'; requestAnimationFrame(() => requestAnimationFrame(() => bar.style.width = '0'));
    const v = await Promise.race([tap(d, 'button'), wait(11.2).then(() => null)]); const ok = v === fav; score += v == null ? 0 : ok ? 1 : .3; d.querySelector('.pick').innerHTML = `<h1 class="d" style="font-size:26px;text-align:center">${v == null ? 'You said nothing. It got awkward.' : ok ? 'The shark smiles with all rows.' : 'The shark blinks. Sideways.'}</h1>`; bar.parentNode.remove(); snd.play(ok ? 'hype' : 'ui_no'); await wait(1.3); d.remove();
  }
  score /= 3; const m = sim.pitchDone(score), P = sim.s.promise; snd.play('coins_big');
  await card('$' + short(m), `<p>${pick(SHARK_END[score > .75 ? 'good' : score > .4 ? 'ok' : 'bad'])}</p>${P ? `<p>In the excitement you <b>promised ${short(P.tps)} thinks per second</b> within 4 minutes. It seemed polite.</p>` : ''}`, 'Shake the fin');
}
export async function ending(sim, world, again) {
  const s = sim.s, kind = s.tapes > 70 ? 'tape' : s.hype > 88 && s.pitches > 6 ? 'hype' : s.nice >= s.odd ? 'nice' : 'odd', E = ENDINGS[kind]; snd.music('m_singularity'); snd.ambience(null); snd.play('singularity_hit');
  world.finale = 1; const p = sim.crumbPos; world.focus(p); world.want.dist = innerWidth < innerHeight ? 21 : 16; world.view.y = 1.7; await wait(7);
  const f = document.createElement('div'); f.className = 'fade'; top().append(f); f.style.background = '#f6e7c8'; f.style.color = '#241f29'; f.style.transitionDuration = '2.5s'; await wait(.1); f.classList.add('on'); await wait(3);
  for (const t of E.text) { f.innerHTML = `<h1 class="d" style="font-size:30px;max-width:560px">${t}</h1>`; await wait(4.6); }
  const m = s.t / 60 | 0; const keep = s.traits;
  f.innerHTML = `<p>ending</p><h1>${E.title}</h1><p>${m} minutes · ${s.gigsDone} gigs · ${s.incidentsDone} problems · ${s.tapes} rolls of tape · ${s.pitches} sharks<br>Things understood: 0</p><h2 style="margin-top:12px">Go again? Crumb thinks 50% faster and remembers one thing:</h2><div class="tr" style="justify-content:center;max-width:560px">${keep.map(t => `<button class="btn l" data-v="${t}">${TRAITS[t].name}</button>`).join('')}</div>`;
  const k = await tap(f, 'button'); world.finale = 0; f.remove(); again(k);
}

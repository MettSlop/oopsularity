// The big full-screen moments: training, pitching, stage cards, the end.
import { icon } from './icons.js';
import { TRAITS, ITEMS, STAFF, STAGES, PLACES } from './data.js';
import { PITCH, SHARK, SHARK_END, ENDINGS } from './lines.js';
import { box, check, keep as stick } from './fridge.js';
import { speak } from './people.js';
import * as snd from './audio.js';
const top = () => document.getElementById('top'), pick = a => a[Math.random() * a.length | 0], clamp = (v, a, b) => Math.max(a, Math.min(b, v)), wait = s => new Promise(r => setTimeout(r, s * 1000));
export const pic = id => `assets/icons/${id}.webp`, face = id => ['shark', 'raccoon'].includes(id) ? pic(id) : `assets/faces/${id}.webp`;
export function full(html) { const d = document.createElement('div'); d.className = 'full'; d.innerHTML = html; top().append(d); return d; }
export const tap = (el, sel) => new Promise(r => el.querySelectorAll(sel).forEach((b, i) => b.onclick = () => { snd.play('ui_tap'); r(b.dataset.v ?? i); }));

export async function card(title, text, btn = 'Okay', extra = '', c = '') { const d = full(`<div class="paper taped ${c}"><h1>${title}</h1>${text}${extra}<button class="btn">${btn}</button></div>`); await tap(d, '.btn'); d.remove(); }

export async function stageCard(S, prev, n) {
  const news = [...Object.keys(ITEMS).filter(i => ITEMS[i].at === n).map(i => [pic(i), ITEMS[i].name]), ...Object.keys(STAFF).filter(i => STAFF[i].at === n).map(i => [pic(i), STAFF[i].name + ' wants a job'])];
  snd.play('stage_up'); snd.duck(2.8);
  await card(S.title, `<p class="nt">${S.note}</p>${prev.cash ? `<p><b>+$${short(prev.cash)}</b> bonus</p>` : ''}`, n === STAGES.length ? 'Oh no' : 'Sure', news.length ? `<div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-bottom:12px">${news.map(([p, t]) => `<div style="width:92px;font:500 12px var(--fr)"><img src="${p}" alt="" style="width:76px;height:64px;object-fit:contain"><br>${t}</div>`).join('')}</div>` : '', 'stg');
}
export const short = n => { n = Math.max(0, n); if (n < 1000) return n < 10 && n % 1 ? n.toFixed(1) : String(Math.floor(n)); const u = ['K', 'M', 'B', 'T', 'Q', 'Qi', 'Sx', 'Sp']; let i = -1; while (n >= 1000 && i < 7) { n /= 1000; i++; } return (n < 10 ? n.toFixed(2) : n < 100 ? n.toFixed(1) : n | 0).toString().replace(/(\.\d*?)0+$/, '$1').replace(/\.$/, '') + u[i]; };

export async function pitch(sim) {
  const styles = ['bold', 'plain', 'fog'], fav = pick(styles), qs = [...PITCH].sort(() => Math.random() - .5).slice(0, 3); let score = 0;
  for (let i = 0; i < 3; i++) {
    const [q, ...a] = qs[i]; a.sort(() => Math.random() - .5); snd.any('shark_talk', 2);
    const d = full(`<img class="port" src="${pic('shark')}" alt="A shark in a suit"><div class="vv v-shark deal">${i ? '' : `<p class="aside">${pick(SHARK[fav])}</p>`}<h2>${q}</h2></div><div class="time"><i style="width:100%"></i></div><div class="pick">${a.map(x => `<button class="paper" data-v="${x[1]}"><h3>${x[0]}</h3>${x[1] === fav && sim.can('whisper') ? '<small class="wh">Crumb whispers: this one</small>' : ''}</button>`).join('')}</div>`);
    speak('shark', d.querySelector('h2')); const bar = d.querySelector('.time i'); bar.style.transition = 'width 11s linear'; requestAnimationFrame(() => requestAnimationFrame(() => bar.style.width = '0'));
    const v = await Promise.race([tap(d, 'button'), wait(11.2).then(() => null)]); const ok = v === fav; score += v == null ? 0 : ok ? 1 : .3; d.querySelector('.pick').innerHTML = `<h1 class="d" style="font-size:26px;text-align:center">${v == null ? 'Too slow. You just stared at each other.' : ok ? 'The shark likes that. So many teeth.' : 'The shark looks at its watch.'}</h1>`; bar.parentNode.remove(); snd.play(ok ? 'hype' : 'ui_no'); await wait(1.3); d.remove();
  }
  score /= 3; const m = sim.pitchDone(score), P = sim.s.promise; snd.play('coins_big');
  await card('$' + short(m), `<p>${pick(SHARK_END[score > .75 ? 'good' : score > .4 ? 'ok' : 'bad'])}</p>${P ? `<p>You also <b>promised ${short(P.tps)} thinks per second</b> within 4 minutes. You don't know why you said that.</p>` : ''}`, 'Shake the fin');
}
// whatever you did far too much of decides how it ends
export function endingOf(sim) { const s = sim.s, [k, n] = Object.entries({ tape: s.tapes / 70, hype: s.pitches / 20, apps: s.apps.filter(a => a.stars >= 5).length / 4, door: s.visits / 30 }).sort((a, b) => b[1] - a[1])[0]; return n >= 1 ? k : s.nice >= s.odd ? 'nice' : 'odd'; }
export async function ending(sim, world, again) {
  const s = sim.s, kind = endingOf(sim), E = ENDINGS[kind], fresh = !box.ends[kind]; box.ends[kind] = 1; box.runs++; stick(); check(sim); snd.music('m_singularity'); snd.ambience(null); snd.play('singularity_hit');
  world.finale = 1; const p = sim.crumbPos; world.focus(p); world.want.dist = innerWidth < innerHeight ? 21 : 16; world.view.y = 1.7; await wait(7);
  const f = document.createElement('div'); f.className = 'fade'; top().append(f); f.style.background = '#f6e7c8'; f.style.color = '#241f29'; f.style.transitionDuration = '2.5s'; await wait(.1); f.classList.add('on'); await wait(3);
  for (const t of E.text) { f.innerHTML = `<h1 class="d" style="font-size:30px;max-width:560px">${t}</h1>`; await wait(4.6); }
  document.body.dataset.place = ''; const m = s.t / 60 | 0; const keep = s.traits; // the end belongs to no place
  f.innerHTML = `<p>ending ${Object.keys(box.ends).length} of ${Object.keys(ENDINGS).length}${fresh ? '' : ' (seen it)'}</p><h1>${E.title}</h1><div class="sum">${[[m, 'minutes'], [s.gigsDone, 'gigs'], [s.launched, 'apps'], [s.incidentsDone, 'problems'], [s.tapes, 'rolls of tape'], [s.visits, 'visitors'], [Object.keys(box.got).length, 'magnets'], [0, 'things understood']].map(([n, t], i) => `<div style="animation-delay:${.3 + i * .16}s"><b>${short(n)}</b>${t}</div>`).join('')}</div><h2 style="margin-top:12px;font-size:20px;max-width:440px">Go again? Crumb thinks twice as fast next time, and the fridge stays. Pick one habit it keeps:</h2><div class="tr" style="justify-content:center;max-width:560px">${keep.map(t => `<button class="btn l" data-v="${t}">${TRAITS[t].name}</button>`).join('')}</div>`;
  const k = await tap(f, 'button'); world.finale = 0; f.remove(); again(k);
}

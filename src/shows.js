// Shows: an app launch with its reviews, overtaking a rival, somebody at the door.
import { icon } from './icons.js';
import { SKILLS, ITEMS, usersOf } from './data.js';
import { APP_KINDS, CROWDS, PAIRS, REVIEWS } from './apps.js';
import { RIVALS } from './rivals.js';
import { full, tap, short, pic, face } from './moments.js';
import { stars, tile, vibe } from './sheets.js';
import { nameOf, speak } from './people.js';
import * as snd from './audio.js';
const wait = s => new Promise(r => setTimeout(r, s * 1000)), some = (a, n) => [...a].sort(() => Math.random() - .5).slice(0, n);
const WHO = ['Dave', 'Margaret', 'a goose', 'Uncle Raymond', 'anonymous', 'also Dave', 'P. Igeon', 'Linda from the gym', 'your mum', 'Kevin', 'a verified lobster', 'somebody\'s grandma', 'the kebab man', 'Dave\'s other account'];

// The phone rings with opinions: drum roll, three reviews, the stars, then the users pour in.
export async function launch(sim, a, was, crumb) {
  const P = PAIRS[a.kind + '+' + a.crowd], n = a.stars, C = CROWDS[a.crowd], R = C.says || REVIEWS, pool = n >= 4 ? R.good : n >= 2.5 ? R.ok : R.bad, mixed = n >= 4 ? R.ok : n >= 2.5 ? [...R.good, ...R.bad] : R.bad, who = some(C.names || WHO, 3), says = [P[2], some(pool, 1)[0], some(mixed, 1)[0]].filter((x, i, l) => l.indexOf(x) === i);
  const marks = [n, n + (n < 5 ? .5 : 0), n - .5].map(x => Math.max(1, Math.min(5, Math.round(x))));
  const d = full(`<div class="launch"><div class="phone">${tile(a.kind, a.crowd, 'huge')}<h1>${a.name}</h1><p>${a.v > 1 ? `Version ${a.v}. ` : ''}${APP_KINDS[a.kind].name}, for ${CROWDS[a.crowd].name.toLowerCase()}</p><div class="total">${stars(0)}</div><div class="revs"></div><div class="count" hidden><b>0</b> users</div></div><button class="btn m" hidden>${n >= 4 ? 'We\'re geniuses' : n >= 2.5 ? 'I\'ll take it' : 'Moving on'}</button></div>`);
  let quick = 0; d.onpointerdown = () => { quick = 1; }; const nap = async s => { const end = performance.now() + s * 1000; while (performance.now() < end && !quick) await wait(.05); if (quick) await wait(.05); }; const q = s => d.querySelector(s), revs = q('.revs');
  snd.duck(4); snd.play('app_drum'); await nap(1.5);
  for (let i = 0; i < says.length; i++) { const r = document.createElement('div'); r.innerHTML = `${stars(marks[i])}<p>${says[i]}</p><small>${who[i]}</small>`; revs.append(r); snd.play('page'); await nap(1.25); }
  for (let i = 1; i <= Math.ceil(n); i++) { q('.total').innerHTML = stars(Math.min(n, i)); snd.play('star' + i); await nap(.2); }
  await nap(.2); snd.play(n >= 4 ? 'app_hit' : n >= 2.5 ? 'levelup' : 'app_flop'); d.firstChild.classList.add(n >= 4 ? 'win' : n < 2.5 ? 'lose' : 'fine'); crumb?.set(n >= 4 ? 'wow' : n >= 2.5 ? 'happy' : 'bad', 4);
  const why = a.why, tip = why.hot && n >= 3 ? 'Good timing, everybody\'s into that right now.' : why.fit === 3 ? 'That pair is a perfect fit.' : why.fit === 0 ? 'Wrong crowd. Nobody wanted that.' : why.gap < -1 ? `It needs more ${SKILLS[APP_KINDS[a.kind].skill].name.toLowerCase()}.` : why.fit === 1 ? 'Not really the right crowd for it.' : 'Decent idea. Train it up and make version ' + (a.v + 1) + '.'; revs.insertAdjacentHTML('beforeend', `<em>${tip}</em>`);
  const goal = usersOf(a.peak), c = q('.count'); c.hidden = false; snd.play('users_up'); for (let T = performance.now(), u = 0; u < 1 && !quick; await wait(.04)) { u = Math.min(1, (performance.now() - T) / 1100); c.firstChild.textContent = short(goal * u ** 3); } c.innerHTML = `<b>${short(goal)}</b> users on the way`;
  const b = q('.launch>button'); b.hidden = false; await tap(d, '.launch>button'); d.remove();
}

export async function overtake(sim, id, cash, crumb) {
  crumb.set('wow', 4); const R = RIVALS.find(r => r.id === id), n = 10 - sim.s.passed.indexOf(id) - 1; snd.play('rank_up'); snd.duck(3);
  const d = full(`<div class="beat"><h1 class="d">${n === 1 ? 'Number one!' : `We're #${n}!`}</h1><div class="lane"><div class="us"><img class="cf" src="${crumb.c.toDataURL()}" alt=""><b>Crumb</b></div><div class="them"><img src="${face(id)}" alt=""><b>${R.name}</b></div></div><div class="paper vv v-${id}"><p class="who">${R.name}</p><h2>${R.passed}</h2><p><b>+$${short(cash)}</b> and everybody\'s talking about it.</p><button class="btn">${n === 1 ? 'Who\'s going to tell Crumb?' : 'Next'}</button></div></div>`); speak(id, d.querySelector('h2')); await tap(d, '.btn'); d.remove();
}

const FX = { cash: n => [`${n < 0 ? '-' : '+'}$${short(Math.abs(n))}`, n > 0, 'coin'], hype: n => [`Hype ${n > 0 ? '+' : ''}${n}`, n > 0, 'hype'], users: n => [`${n > 0 ? '+' : ''}${Math.round(n * 100)}% app users`, n > 0, 'people'], xp: n => [`Study +${Math.round(n * 100)}%`, 1, 'learn'], skill: k => [`${SKILLS[k].name} +1`, 1, SKILLS[k].icon], chart: n => [`${n > 0 ? '+' : ''}${n} on the Chart`, n > 0, 'chart'], tape: n => [`${n} machine${n > 1 ? 's' : ''} taped`, 0, 'tape'], broken: n => [`${n} machine${n > 1 ? 's' : ''} stopped`, 0, 'fix'], gift: id => [ITEMS[id].name, 1, 'build'] };
export const chips = did => did.map(([k, n]) => { const [t, good, ic] = FX[k](n); return `<span class="${good ? 'good' : 'bad'}">${icon(ic)} ${t}</span>`; }).join('');
// what an answer is worth, roughly. From brain 6 Crumb tells you which one it would take
const worth = (o, sim) => { const f = (x = {}) => (x.cash || 0) + (x.hype || 0) / 12 + (x.users || 0) * 4 + (x.xp || 0) * 5 + (x.skill ? 1.5 : 0) + (x.chart || 0) / 6 + (x.gift ? 1.5 : 0) - (x.tape || 0) * .4 - (x.broken || 0) * .7, p = sim.visitOdds(o); return p * f(o.yes[1]) + (o.no ? (1 - p) * f(o.no[1]) : 0); };
export async function visit(sim, v, crumb) {
  const tip = sim.can('whisper') ? v.opts.reduce((a, o) => worth(o, sim) > worth(a, sim) ? o : a) : null;
  const d = full(`<div class="visit"><img src="${face(v.who)}" alt=""><div class="paper vv v-${v.who}"><p class="who">${nameOf(v.who)}</p><h2>${v.text}</h2><div class="ans">${v.opts.map((o, i) => { const l = o.skill && vibe(sim.visitOdds(o)); return `<button class="btn l" data-v="${i}">${o.say}${o.skill ? `<small>${icon(SKILLS[o.skill].icon)} ${SKILLS[o.skill].name}: <b class="${l[1]}">${l[0]}</b></small>` : o.p != null ? `<small>${o.p >= .7 ? 'Probably fine' : o.p >= .4 ? 'Could go either way' : 'A long shot'}</small>` : ''}${o === tip ? '<small class="wh">Crumb whispers: this one</small>' : ''}</button>`; }).join('')}</div></div></div>`);
  speak(v.who, d.querySelector('h2')); const i = +await tap(d, '.ans button'), r = sim.answer(v, i), box = d.querySelector('.paper'), C = /^<b>Crumb:<\/b>\s*/.test(r.text), said = C ? 'crumb' : v.who; if (C) { box.className = 'paper vv v-crumb'; const im = d.querySelector('img'); if (crumb?.c) { im.src = crumb.c.toDataURL(); im.className = 'cf'; } } snd.play(r.ok ? 'page' : 'wind_down'); crumb?.set(r.ok ? 'happy' : 'bad', 3);
  box.innerHTML = `<p class="who">${C ? 'Crumb' : v.opts[i].say}</p><h2>${r.text.replace(/^<b>Crumb:<\/b>\s*/, '')}</h2><div class="fx">${chips(r.did)}</div><button class="btn">Okay</button>`; if (r.did.some(([k, n]) => k === 'cash' && n > 0)) snd.play('register');
  speak(said, box.querySelector('h2'), sim.s?.brain); await tap(d, '.paper>.btn'); d.remove(); return r;
}

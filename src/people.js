import { blip, any } from './audio.js';
// Everybody who can knock: name, and what their voice sounds like: [wave, pitch, how much it jumps, ms per syllable, muffled below Hz]
export const PEOPLE = {
  dave: ['Dave', 'triangle', 290, .16, 62, 1500], gran: ['Margaret', 'sawtooth', 380, .1, 96, 1300], kebab: ['The kebab man', 'square', 92, .06, 150, 600], kid: ['A small hedgehog', 'triangle', 640, .35, 68, 3500], courier: ['Express delivery', 'sine', 210, .04, 260, 900],
  council: ['The council', 'square', 330, .03, 104, 1100], press: ['The Shiny Times', 'sawtooth', 460, .3, 58, 2400], lawyer: ['Claw & Claw, for the ocean', 'sawtooth', 160, .08, 92, 900], captain: ['The captain', 'sawtooth', 125, .2, 128, 700], prof: ['A professor', 'triangle', 235, .28, 84, 1000],
  pigeon: ['The pigeon', 'triangle', 185, .1, 74, 700], capybara: ['the capybara', 'sine', 138, .03, 230, 500], goose: ['THE GOOSE', 'sawtooth', 270, .02, 180, 1900], possum: ['The possum', 'sine', 520, .5, 150, 1600], shark: ['The shark', 'sawtooth', 84, .05, 66, 620],
  narrator: ['The raccoon', 'triangle', 225, .22, 70, 1000], radio: ['The radio', 'square', 240, .1, 84, 1300],
  daveai: ['DaveAI', 'square', 300, .16, 62, 1700], inky: ['Inky', 'square', 780, .01, 88, 2600], dingaling: ['Dingaling', 'sine', 880, .4, 92, 5000], goodboy: ['Good Boy', 'sawtooth', 195, .3, 125, 850], nana: ['Nana', 'triangle', 330, .12, 118, 900], brian: ['Brian', 'triangle', 158, .04, 82, 700], orb: ['The Orb', 'sine', 74, .1, 210, 420], ultra: ['Ultra Max Pro', 'sawtooth', 310, .3, 50, 4000], halcyon: ['HALCYON', 'sine', 415, 0, 190, 3000],
};
export const nameOf = id => PEOPLE[id]?.[0] || 'Somebody';
// They say it out loud: words turn up one after the other, in their voice. A tap shows the rest.
export function speak(who, el, brain = 1) {
  const sound = who === 'crumb' ? () => any('crumb_blip', 5, { rate: 1.25 - brain * .045 + Math.random() * .2, vol: .7 }) : (loud, ms) => blip(v, loud, ms);
  const v = PEOPLE[who]?.slice(1) || ['triangle', 260, .15, 75, 1200], words = [], walk = n => { for (const c of [...n.childNodes]) if (c.nodeType === 1) walk(c); else if (c.nodeType === 3 && c.data.trim()) { const f = document.createDocumentFragment(); for (const w of c.data.split(/(\s+)/)) if (w.trim()) { const s = document.createElement('span'); s.className = 'w'; s.textContent = w; f.append(s); words.push(s); } else f.append(w); c.replaceWith(f); } };
  walk(el); const syl = w => Math.max(1, Math.ceil(w.textContent.length / 3.4)), rest = w => /[.!?:]\W*$/.test(w.textContent) ? 2.6 : /[,;]\W*$/.test(w.textContent) ? 1.2 : 0, all = words.reduce((n, w) => n + syl(w) + rest(w), 0) * v[3], ms = v[3] * Math.min(1, 5200 / all);
  return new Promise(done => {
    let i = 0, t, over = 0; const box = el.closest('.full'), end = () => { if (over) return; over = 1; clearTimeout(t); words.forEach(w => w.classList.add('y')); box?.removeEventListener('pointerdown', end); done(); };
    const next = () => { const w = words[i++]; if (!w || !el.isConnected) return end(); w.classList.add('y'); const n = syl(w), loud = w.textContent.length > 2 && w.textContent === w.textContent.toUpperCase() ? 1.5 : 1; for (let k = 0; k < n; k++) setTimeout(() => !over && sound(loud, ms), k * ms); t = setTimeout(next, (n + rest(w)) * ms); };
    box?.addEventListener('pointerdown', end); t = setTimeout(next, 260);
  });
}
// what a gig is written on, see css/voices.css. Mails have "subject | text"
export function msg(g, text = g.what) {
  const k = g.kind || 'sms', cut = k === 'mail' && text.includes('|') ? text.split('|') : null;
  const body = cut ? `<b>${cut[0].trim()}</b>${cut.slice(1).join('|').trim()}` : k === 'ransom' ? text.split(' ').map(w => `<span>${w}</span>`).join(' ') : k === 'telegram' ? `<span>${text}</span>` : text;
  return `<div class="msg k-${k}"><small>${g.who}</small><p>${body}</p></div>`;
}
// just a few syllables, for a toast
export const say = (who, n = 4) => { const v = PEOPLE[who]?.slice(1); if (v) for (let i = 0; i < n; i++) setTimeout(() => blip(v, 1, v[3]), i * v[3]); };

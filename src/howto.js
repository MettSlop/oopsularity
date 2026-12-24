// Tap a goal and it tells you what to do about it, looking at how things are right now.
import { ITEMS, STAFF, PLACES, UPS, UP_AT, CHART } from './data.js';
import { RIVALS } from './rivals.js';
import { short } from './moments.js';
const best = sim => Object.keys(ITEMS).filter(i => ITEMS[i].k === 'compute' && sim.unlocked(i)).sort((a, b) => ITEMS[b].t - ITEMS[a].t)[0];
const thinks = sim => {
  const L = sim.s.items.filter(i => i.state === 'ok'), off = L.filter(i => sim.needsFeed(i) && !i.live).length, hot = L.filter(i => ITEMS[i.id].t && i.temp > 68).length, b = best(sim);
  if (off) return `${off} machine${off > 1 ? 's have' : ' has'} no power. Tap the <b>plug sign</b>, or build more under <b>Zap</b>.`;
  if (hot) return `${hot} machine${hot > 1 ? 's are' : ' is'} too hot and slow. Put something from <b>Cold</b> next to ${hot > 1 ? 'them' : 'it'}.`;
  return `Build more machines. The strongest you can get is <b>${ITEMS[b].name}</b> for $${short(sim.price(b))}.${sim.s.stage + 1 >= UP_AT ? ' Or give the ones you have googly eyes.' : ''}`;
};
export const HOW = {
  tps: thinks, powered: thinks,
  brain: sim => sim.ready ? 'Crumb is ready. Tap <b>Crumb</b>, then <b>Start training run</b>.' : sim.s.split < .3 ? 'Tap <b>Crumb</b> and pull the slider further to <b>Study</b>.' : 'Study has to fill the bar first. More thinks fill it faster.',
  gigs: () => 'Tap <b>Gigs</b> and say yes to something. The ones that say Easy nearly always work out.',
  apps: () => 'Tap <b>Apps</b> and invent one. You pick what it does and who it\'s for.',
  stars: () => 'Every crowd wants something else. Try pairs you haven\'t tried, and train the skill the app needs.',
  users: sim => sim.s.apps.length < sim.appSlots ? 'You have room for another app. Tap <b>Apps</b>.' : 'More stars bring more users. Update the ones people are bored of, and throw out the bad ones.',
  staff: sim => { const n = Object.keys(STAFF).filter(i => sim.s.stage + 1 >= STAFF[i].at && !sim.s.staff[i]); return n.length ? `Tap <b>Team</b>. The ${n[0]} is looking for a job.` : 'Tap <b>Team</b>.'; },
  hype: () => 'Good gigs, good apps and training make people talk. Late gigs and fires do the opposite.',
  rank: sim => { const n = sim.nextRival; return n ? `<b>${RIVALS.find(r => r.id === n).name}</b> is next, ${Math.max(1, Math.ceil(sim.rival(n) - sim.points))} points ahead. A smarter Crumb gives the most, then skills, then app users.` : 'You\'re first. Nobody left.'; },
  pitches: sim => sim.s.stage ? 'The shark phones when it feels like it. Pick up when it rings.' : '',
  visits: () => 'Somebody knocks now and then. Tap them when they do.',
  incidents: () => 'Things break by themselves, don\'t worry. Tap the red bubbles.',
  earned: () => 'Everything counts, gigs and apps. More thinks on <b>Work</b> means more money.',
  place: (sim, g) => `Tap <b>Build</b>, the <b>Move</b> button is at the top. It costs $${short(PLACES[g[1]].cost)}, and you get 80% back for everything you leave here.`,
  skill: sim => { const k = Object.entries(sim.s.skills).sort((a, b) => b[1] - a[1])[0]; return `Every training run raises one skill. Your best is ${k[0]} with ${k[1]}, so give it that book again.`; },
  ups: () => `Tap a machine, then <b>${UPS[1].name || 'Googly eyes'}</b>. It works faster when it can see.`,
  mega: (sim, g) => sim.s.items.some(i => i.id === g[1]) ? `Tap <b>${ITEMS[g[1]].name}</b> and build the next part.` : `Tap <b>Build</b>, then <b>Huge</b>. It costs $${short(ITEMS[g[1]].price)} to start, and the parts cost extra.`,
  trays: sim => sim.s.items.some(i => i.id === 'flinger' && i.on) ? 'Tap <b>The Tray Flinger</b> and send up a tray. Each one costs a bit more.' : 'Tap <b>Build</b>, then <b>Huge</b>, and get <b>The Tray Flinger</b> going.',
};

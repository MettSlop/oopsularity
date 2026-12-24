// Tap a goal and it tells you what to do about it, looking at how things are right now.
import { ITEMS, STAFF, PLACES, UPS, UP_AT, CHART } from './data.js';
import { RIVALS } from './rivals.js';
import { short } from './moments.js';
const best = sim => Object.keys(ITEMS).filter(i => ITEMS[i].k === 'compute' && sim.unlocked(i)).sort((a, b) => ITEMS[b].t - ITEMS[a].t)[0];
// every socket there is, and a power maker that is strong enough
const sources = sim => [...sim.outlets.map(o => o.id), ...sim.s.items.filter(i => ITEMS[i.id].sockets && i.state === 'ok').map(i => i.uid)].filter(x => sim.root(x) != null);
const free = (sim, x) => sim.used(x) < sim.sockets(x), spare = (sim, x) => { const n = sim.net[sim.root(x)]; return n ? n.cap - n.load : 0; };
const maker = (sim, need) => { const L = Object.keys(ITEMS).filter(i => ITEMS[i].k === 'power' && ITEMS[i].gen && sim.unlocked(i)).sort((a, b) => ITEMS[a].gen - ITEMS[b].gen), g = L.find(i => ITEMS[i].gen >= need * 2) || L.at(-1); return g ? `<b>${ITEMS[g].name}</b>` : 'something'; };
const thinks = sim => {
  const L = sim.s.items.filter(i => i.state === 'ok'), off = L.filter(i => sim.needsFeed(i) && !i.live).length, it = L.find(i => sim.needsFeed(i) && i.feed == null), S = sources(sim), hot = L.filter(i => ITEMS[i.id].t && i.temp > 68).length, b = best(sim);
  if (it && !S.some(x => free(sim, x))) return `Every socket is taken. Get ${maker(sim, sim.watts(it))} under <b>Zap</b>, it brings its own.`;
  if (it && sim.bestFeed(it.uid) == null) return `<b>${ITEMS[it.id].name}</b> is too far from a free socket. Move it closer, or put a <b>Plug Family</b> in between.`;
  if (it && !S.some(x => free(sim, x) && spare(sim, x) >= sim.watts(it))) return `There's not enough power left for <b>${ITEMS[it.id].name}</b>. Get ${maker(sim, sim.watts(it))} under <b>Zap</b>.`;
  if (off) return `${off} machine${off > 1 ? 's have' : ' has'} no power. Tap the <b>plug sign</b>, or build more under <b>Zap</b>.`;
  if (hot) return `${hot} machine${hot > 1 ? 's are' : ' is'} too hot and slow. Put something from <b>Cold</b> next to ${hot > 1 ? 'them' : 'it'}.`;
  if (L.length > 3 && !S.some(x => free(sim, x) && spare(sim, x) >= ITEMS[b].watts)) return `Your power's nearly used up. Get ${maker(sim, ITEMS[b].watts)} under <b>Zap</b> first, then more machines.`;
  if (!sim.freeSpot(b)) return `There's no floor left for <b>${ITEMS[b].name}</b>. Tap something weak and sell it.${sim.s.stage + 1 >= UP_AT ? ' Or give the good ones googly eyes.' : ''}`;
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
  rank: sim => { const n = sim.nextRival; return n && sim.finalLocked ? `<b>${RIVALS.find(r => r.id === n).name}</b> is ${Math.max(1, Math.ceil(sim.rival(n) - sim.points))} points ahead. Tap <b>Crumb</b> and let it read. Every book is worth 12 points.` : n ? `<b>${RIVALS.find(r => r.id === n).name}</b> is next, ${Math.max(1, Math.ceil(sim.rival(n) - sim.points))} points ahead. A smarter Crumb gives the most, then skills, then app users.` : 'You\'re first. Nobody left.'; },
  pitches: sim => sim.s.stage ? 'The shark phones when it feels like it. Pick up when it rings.' : '',
  visits: () => 'Somebody knocks now and then. Tap them when they do.',
  incidents: () => 'Things break by themselves, don\'t worry. Tap the red bubbles.',
  earned: () => 'Everything counts, gigs and apps. More thinks on <b>Work</b> means more money.',
  place: (sim, g) => `Tap <b>Build</b>, the <b>Move</b> button is at the top. It costs $${short(PLACES[g[1]].cost)}, and you get 80% back for everything you leave here.`,
  skill: sim => { const k = Object.entries(sim.s.skills).sort((a, b) => b[1] - a[1])[0]; return `Every training run raises one skill. Your best is ${k[0]} with ${k[1]}, so give it that book again.`; },
  ups: () => `Tap a machine, then <b>${UPS[1].name || 'Googly eyes'}</b>. It works faster when it can see.`,
  mega: (sim, g) => sim.s.items.some(i => i.id === g[1]) ? `Tap <b>${ITEMS[g[1]].name}</b> and build the next part.` : !sim.freeSpot(g[1]) ? `<b>${ITEMS[g[1]].name}</b> needs ${ITEMS[g[1]].w} by ${ITEMS[g[1]].d} free tiles in one piece. Move or sell a few things first.` : `Tap <b>Build</b>, then <b>Huge</b>. It costs $${short(ITEMS[g[1]].price)} to start, and the parts cost extra.`,
  trays: sim => sim.s.items.some(i => i.id === 'flinger' && i.on) ? 'Tap <b>The Tray Flinger</b> and send up a tray. Each one costs a bit more.' : 'Tap <b>Build</b>, then <b>Huge</b>, and get <b>The Tray Flinger</b> going.',
};

// What stays when a run ends: magnets, the hats they unlock, and which endings were seen.
import { ITEMS } from './data.js';
const KEY = 'oopsfridge1';
const empty = () => ({ got: {}, hat: null, ends: {}, runs: 0 });
export const box = (() => { try { return { ...empty(), ...JSON.parse(localStorage.getItem(KEY)) }; } catch { return empty(); } })();
export const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(box)); } catch { /* private window */ } };

export const HATS = { cone: 'Traffic cone', party: 'Party hat', chef: 'Chef hat', nest: 'The pigeon\'s spare nest', tinfoil: 'Tinfoil hat', captain: 'Captain\'s hat', propeller: 'Propeller hat', cowboy: 'Cowboy hat', wizard: 'Wizard hat', crown: 'Crown (cardboard)', graduate: 'Graduation hat', halo: 'Halo (lamp)' };

const max = o => Math.max(0, ...Object.values(o || {}));
// [id, name, what to do, check, hat]
export const MAGNETS = [
  ['plug', 'It\'s alive', 'Plug something in', s => s.s.items.some(i => i.live && ITEMS[i.id].t)],
  ['gig', 'Professional', 'Finish a gig', s => s.s.gigsDone > 0],
  ['tape', 'Silver hands', 'Use 10 rolls of tape', s => s.s.tapes >= 10, 'cone'],
  ['app', 'There\'s an app for that', 'Launch an app', s => s.s.launched > 0],
  ['gigs', 'Forty strangers', 'Finish 40 gigs', s => s.s.gigsDone >= 40, 'party'],
  ['fire', 'Well done', 'Put out 5 fires', s => (s.s.fires || 0) >= 5, 'chef'],
  ['pigeon', 'Employee of the month', 'Get the pigeon to snack level 3', s => s.s.staff.pigeon >= 3, 'nest'],
  ['awful', 'Nobody asked', 'Launch an app with 1 star or less', s => s.s.apps.some(a => a.v && a.stars <= 1), 'tinfoil'],
  ['door', 'Open door policy', 'Answer the door 12 times', s => s.s.visits >= 12],
  ['promise', 'You actually did it', 'Keep a promise to the shark', s => (s.s.kept || 0) > 0, 'cowboy'],
  ['eyes', 'They\'re watching', 'Put googly eyes on 10 machines', s => (s.s.eyes || 0) >= 10, 'propeller'],
  ['ferry', 'Man overboard', 'Move onto the ferry', s => s.s.place === 'ferry', 'captain'],
  ['five', 'Five stars', 'Launch a perfect app', s => s.s.stars >= 5, 'crown'],
  ['wow', 'Oops', 'Get a breakthrough in training', s => (s.s.runs || []).includes(3), 'wizard'],
  ['flops', 'Character building', 'Flop two training runs', s => (s.s.runs || []).filter(r => !r).length >= 2],
  ['iq', 'Awkward', 'Get Crumb to IQ 100', s => s.s.brain >= 5],
  ['alone', 'Look, no hands', 'Let Crumb buy 15 machines by itself', s => (s.s.autoN || 0) >= 15],
  ['skill', 'Teacher\'s pet', 'Get a skill to 10', s => max(s.s.skills) >= 10, 'graduate'],
  ['round', 'All-rounder', 'Get every skill to 4', s => Math.min(...Object.values(s.s.skills)) >= 4],
  ['book', 'Market research', 'Try 15 different apps', s => Object.keys(s.s.book).length >= 15],
  ['hype', 'Too famous', 'Reach 100 hype', s => s.s.hype >= 99.5],
  ['team', 'Zoo', 'Employ all 4 animals', s => Object.keys(s.s.staff).length >= 4],
  ['billion', 'Everybody and their dog', 'Reach 1B app users', s => s.users >= 1e9],
  ['huge', 'Small sun, big oven', 'Light The Donut', s => !!s.s.mega.donut],
  ['trays', 'It\'s raining trays', 'Put 30 trays in orbit', s => s.s.trays >= 30],
  ['spot', 'Good boy', 'Bring Spot home', s => !!s.s.mega.hole],
  ['first', 'Don\'t look down', 'Be number one on the Chart', s => s.rank === 1],
  ['clean', 'Clean hands', 'Reach the pool with no tape at all', s => s.s.place === 'pool' && !s.s.tapes],
  ['bins', 'Table for one', 'Go through the bins 5 times', s => (s.s.toy.used.alley || 0) >= 5],
  ['spin', 'Hold on', 'Have 10 machines running on Spin', s => s.s.place === 'laundry' && s.s.toy.wash === 3 && s.s.items.filter(i => i.live).length >= 10],
  ['deep', 'There\'s a fish in it', 'Fill the pool right up', s => s.water > .86],
  ['sail', 'Not just parked', 'Sail to 3 ports', s => (s.s.toy.used.ferry || 0) >= 3],
  ['show', 'One night only', 'Put on 3 demos', s => (s.s.toy.used.lab || 0) >= 3],
  ['radio', 'Anybody out there', 'Answer the radio 4 times', s => (s.s.toy.used.moon || 0) >= 4],
  ['end', 'Oopsularity', 'See an ending', () => Object.keys(box.ends).length > 0, 'halo'],
  ['ends', 'Every possible toast', 'See all six endings', () => Object.keys(box.ends).length >= 6],
];
// returns the magnets that are new
export function check(sim) { const n = MAGNETS.filter(m => !box.got[m[0]] && m[3](sim)); for (const m of n) box.got[m[0]] = Date.now(); if (n.length) keep(); return n; }
export const hats = () => MAGNETS.filter(m => m[4] && box.got[m[0]]).map(m => m[4]);

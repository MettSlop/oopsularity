// Somebody knocks. You choose, something happens.
// opts: say = button. yes = [what happens, effects]. With skill (Crumb tries) or p (plain luck) there is also a no.
// effects: cash (minutes of income), hype, users, xp, chart (points), skill, tape, broken, gift, nice, odd, then (comes back later)
// later: only turns up because an earlier visit asked for it with then.
import neighbours from './visits/neighbours.js';
import town from './visits/town.js';
import crew from './visits/crew.js';
export const VISITS = [...neighbours, ...town, ...crew];

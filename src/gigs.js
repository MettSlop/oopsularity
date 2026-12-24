// [client, request, when it works, when it does not, tier of place, skill it needs, what kind of message it is]. The clients write these themselves.
import early from './gigs/early.js';
import late from './gigs/late.js';
export const GIGS = [...early, ...late];

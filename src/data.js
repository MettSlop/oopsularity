// All numbers and catalogue text. Compute is measured in "thinks per second".
export const PLACES = {
  alley:   { name: 'Behind the bins', watts: 420,    ambient: 17, cost: 0,     blurb: 'Rent: none. Smell: some.' },
  laundry: { name: 'Laundromat, back room', watts: 5200, ambient: 26, cost: 2500, blurb: 'The heat was already here when we came.' },
  pool:    { name: 'Municipal pool (empty)', watts: 42000, ambient: 19, cost: 90000, blurb: 'No water. No lifeguard. No questions.' },
  lab:     { name: 'An actual lab', watts: 260000, ambient: 21, cost: 3000000, blurb: 'There is a lobby. There is a plant in the lobby.' },
  moon:    { name: 'The Moon', watts: 420000, ambient: -8, cost: 1500000000, blurb: 'Zoning laws do not mention it.' },
};
export const PLACE_ORDER = ['alley', 'laundry', 'pool', 'lab', 'moon'];

// k: compute | power | cool | comfy. at = stage index (1-based) that unlocks it.
export const ITEMS = {
  calc:     { k: 'compute', w: 1, d: 1, name: 'Number Pizza', desc: 'Calculators on a pizza box. Counts as a computer if nobody asks.', price: 40, t: 1, watts: 10, heat: 2, at: 1 },
  laptop:   { k: 'compute', w: 1, d: 1, name: 'Laptop Lasagne', desc: 'Several dead laptops that are alive together.', price: 130, t: 4, watts: 55, heat: 8, at: 2 },
  phones:   { k: 'compute', w: 1, d: 1, name: 'Phone Laundry', desc: 'Old phones on a drying rack. They still get texts.', price: 420, t: 11, watts: 90, heat: 9, at: 5 },
  consoles: { k: 'compute', w: 1, d: 1, name: 'Trolley of Consoles', desc: 'Found. Do not ask "found where".', price: 1100, t: 27, watts: 240, heat: 12, at: 6 },
  tower:    { k: 'compute', w: 1, d: 1, name: 'The Fast One', desc: 'It has a spoiler, so it is fast.', price: 3200, t: 70, watts: 600, heat: 16, at: 8 },
  shelf:    { k: 'compute', w: 1, d: 1, name: 'Bookshelf (Smart)', desc: 'Servers between the books. The books help, probably.', price: 9500, t: 180, watts: 1200, heat: 18, at: 10 },
  gpuwall:  { k: 'compute', w: 2, d: 1, name: 'Spicy Rectangles', desc: 'Everyone wants these. We hung ours up to dry.', price: 34000, t: 600, watts: 3000, heat: 26, at: 12 },
  fryer:    { k: 'compute', w: 2, d: 1, name: 'The Fryer', desc: 'Computers in hot oil. This is real science, apparently.', price: 120000, t: 1900, watts: 6500, heat: 9, at: 14 },
  rack:     { k: 'compute', w: 1, d: 1, name: 'A Normal Server', desc: 'Suspicious. Nothing taped to it at all.', price: 330000, t: 4600, watts: 10000, heat: 25, at: 16 },
  monolith: { k: 'compute', w: 2, d: 2, name: 'The Big Quiet', desc: 'It came with a sign. The sign says no.', price: 2200000, t: 26000, watts: 40000, heat: 40, at: 18 },
  brainjar: { k: 'compute', w: 2, d: 2, name: 'Jar', desc: 'It is not a brain. The seller was very clear about that.', price: 13000000, t: 125000, watts: 62000, heat: 32, at: 20 },

  strip:    { k: 'power', w: 1, d: 1, name: 'Plug Family', desc: 'More holes for plugs. Makes holes, not power.', price: 25, sockets: 6, at: 3 },
  hamster:  { k: 'power', w: 1, d: 1, name: 'Renewable (Hamster)', desc: 'His name is Kilowatt. He loves this.', price: 90, gen: 150, sockets: 4, at: 4 },
  potato:   { k: 'power', w: 1, d: 1, name: 'Potato Plant', desc: 'A power plant. It is potatoes.', price: 320, gen: 480, sockets: 4, at: 6 },
  genny:    { k: 'power', w: 1, d: 1, name: 'Loud Baby', desc: 'Petrol generator in a pram. People look in and leave.', price: 2600, gen: 3200, sockets: 5, heat: 8, at: 9 },
  grill:    { k: 'power', w: 1, d: 1, name: 'Döner Turbine', desc: 'It was already spinning. We just asked nicely.', price: 28000, gen: 17000, sockets: 5, heat: 20, at: 12 },
  warmrock: { k: 'power', w: 2, d: 2, name: 'Warm Rock', desc: 'It is warm. It has always been warm. Do not lick.', price: 900000, gen: 260000, sockets: 8, heat: 26, at: 17 },

  fan:      { k: 'cool', w: 1, d: 1, name: 'Fan (Of Us)', desc: 'Moves the heat over there.', price: 60, cool: 15, r: 1.6, watts: 15, at: 3 },
  freezer:  { k: 'cool', w: 2, d: 1, name: 'Open Freezer', desc: 'The peas are load-bearing.', price: 1400, cool: 24, r: 2.3, watts: 220, at: 7 },
  aircon:   { k: 'cool', w: 1, d: 1, name: 'Mobile Weather', desc: 'Window unit in a wheelbarrow. The window came too.', price: 12000, cool: 32, r: 2.6, watts: 700, at: 11 },
  snowman:  { k: 'cool', w: 1, d: 1, name: 'Gerald', desc: 'Makes snow. Is snow. We do not discuss it.', price: 150000, cool: 46, r: 3.1, watts: 2200, at: 15 },
  tower_cool:{ k: 'cool', w: 2, d: 2, name: 'Cloud Machine', desc: 'So THIS is the cloud everybody talks about.', price: 1600000, cool: 78, r: 4.2, watts: 9000, at: 18 },

  coffee:   { k: 'comfy', w: 1, d: 1, name: 'Bean Engine', desc: 'Everybody runs 20% faster. Nobody blinks.', price: 700, watts: 40, fx: 'speed', amt: .2, at: 7 },
  plant:    { k: 'comfy', w: 1, d: 1, name: 'Office Plant', desc: 'Less goes wrong near a plant. It is trying its best.', price: 220, watts: 2, fx: 'calm', amt: .08, at: 5 },
  router:   { k: 'comfy', w: 1, d: 1, name: 'More Internet', desc: 'With colander. Crumb learns 10% faster.', price: 850, watts: 12, fx: 'learn', amt: .1, at: 6 },
  board:    { k: 'comfy', w: 1, d: 1, name: 'Strategy', desc: 'Red string from "toaster" to "???" to "money". Hype sticks around longer.', price: 3000, watts: 0, fx: 'hype', amt: .25, at: 8 },
  beanbag:  { k: 'comfy', w: 1, d: 1, name: 'Culture', desc: 'One beanbag. Legally we are a tech company now. Gigs pay 5% more.', price: 9000, watts: 0, fx: 'pay', amt: .05, at: 10 },
  trophy:   { k: 'comfy', w: 1, d: 1, name: 'Award-Winning', desc: 'Best AI Company, Bowling, 1987. Gigs pay 10% more.', price: 180000, watts: 0, fx: 'pay', amt: .1, at: 15 },

  // Huge things: one of each, built in phases, switched on by hand, and they come along when you move.
  donut:    { k: 'mega', w: 4, d: 4, name: 'The Donut', desc: 'A fusion reactor. There is a small sun in the cake tin. It is fine. It is a tin.', price: 6e7, gen: 9e6, sockets: 14, heat: 20, at: 21, game: 'squeeze',
    phases: [['Slab and pipes', 0, 0], ['The cake tin', 6e7, 34], ['Fridge magnets (large)', 9e7, 42], ['Sprinkles and plasma', 1.2e8, 50]], does: 'Makes a stupid amount of electricity.' },
  maybe:    { k: 'mega', w: 3, d: 3, name: 'The Maybe Machine', desc: 'Every answer at once, as long as nobody looks. Thinks between hardly and hugely.', price: 1.8e8, t: 520000, watts: 1500000, heat: 6, at: 22, game: 'peek',
    phases: [['A cage and a curtain', 0, 0], ['The chandelier', 1.6e8, 36], ['Colder than the cold', 2.2e8, 44], ['The Eye', 2.7e8, 52]], does: 'Changes its mind every few seconds.' },
  flinger:  { k: 'mega', w: 3, d: 3, name: 'The Tray Flinger', desc: 'Throws baking trays at the sun. Some of them stay up there. That is called an orbit.', price: 6e8, at: 24, game: 'aim',
    phases: [['A very big table', 0, 0], ['The arm', 7e8, 38], ['A bucket of rocks', 8e8, 46], ['Trays, lots of', 9e8, 54]], does: 'Every tray in orbit adds 3% thinks, everywhere.' },
  hole:     { k: 'mega', w: 3, d: 3, name: 'The Small Hole', desc: 'A black hole, but little. Answers to Spot. It followed the pigeon home. It is always hungry.', price: 1.6e9, watts: 900000, at: 26, game: 'leash', cool: 70, r: 99,
    phases: [['A bed and a bowl', 0, 0], ['The cage', 1.8e9, 40], ['A second cage', 2.2e9, 48], ['The hole itself', 2.8e9, 58]], does: 'Eats all the heat in the room, bends +40% thinks out of nowhere, and pays full price for old junk. Feed it.' },
};
export const MAX_TRAYS = 48;
export const trayCost = n => Math.round(9e7 * Math.pow(1.09, n));
export const KINDS = { compute: 'Thinking', power: 'Zap', cool: 'Cold', comfy: 'Vibes', mega: 'Huge' };
export const MAX_COMFY = 3;          // copies of one comfy item that still help
export const CABLE = 6.6;            // metres
export const inflate = 1.13;

// Goals: [kind, target, text]
export const STAGES = [
  { place: 'alley', title: 'Raccoon, technically', note: 'The toaster said "hello". You said "hello". You are now in AI.', goals: [['powered', 1, 'Buy a Number Pizza and plug it into something']], cash: 40 },
  { place: 'alley', title: 'Toaster whisperer', note: 'It wants more numbers. You know where numbers are kept: other pizzas.', goals: [['tps', 3, 'Reach 3 thinks per second'], ['gigs', 1, 'Finish a gig for somebody']], cash: 60 },
  { place: 'alley', title: 'Freelancer (derogatory)', note: 'A stranger paid you. The stranger may be confused. Do it again.', goals: [['gigs', 3, 'Finish 3 gigs'], ['tps', 9, 'Reach 9 thinks per second']], cash: 90 },
  { place: 'alley', title: 'Prompt engineer', note: 'You asked it nicely and it got better. That is a job title.', goals: [['brain', 2, 'Survive a training run']], cash: 150 },
  { place: 'alley', title: 'Wrapper startup', note: 'You put a bow tie on the toaster. Your valuation doubled.', goals: [['earned', 1500, 'Earn $1.5K in total'], ['staff', 1, 'Hire the pigeon']], cash: 300 },
  { place: 'alley', title: 'Incorporated by accident', note: 'You signed something to get a free pen. Congratulations on the company.', goals: [['tps', 45, 'Reach 45 thinks per second'], ['brain', 3, 'Get Crumb to brain 3']], cash: 700 },
  { place: 'alley', title: 'Stealth mode', note: 'The kebab man found the cables. Time to be somewhere else.', goals: [['place', 'laundry', 'Move out: the laundromat has a back room']], cash: 1500 },
  { place: 'laundry', title: 'Pre-seed', note: 'Someone wants to give you money BEFORE there is anything. You did not know that was allowed.', goals: [['tps', 160, 'Reach 160 thinks per second'], ['pitches', 1, 'Answer the shark']], cash: 2500 },
  { place: 'laundry', title: 'Seed', note: 'You assumed it would be actual seeds. The pigeon is upset.', goals: [['staff', 2, 'Employ 2 animals'], ['brain', 4, 'Get Crumb to brain 4']], cash: 5000 },
  { place: 'laundry', title: 'Thought leader', note: 'You posted "hm". Eleven thousand people agreed.', goals: [['hype', 50, 'Reach 50 hype'], ['gigs', 22, 'Finish 22 gigs']], cash: 9000 },
  { place: 'laundry', title: 'Product-market fit?', note: 'Nobody knows what the product is. It fits.', goals: [['tps', 900, 'Reach 900 thinks per second'], ['brain', 5, 'Get Crumb to brain 5']], cash: 20000 },
  { place: 'laundry', title: 'The pivot', note: 'You turned around too fast and everyone clapped. We need more floor.', goals: [['place', 'pool', 'Move into the empty swimming pool']], cash: 40000 },
  { place: 'pool', title: 'Series A', note: 'There are more letters. Nobody will say how many.', goals: [['tps', 4000, 'Reach 4K thinks per second'], ['pitches', 3, 'Pitch 3 times in total']], cash: 90000 },
  { place: 'pool', title: 'AI safety company', note: 'You bought a second fire extinguisher. The press release wrote itself. Literally.', goals: [['incidents', 40, 'Deal with 40 problems in total'], ['brain', 6, 'Get Crumb to brain 6']], cash: 200000 },
  { place: 'pool', title: 'Unicorn', note: 'You asked where the horse was. The room laughed. You were serious.', goals: [['earned', 3000000, 'Earn $3M in total'], ['staff', 4, 'Employ all 4 animals']], cash: 400000 },
  { place: 'pool', title: 'Regulated', note: 'A person with a clipboard asked how it works. You asked them the same thing.', goals: [['tps', 24000, 'Reach 24K thinks per second'], ['brain', 7, 'Get Crumb to brain 7']], cash: 900000 },
  { place: 'pool', title: 'Outgrown the deep end', note: 'The fridge asked for "a lobby". You looked up what a lobby is.', goals: [['place', 'lab', 'Move into an actual lab']], cash: 1500000 },
  { place: 'lab', title: 'Frontier lab', note: 'This is the frontier. You had expected more cows.', goals: [['tps', 110000, 'Reach 110K thinks per second'], ['brain', 8, 'Get Crumb to brain 8']], cash: 4000000 },
  { place: 'lab', title: 'Too big to understand', note: 'You nodded in a meeting for four hours. They made you chairman of it.', goals: [['brain', 9, 'Get Crumb to brain 9'], ['pitches', 6, 'Pitch 6 times in total']], cash: 9000000 },
  { place: 'lab', title: 'State of the art', note: 'You asked which art. They think you are a genius.', goals: [['tps', 480000, 'Reach 480K thinks per second'], ['earned', 250000000, 'Earn $250M in total']], cash: 20000000 },
  { place: 'lab', title: 'Fusion, allegedly', note: 'You asked the electricity company for more. They laughed, then stopped, then hung up. Crumb has drawn a donut.', goals: [['mega', 'donut', 'Build The Donut and light it']], cash: 1.5e8 },
  { place: 'lab', title: 'Quantum leap of faith', note: 'It both works and does not. You feel seen.', goals: [['mega', 'maybe', 'Get The Maybe Machine going']], cash: 3e8 },
  { place: 'lab', title: 'Out of planet', note: 'Crumb did the maths on the electricity. Crumb pointed up.', goals: [['place', 'moon', 'Move to the Moon']], cash: 5e8 },
  { place: 'moon', title: 'A second sky', note: 'The Earth called. Something is twinkling and it is ours.', goals: [['trays', 10, 'Fling 10 trays into orbit']], cash: 1e9 },
  { place: 'moon', title: 'Nobody is driving', note: 'It is very quiet here. Crumb has started finishing your sentences, then starting them.', goals: [['tps', 6000000, 'Reach 6M thinks per second'], ['brain', 11, 'Get Crumb to brain 11']], cash: 3e9 },
  { place: 'moon', title: 'Something small and hungry', note: 'The pigeon came back with a friend. The friend has no edges.', goals: [['mega', 'hole', 'Give The Small Hole a home']], cash: 5e9 },
  { place: 'moon', title: 'The last training run', note: 'There is one knob left and it is not labelled either.', goals: [['brain', 12, 'Do the last training run']], cash: 0 },
];

// thinks needed to be ready for the next training run, index = current brain
export const XP = [0, 160, 2200, 9000, 42000, 200000, 900000, 4.2e6, 1.7e7, 6.5e7, 2.4e8, 6e8, Infinity];
export const rate = brain => .55 * Math.pow(1.24, brain - 1);
export const crumbForm = (place, stage) => place === 'alley' ? (stage >= 4 ? 2 : 1) : ({ laundry: 3, pool: 4, lab: 5, moon: 6 })[place];

export const STAFF = {
  pigeon:   { name: 'Pigeon', role: 'Intern', price: 350, at: 5, does: 'Picks up gigs for you. Has terrible taste in gigs.', quit: 'coo.' },
  capybara: { name: 'Capybara', role: 'Sysadmin', price: 6000, at: 8, does: 'Walks to broken machines and repairs them properly. Will not be rushed.', quit: '...' },
  goose:    { name: 'Goose', role: 'Head of Security', price: 160000, at: 13, does: 'Puts out fires, resets power and chases visitors. Honks.', quit: 'HONK' },
  possum:   { name: 'Possum', role: 'PR', price: 450000, at: 14, does: 'Talks to upset people. Hype drops half as fast. Dies professionally when there is a fire.', quit: 'I was never here' },
};
export const staffUp = (id, lvl) => Math.round(STAFF[id].price * Math.pow(3.2, lvl));

// tone: nice or odd. Counted at the end.
export const TRAITS = {
  confident: { name: 'Got confident', say: 'It is not righter. It is louder.', fx: 'Gigs pay +25%', tone: 'odd', icon: 'coin' },
  hum:       { name: 'Hums now', say: 'A low note. The fans seem to like it.', fx: 'Machines run 18% cooler', tone: 'nice', icon: 'cold' },
  invoice:   { name: 'Speaks fluent invoice', say: 'It billed me for asking.', fx: 'Background slop earns +60%', tone: 'odd', icon: 'coin' },
  polite:    { name: 'Chews with its mouth closed', say: 'It eats the electricity more politely.', fx: 'Machines need 20% less power', tone: 'nice', icon: 'zap' },
  selfcode:  { name: 'Fixes itself at night', say: 'I found the wrench in a different place.', fx: '+18% thinks, but things break more', tone: 'odd', icon: 'think' },
  manual:    { name: 'Read the manual', say: 'There was a manual??', fx: 'Proper repairs twice as fast', tone: 'nice', icon: 'fix' },
  internet:  { name: 'Found more internet', say: 'It was behind the first internet.', fx: 'Learns 25% faster', tone: 'odd', icon: 'learn' },
  friend:    { name: 'Made a friend', say: 'Another toaster. In Portugal.', fx: '+1 gig at a time', tone: 'nice', icon: 'gig' },
  pigeons:   { name: 'Talks to the staff', say: 'I do not know what it says. They work now.', fx: 'Staff are 40% faster', tone: 'nice', icon: 'team' },
  fear:      { name: 'Smells fear', say: 'It told me what the shark is scared of.', fx: 'Investors give +50%', tone: 'odd', icon: 'coin' },
  please:    { name: 'Says please', say: 'And it means it, I think?', fx: 'Hype falls half as fast', tone: 'nice', icon: 'hype' },
  calm:      { name: 'Learned to breathe', say: 'It has no lungs. Still helped.', fx: '30% fewer problems', tone: 'nice', icon: 'fix' },
  predict:   { name: 'Knows what I will say', say: 'I hate that. (It knew.)', fx: 'Harder gigs succeed more often', tone: 'odd', icon: 'gig' },
  tapelove:  { name: 'Respects the tape', say: 'It asked for a roll of its own.', fx: 'Tape causes half the trouble', tone: 'odd', icon: 'tape' },
};

export const INCIDENTS = {
  broken:   { name: 'It stopped', prop: 7, tape: 1.1, who: 'capybara' },
  fire:     { name: 'It is on fire', prop: 3, who: 'goose', verb: 'Put it out' },
  tripped:  { name: 'Power went pop', prop: 2.4, who: 'goose', verb: 'Flip the thing' },
  chewed:   { name: 'Something ate the cable', prop: 4, tape: .9, who: 'capybara' },
  tantrum:  { name: 'Crumb is upset', prop: 2.5, who: 'possum', verb: 'Go talk to it' },
  hungry:   { name: 'It is hungry', prop: 2.6, who: 'possum', verb: 'Feed it' },
  spot:     { name: 'A situation', prop: 4.5, tape: 1.4, who: 'goose' },
};
export const SPOTS = {
  alley:   [['A leak from above', 'puddle'], ['Bin juice', 'goo'], ['A second, worse raccoon', 'dust']],
  laundry: [['Foam. So much foam', 'foam'], ['A sock is blocking the internet', 'dust'], ['Warm puddle', 'puddle']],
  pool:    [['The water is back on', 'puddle'], ['A chlorine cloud', 'goo'], ['Someone wants to swim', 'dust']],
  lab:     [['A journalist', 'dust'], ['Cold brew spill', 'goo'], ['A visiting minister', 'dust']],
  moon:    [['Moon dust in the moon stuff', 'dust'], ['A small meteor', 'dust'], ['Air is getting out', 'foam']],
};

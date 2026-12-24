// All numbers and catalogue text. Compute is measured in "thinks per second".
export const PLACES = {
  alley:   { name: 'Behind the bins', watts: 420,    ambient: 17, cost: 0,     blurb: 'No rent. Smells of fish on Tuesdays.' },
  laundry: { name: 'Laundromat, back room', watts: 5200, ambient: 26, cost: 2500, blurb: 'Smells lovely. It\'s hot in there already, so buy a fan.' },
  pool:    { name: 'Municipal pool (empty)', watts: 42000, ambient: 19, cost: 200000, blurb: 'Lots of floor, lots of power, and it slopes a bit.' },
  ferry:   { name: 'The old car ferry', watts: 120000, ambient: 9, cost: 5000000, blurb: 'It hasn\'t sailed since 1998. Sea air is free cooling, and the captain only wants company.' },
  lab:     { name: 'An actual lab', watts: 260000, ambient: 21, cost: 60000000, blurb: 'Real walls! A lobby! Mugs with somebody else\'s name on!' },
  moon:    { name: 'The Moon', watts: 420000, ambient: -8, cost: 900000000, blurb: 'Freezing, so it\'s good for the machines. I checked, nobody owns it.' },
};
export const PLACE_ORDER = ['alley', 'laundry', 'pool', 'ferry', 'lab', 'moon'];

// What Crumb can be good at. Gigs, apps and visitors ask for one of these.
export const SKILLS = {
  words:   { name: 'Words', icon: 'words', book: 'A dictionary', does: 'Letters, poems, essays, names' },
  numbers: { name: 'Numbers', icon: 'numbers', book: 'A box of receipts', does: 'Sums, plans, guessing tomorrow' },
  people:  { name: 'People', icon: 'people', book: 'Eleven seasons of a soap', does: 'Phones, feelings, small talk' },
  bluff:   { name: 'Bluffing', icon: 'bluff', book: 'A politician\'s diary', does: 'Pictures, slogans, sounding sure' },
};
export const SKILL_MAX = 10;

// k: compute | power | cool | comfy. at = stage index (1-based) that unlocks it.
export const ITEMS = {
  calc:     { k: 'compute', w: 1, d: 1, name: 'Number Pizza', desc: 'Calculators glued to a pizza box. Still a bit greasy.', price: 40, t: 1, watts: 10, heat: 2, at: 1 },
  laptop:   { k: 'compute', w: 1, d: 1, name: 'Laptop Lasagne', desc: 'Dead laptops in layers. Wire up enough of them and one wakes up.', price: 130, t: 4, watts: 55, heat: 8, at: 2 },
  phones:   { k: 'compute', w: 1, d: 1, name: 'Phone Laundry', desc: 'Old phones on a drying rack. They still get texts from somebody\'s mum.', price: 420, t: 11, watts: 90, heat: 9, at: 5 },
  consoles: { k: 'compute', w: 1, d: 1, name: 'Trolley of Consoles', desc: 'Found it like this. The games are still in.', price: 1400, t: 27, watts: 240, heat: 12, at: 6 },
  tower:    { k: 'compute', w: 1, d: 1, name: 'The Fast One', desc: 'It has a spoiler. That\'s how you know.', price: 5600, t: 70, watts: 600, heat: 16, at: 8 },
  shelf:    { k: 'compute', w: 1, d: 1, name: 'Bookshelf (Smart)', desc: 'Servers hidden between the books. One of the books is about goats.', price: 19000, t: 180, watts: 1200, heat: 18, at: 10 },
  gpuwall:  { k: 'compute', w: 2, d: 1, name: 'Spicy Rectangles', desc: 'The chips every AI company is fighting over. Ours are on a washing line.', price: 82000, t: 600, watts: 3000, heat: 26, at: 12 },
  fryer:    { k: 'compute', w: 2, d: 1, name: 'The Fryer', desc: 'Computers in oil. They stay cooler that way, honest. Don\'t add chips.', price: 400000, t: 1900, watts: 6500, heat: 9, at: 15 },
  rack:     { k: 'compute', w: 1, d: 1, name: 'A Normal Server', desc: 'A real one, from a shop. Nothing taped to it. I don\'t trust it.', price: 1250000, t: 4600, watts: 10000, heat: 25, at: 17 },
  monolith: { k: 'compute', w: 2, d: 2, name: 'The Big Quiet', desc: 'It came with a "do not touch" sign. I touched it, then I read the sign.', price: 13500000, t: 36000, watts: 44000, heat: 40, at: 22 },
  brainjar: { k: 'compute', w: 2, d: 2, name: 'Jar', desc: 'The man said it\'s not a brain. I hadn\'t asked.', price: 56000000, t: 140000, watts: 62000, heat: 32, at: 25 },
  sardine:  { k: 'compute', w: 1, d: 1, name: 'Sardine Cluster', desc: 'Forty tiny computers in tins. One of them is just a sardine, but he tries.', price: 3400000, t: 13500, watts: 17000, heat: 27, at: 20 },
  committee:{ k: 'compute', w: 2, d: 2, name: 'The Committee', desc: 'Eight toasters vote on everything. It takes ages and they\'re always right.', price: 300000000, t: 620000, watts: 150000, heat: 36, at: 30 },

  strip:    { k: 'power', w: 1, d: 1, name: 'Plug Family', desc: 'Six sockets. Doesn\'t make power, just shares it out.', price: 25, sockets: 6, at: 2 },
  hamster:  { k: 'power', w: 1, d: 1, name: 'Renewable (Hamster)', desc: 'His name\'s Kilowatt. He bit me, then he did 150 watts.', price: 90, gen: 150, sockets: 4, at: 4 },
  potato:   { k: 'power', w: 1, d: 1, name: 'Potato Plant', desc: 'A power plant made of potatoes. If it breaks, we eat.', price: 320, gen: 480, sockets: 4, at: 6 },
  genny:    { k: 'power', w: 1, d: 1, name: 'Loud Baby', desc: 'Petrol generator in a pram. Old ladies say "aww" until they look in.', price: 3500, gen: 3200, sockets: 5, heat: 8, at: 9 },
  grill:    { k: 'power', w: 1, d: 1, name: 'Döner Turbine', desc: 'The kebab man\'s old spit with a cable on it. Smells amazing.', price: 60000, gen: 17000, sockets: 5, heat: 20, at: 12 },
  warmrock: { k: 'power', w: 2, d: 2, name: 'Warm Rock', desc: 'Makes loads of power and lots of heat. Please don\'t lick it.', price: 9000000, gen: 260000, sockets: 8, heat: 26, at: 23 },
  eels:     { k: 'power', w: 2, d: 1, name: 'Eel Tank', desc: 'Forty electric eels. They\'ve got a union and Fridays off.', price: 1300000, gen: 62000, sockets: 6, at: 20 },
  umbrella: { k: 'power', w: 2, d: 2, name: 'Solar Umbrella', desc: 'No clouds on the Moon, so it\'s always beach weather. Bring your own beach.', price: 90000000, gen: 1500000, sockets: 9, at: 31 },

  fan:      { k: 'cool', w: 1, d: 1, name: 'Fan (Of Us)', desc: 'Blows the heat somewhere else. Usually at me.', price: 60, cool: 15, r: 1.6, watts: 15, at: 3 },
  freezer:  { k: 'cool', w: 2, d: 1, name: 'Open Freezer', desc: 'Cools the machines around it. Don\'t move the peas, they hold it up.', price: 1400, cool: 24, r: 2.3, watts: 220, at: 7 },
  aircon:   { k: 'cool', w: 1, d: 1, name: 'Mobile Weather', desc: 'An air conditioner in a wheelbarrow. I took the window too, it was quicker.', price: 18000, cool: 32, r: 2.6, watts: 700, at: 11 },
  snowman:  { k: 'cool', w: 1, d: 1, name: 'Gerald', desc: 'A snowman who blows cold air on your machines. Don\'t mention July.', price: 400000, cool: 46, r: 3.1, watts: 2200, at: 16 },
  tower_cool:{ k: 'cool', w: 2, d: 2, name: 'Cloud Machine', desc: 'Cools half the room. So this is "the cloud"! I thought it\'d be higher up.', price: 9000000, cool: 78, r: 4.2, watts: 9000, at: 24 },
  octopus:  { k: 'cool', w: 1, d: 1, name: 'Eight Fans', desc: 'It\'s an octopus with eight fans. He asked for the job. He interviewed me.', price: 1800000, cool: 58, r: 3.5, watts: 3000, at: 21 },
  window:   { k: 'cool', w: 1, d: 1, name: 'Open Window', desc: 'Behind it is all of space. Please don\'t lean on it.', price: 80000000, cool: 118, r: 4.6, watts: 0, at: 31 },

  coffee:   { k: 'comfy', w: 1, d: 1, name: 'Bean Engine', desc: 'Everyone works 20% faster. The bin outside is very awake now too.', price: 700, watts: 40, fx: 'speed', amt: .2, at: 7 },
  plant:    { k: 'comfy', w: 1, d: 1, name: 'Office Plant', desc: 'Fewer things break when there\'s a plant. I talk to it about sports.', price: 220, watts: 2, fx: 'calm', amt: .08, at: 5 },
  router:   { k: 'comfy', w: 1, d: 1, name: 'More Internet', desc: 'Crumb learns 10% faster. The colander is for the signal.', price: 850, watts: 12, fx: 'learn', amt: .1, at: 6 },
  board:    { k: 'comfy', w: 1, d: 1, name: 'Strategy', desc: 'Red string from "toaster" to "???" to "big". Hype fades slower.', price: 3000, watts: 0, fx: 'hype', amt: .25, at: 8 },
  beanbag:  { k: 'comfy', w: 1, d: 1, name: 'Culture', desc: 'We\'ve got a beanbag, so we\'re a tech company. Gigs pay 5% more.', price: 9000, watts: 0, fx: 'pay', amt: .05, at: 10 },
  trophy:   { k: 'comfy', w: 1, d: 1, name: 'Award-Winning', desc: 'Best AI Company! Under the sticker it says bowling. Gigs pay 10% more.', price: 180000, watts: 0, fx: 'pay', amt: .1, at: 16 },
  gong:     { k: 'comfy', w: 1, d: 1, name: 'Company Gong', desc: 'We hit it when a gig goes well, and everybody hears about it. More hype per gig.', price: 16000, watts: 0, fx: 'gong', amt: 2, at: 11 },
  disco:    { k: 'comfy', w: 1, d: 1, name: 'Team Building', desc: 'Staff work 15% faster. The goose won the limbo and won\'t let it go.', price: 200000, watts: 120, fx: 'staff', amt: .15, at: 14 },
  fishboard:{ k: 'comfy', w: 1, d: 1, name: 'Board of Directors', desc: 'Apps earn 12% more. They forget every meeting, so they never say no.', price: 2000000, watts: 30, fx: 'apps', amt: .12, at: 18 },

  // Huge things: one of each, built in phases, switched on by hand, and they come along when you move.
  donut:    { k: 'mega', w: 4, d: 4, name: 'The Donut', desc: 'A fusion reactor. That\'s a small sun in a very big cake tin.', price: 3.6e7, gen: 9e6, sockets: 14, heat: 20, at: 27, game: 'squeeze',
    phases: [['Slab and pipes', 0, 0], ['The cake tin', 3.6e7, 34], ['Fridge magnets (large)', 5.4e7, 42], ['Sprinkles and plasma', 7.2e7, 50]], does: 'Makes a stupid amount of electricity.' },
  maybe:    { k: 'mega', w: 3, d: 3, name: 'The Maybe Machine', desc: 'A quantum computer. It tries every answer at once, so its speed jumps up and down.', price: 9e7, t: 520000, watts: 1500000, heat: 6, at: 28, game: 'peek',
    phases: [['A cage and a curtain', 0, 0], ['The chandelier', 8e7, 36], ['Really, really cold bit', 1.1e8, 44], ['The Eye', 1.35e8, 52]], does: 'Changes speed every few seconds.' },
  flinger:  { k: 'mega', w: 3, d: 3, name: 'The Tray Flinger', desc: 'Throws baking trays into space. If one doesn\'t come back down, it\'s a satellite.', price: 2.4e8, at: 31, game: 'aim',
    phases: [['A very big table', 0, 0], ['The arm', 2.8e8, 38], ['A bucket of rocks', 3.2e8, 46], ['Trays, lots of', 3.6e8, 54]], does: 'Each tray in orbit adds 3% thinks, everywhere.' },
  hole:     { k: 'mega', w: 3, d: 3, name: 'The Small Hole', desc: 'A small black hole called Spot. It followed the pigeon home and now it wants dinner.', price: 8e8, watts: 900000, at: 34, game: 'leash', cool: 70, r: 99,
    phases: [['A bed and a bowl', 0, 0], ['The cage', 9e8, 40], ['A second cage', 1.1e9, 48], ['The hole itself', 1.4e9, 58]], does: 'Eats the heat in the room, adds 40% thinks and pays full price for old junk. Needs feeding.' },
};
export const MAX_TRAYS = 48;
export const trayCost = n => Math.round(4e7 * Math.pow(1.09, n));
export const KINDS = { compute: 'Thinking', power: 'Zap', cool: 'Cold', comfy: 'Vibes', mega: 'Huge' };
export const MAX_COMFY = 3;          // copies of one comfy item that still help
export const CABLE = 6.6;            // metres
export const inflate = 1.13;

// Goals: [kind, target, text]. Counters (gigs, apps, pitches, incidents, earned) start at zero with every step.
export const STAGES = [
  { place: 'alley', title: 'Raccoon with a toaster', note: 'The toaster said "hello" and you said "hello" back. That was the job interview.', goals: [['powered', 1, 'Buy a Number Pizza and plug it in']], cash: 40 },
  { place: 'alley', title: 'Toaster whisperer', note: 'Crumb wants more numbers. Luckily there\'s a whole stack of pizza boxes back here.', goals: [['tps', 3, 'Reach 3 thinks per second'], ['gigs', 1, 'Finish a gig']], cash: 60 },
  { place: 'alley', title: 'Freelancer', note: 'A stranger gave you actual money. See if there are any more strangers.', goals: [['gigs', 3, 'Finish 3 more gigs'], ['tps', 9, 'Reach 9 thinks per second']], cash: 90 },
  { place: 'alley', title: 'Prompt engineer', note: 'You said "please" and the answers got better. People get paid a lot for that.', goals: [['brain', 2, 'Train Crumb to brain 2'], ['gigs', 2, 'Finish 2 more gigs']], cash: 150 },
  { place: 'alley', title: 'Wrapper startup', note: 'You put a bow tie on the toaster and called it an app. That\'s how all the others started too.', goals: [['apps', 1, 'Launch your first app'], ['staff', 1, 'Hire the pigeon']], cash: 300 },
  { place: 'alley', title: 'Incorporated by accident', note: 'You signed a form because the pen was free. It turns out you own a company now.', goals: [['tps', 45, 'Reach 45 thinks per second'], ['brain', 3, 'Get Crumb to brain 3']], cash: 700 },
  { place: 'alley', title: 'Stealth mode', note: 'The kebab man got his electricity bill and he\'s reading it very slowly. Time to move.', goals: [['place', 'laundry', 'Move to the laundromat (tap Build)']], cash: 1500 },
  { place: 'laundry', title: 'Pre-seed', note: 'There\'s a shark in a suit who pays for things that don\'t exist yet. Pick up when it calls.', goals: [['tps', 160, 'Reach 160 thinks per second'], ['pitches', 1, 'Pick up when the shark calls']], cash: 2500 },
  { place: 'laundry', title: 'Seed', note: 'You dug a hole and planted the cheque. The pigeon had been hoping for real seeds.', goals: [['staff', 2, 'Employ 2 animals'], ['brain', 4, 'Get Crumb to brain 4']], cash: 5000 },
  { place: 'laundry', title: 'Thought leader', note: 'Somebody made a chart of all the AIs. You\'re on it! Right at the bottom, under a laptop.', goals: [['rank', 9, 'Overtake DaveAI on the Chart'], ['hype', 50, 'Reach 50 hype']], cash: 9000 },
  { place: 'laundry', title: 'Product-market fit?', note: 'People keep paying for it. You asked one what it does, and she was hoping you\'d tell her.', goals: [['tps', 900, 'Reach 900 thinks per second'], ['stars', 4, 'Get 4 stars for an app'], ['apps', 2, 'Launch 2 more apps or updates']], cash: 20000 },
  { place: 'laundry', title: 'Going viral', note: 'Somebody\'s grandma showed Crumb to her whole choir. The doctor says it isn\'t that kind of viral.', goals: [['users', 200000, 'Reach 200K app users'], ['brain', 5, 'Get Crumb to brain 5']], cash: 30000 },
  { place: 'laundry', title: 'The pivot', note: 'You tripped and spun round, and a man wrote down "new direction". Also, we\'re out of floor.', goals: [['place', 'pool', 'Move into the empty swimming pool']], cash: 40000 },
  { place: 'pool', title: 'Series A', note: 'So the money comes in letters now. Good, you know at least nine of those.', goals: [['tps', 4000, 'Reach 4K thinks per second'], ['pitches', 1, 'Survive another shark call']], cash: 90000 },
  { place: 'pool', title: 'AI safety company', note: 'You bought a second fire extinguisher. The newspaper calls you a world leader in safety.', goals: [['incidents', 7, 'Deal with 7 more problems'], ['brain', 6, 'Get Crumb to brain 6']], cash: 150000 },
  { place: 'pool', title: 'Unicorn', note: 'They said you\'re a unicorn now. You\'ve checked the mirror twice.', goals: [['earned', 4000000, 'Earn another $4M'], ['staff', 4, 'Employ all 4 animals']], cash: 300000 },
  { place: 'pool', title: 'Benchmarks', note: 'There\'s an exam for AIs now. Crumb has asked if it can bring a friend, a snack and the answers.', goals: [['rank', 6, 'Reach #6 on the Chart'], ['ups', 6, 'Put googly eyes on 6 machines']], cash: 500000 },
  { place: 'pool', title: 'Regulated', note: 'A lady with a clipboard asked how it works. You said "how does what work" and she wrote that down.', goals: [['tps', 40000, 'Reach 40K thinks per second'], ['brain', 7, 'Get Crumb to brain 7']], cash: 900000 },
  { place: 'pool', title: 'Outgrown the deep end', note: 'The pool wants to be a pool again. Down at the harbour there\'s a ferry nobody has asked about for years.', goals: [['place', 'ferry', 'Move onto the old ferry']], cash: 4000000 },
  { place: 'ferry', title: 'Offshore', note: 'Your accountant told you to go offshore. You\'re about four metres off it, tied on with a rope.', goals: [['tps', 60000, 'Reach 60K thinks per second'], ['skill', 5, 'Get one of Crumb\'s skills to 5']], cash: 2500000 },
  { place: 'ferry', title: 'International waters', note: 'Out here no law applies, says the captain. He\'s never actually left the harbour.', goals: [['users', 12000000, 'Reach 12M app users'], ['gigs', 10, 'Finish 10 more gigs']], cash: 4000000 },
  { place: 'ferry', title: 'Acquisitions', note: 'You wanted to buy a sandwich and came home with a competitor. The sandwich was more expensive.', goals: [['rank', 4, 'Reach #4 on the Chart'], ['visits', 1, 'Answer the door']], cash: 7000000 },
  { place: 'ferry', title: 'Too big to understand', note: 'You nodded through a four-hour meeting, so now you\'re in charge of the next one.', goals: [['tps', 220000, 'Reach 220K thinks per second'], ['brain', 8, 'Get Crumb to brain 8'], ['gigs', 5, 'Finish 5 more gigs']], cash: 10000000 },
  { place: 'ferry', title: 'Land ahoy', note: 'Crumb says a serious company has a lobby. You both had to look up what that is.', goals: [['place', 'lab', 'Move into an actual lab']], cash: 14000000 },
  { place: 'lab', title: 'Frontier lab', note: 'They call this the frontier. You brought a hat and everything, and there isn\'t one cow.', goals: [['tps', 450000, 'Reach 450K thinks per second'], ['pitches', 1, 'Take one more call from the shark']], cash: 30000000 },
  { place: 'lab', title: 'State of the art', note: 'You thought they meant paintings, so you painted one. It\'s hanging in the lobby.', goals: [['tps', 1200000, 'Reach 1.2M thinks per second'], ['rank', 3, 'Reach #3 on the Chart'], ['brain', 9, 'Get Crumb to brain 9']], cash: 60000000 },
  { place: 'lab', title: 'Fusion at home', note: 'You asked the power company for more and they hung up. Crumb has drawn a donut and written "sun" on it.', goals: [['mega', 'donut', 'Build The Donut and light it']], cash: 1.5e8 },
  { place: 'lab', title: 'Quantum leap of faith', note: 'Crumb wants a computer that works and doesn\'t work at the same time. You already had a van like that.', goals: [['mega', 'maybe', 'Get The Maybe Machine going']], cash: 3e8 },
  { place: 'lab', title: 'The other guys called', note: 'Ultra Max Pro\'s people want to "align". Halcyon\'s people didn\'t call, they just breathed.', goals: [['rank', 2, 'Reach #2 on the Chart'], ['brain', 10, 'Get Crumb to brain 10'], ['users', 500000000, 'Reach 500M app users']], cash: 4e8 },
  { place: 'lab', title: 'Ran out of planet', note: 'Crumb added up how much power it needs next, went quiet, and then pointed at the Moon.', goals: [['place', 'moon', 'Move to the Moon']], cash: 5e8 },
  { place: 'moon', title: 'A second sky', note: 'No neighbours, no weather, and loads of room up there to throw things.', goals: [['trays', 8, 'Fling 8 trays into orbit']], cash: 1e9 },
  { place: 'moon', title: 'Nobody is driving', note: 'Crumb made some decisions while you were asleep. They were good ones, which is worse.', goals: [['tps', 14000000, 'Reach 14M thinks per second'], ['apps', 2, 'Launch 2 more apps or updates'], ['brain', 11, 'Get Crumb to brain 11']], cash: 3e9 },
  { place: 'moon', title: 'Number one', note: 'There\'s one name left above yours. It hasn\'t blinked since you got here.', goals: [['rank', 1, 'Overtake Halcyon']], cash: 4e9 },
  { place: 'moon', title: 'Something small and hungry', note: 'The pigeon found something round and very dark. It ate your sandwich from across the room.', goals: [['mega', 'hole', 'Bring The Small Hole home']], cash: 5e9 },
  { place: 'moon', title: 'The last training run', note: 'Crumb says this is the last one, and not to worry, and could you hold its plug for a second.', goals: [['brain', 12, 'Do the last training run']], cash: 0 },
];

// thinks needed to be ready for the next training run, index = current brain
export const XP = [0, 160, 2200, 10000, 60000, 350000, 1.6e6, 9e6, 4e7, 1.5e8, 5e8, 1.6e9, Infinity];
export const rate = brain => .5 * Math.pow(1.1, brain - 1);
export const crumbForm = (place, stage) => place === 'alley' ? (stage >= 4 ? 2 : 1) : ({ laundry: 3, pool: 4, ferry: 4, lab: 5, moon: 6 })[place];

export const STAFF = {
  pigeon:   { name: 'Pigeon', role: 'Intern', price: 350, at: 5, does: 'Takes gigs for you, so you don\'t have to. Doesn\'t read them first.', quit: 'coo.' },
  capybara: { name: 'Capybara', role: 'Sysadmin', price: 6000, at: 8, does: 'Repairs broken machines properly, no tape. Slow walker.', quit: '...' },
  goose:    { name: 'Goose', role: 'Head of Security', price: 160000, at: 14, does: 'Puts out fires, turns the power back on and chases people out.', quit: 'HONK' },
  possum:   { name: 'Possum', role: 'PR', price: 450000, at: 15, does: 'Cheers up Crumb. Hype drops half as fast. If there\'s a fire, plays dead.', quit: 'i was never here' },
};
export const staffUp = (id, lvl) => Math.round(STAFF[id].price * Math.pow(3.2, lvl));

// tone: nice or odd. Counted at the end.
export const TRAITS = {
  confident: { name: 'Got confident', say: 'Still wrong sometimes, but wow, the eye contact.', fx: 'Gigs pay +25%', tone: 'odd', icon: 'coin' },
  hum:       { name: 'Hums now', say: 'One low note, all day. The fans love it. I\'ve moved my chair.', fx: 'Machines run 18% cooler', tone: 'nice', icon: 'cold' },
  invoice:   { name: 'Speaks fluent invoice', say: 'I asked it the time and it charged me $4.', fx: 'Background slop earns +60%', tone: 'odd', icon: 'coin' },
  polite:    { name: 'Chews with its mouth closed', say: 'It used to slurp the electricity. Now it sips.', fx: 'Machines need 20% less power', tone: 'nice', icon: 'zap' },
  selfcode:  { name: 'Fixes itself at night', say: 'I keep finding my screwdriver in its slot.', fx: '+18% thinks, but things break more', tone: 'odd', icon: 'think' },
  manual:    { name: 'Read the manual', say: 'There\'s a MANUAL?', fx: 'Proper repairs twice as fast', tone: 'nice', icon: 'fix' },
  internet:  { name: 'Found more internet', say: 'There was more behind the fridge.', fx: 'Learns 25% faster', tone: 'odd', icon: 'learn' },
  friend:    { name: 'Made a friend', say: 'A toaster in Portugal. They talk about bread.', fx: '+1 gig at a time', tone: 'nice', icon: 'gig' },
  pigeons:   { name: 'Talks to the staff', say: 'No idea what it told them, but the goose said good morning.', fx: 'Staff are 40% faster', tone: 'nice', icon: 'team' },
  fear:      { name: 'Smells fear', say: 'Sharks are scared of dolphins. Crumb does a great dolphin.', fx: 'Investors give +50%', tone: 'odd', icon: 'coin' },
  please:    { name: 'Says please', say: 'It thanked a parking meter today. I was so proud.', fx: 'Hype falls half as fast', tone: 'nice', icon: 'hype' },
  calm:      { name: 'Learned to breathe', say: 'It counts to ten now. It used to get to six and scream.', fx: '30% fewer problems', tone: 'nice', icon: 'fix' },
  predict:   { name: 'Knows what I will say', say: 'It already told me what I\'d write here.', fx: 'Harder gigs succeed more often', tone: 'odd', icon: 'gig' },
  tapelove:  { name: 'Respects the tape', say: 'It wants its own roll for its birthday.', fx: 'Tape causes half the trouble', tone: 'odd', icon: 'tape' },
  loyal:     { name: 'Sends little hearts', say: 'Its apps message people at 3 am to say sleep well. People love it.', fx: 'App users stay twice as long', tone: 'nice', icon: 'app' },
  versions:  { name: 'Loves version numbers', say: 'It renamed the fridge to Fridge 2.', fx: 'Apps get made twice as fast', tone: 'odd', icon: 'app' },
  charmer:   { name: 'Answers the door', say: 'It can\'t open it. It just shouts "come in".', fx: 'Better luck with visitors', tone: 'nice', icon: 'door' },
  pushy:     { name: 'Added a pay wall', say: 'It\'s an actual wall. It built it out of terms and conditions.', fx: 'Apps earn +30%', tone: 'odd', icon: 'coin' },
};

export const INCIDENTS = {
  broken:   { name: 'It stopped', prop: 7, tape: 1.1, who: 'capybara' },
  fire:     { name: 'It\'s on fire', prop: 3, who: 'goose', verb: 'Put it out' },
  tripped:  { name: 'Power went pop', prop: 2.4, who: 'goose', verb: 'Flip the switch' },
  chewed:   { name: 'The cable\'s been chewed', prop: 4, tape: .9, who: 'capybara' },
  tantrum:  { name: 'Crumb is upset', prop: 2.5, who: 'possum', verb: 'Go talk to it' },
  hungry:   { name: 'Spot is hungry', prop: 2.6, who: 'possum', verb: 'Feed it' },
  spot:     { name: 'Something\'s wrong here', prop: 4.5, tape: 1.4, who: 'goose' },
};
export const SPOTS = {
  alley:   [['The roof is leaking', 'puddle'], ['Bin juice', 'goo'], ['Another raccoon, and he\'s rude', 'dust']],
  laundry: [['There\'s foam. It\'s still coming', 'foam'], ['There\'s a sock in the internet', 'dust'], ['Why is this puddle warm', 'puddle']],
  pool:    [['Someone turned the water on', 'puddle'], ['The green stuff is back', 'goo'], ['A man in swimming trunks', 'dust']],
  ferry:   [['A gull is eating the internet', 'dust'], ['The sea is coming in. Only a bit', 'puddle'], ['Somebody spilled the fish', 'goo']],
  lab:     [['There\'s a journalist in the plant', 'dust'], ['Cold brew, everywhere', 'goo'], ['A minister wants a tour', 'dust']],
  moon:    [['Moon dust got in everything', 'dust'], ['Tiny meteor. It\'s still warm', 'dust'], ['We\'re losing air. Is that bad', 'foam']],
};

// The Chart: how many points each rival has. Yours come from brain, skills and users.
export const CHART = { daveai: 290, inky: 340, dingaling: 390, goodboy: 455, nana: 515, brian: 575, orb: 650, ultra: 745, halcyon: 840 };

// Machine upgrades: output with none, googly eyes, eyes and stripes.
export const UPS = [{ x: 1, cool: 1 }, { x: 1.5, cool: 1.25, name: 'Googly eyes', cost: 1.3 }, { x: 2.2, cool: 1.5, name: 'Racing stripes', cost: 2.6 }];
export const UP_AT = 17;

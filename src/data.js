// All numbers and catalogue text. Compute is measured in "thinks per second".
export const PLACES = {
  alley:   { name: 'Behind the bins', watts: 420,    ambient: 17, cost: 0,     blurb: 'FREE to a good home. Bring your own roof. Smells of fish on Tuesdays.' },
  laundry: { name: 'Laundromat, back room', watts: 5200, ambient: 26, cost: 17000, blurb: 'Cosy back rm, 9 dryers. V. HOT in there, so bring a fan. Smells of flowers. No pets. OK, one raccoon.' },
  pool:    { name: 'Lot 14: one dry pool', watts: 42000, ambient: 19, cost: 6.8e6, blurb: 'Council auction, everything must go. Huge floor, lots of power. One end is lower than the other. Comes with one armband.' },
  ferry:   { name: 'The Old Ferry, sea views', watts: 120000, ambient: 9, cost: 1.7e9, blurb: 'Sleeps 400! Free cooling by the sea wind! Not sailed since 1998. Your host is the captain. He comes with it and he loves to chat.' },
  lab:     { name: 'An Actual Lab', watts: 260000, ambient: 21, cost: 1.2e11, blurb: 'An address for the few. Walls on every side. A lobby one crosses slowly. The mugs already have names on, and one of them could be yours.' },
  moon:    { name: 'The Moon (all of it)', watts: 420000, ambient: -8, cost: 9e13, blurb: 'Selling moon, used once, 1969. Freezing, so great for machines. No air, no neighbours, no returns. You collect.' },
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
  calc:     { k: 'compute', w: 1, d: 1, name: 'Number Pizza', desc: 'Take 1 pizza box. Add 12 calculators. Do not bake.', price: 40, t: 1, watts: 10, heat: 2, at: 1 },
  laptop:   { k: 'compute', w: 1, d: 1, name: 'Laptop Lasagne', desc: 'In loving memory of eleven laptops. One is still warm and would like an update.', price: 130, t: 4, watts: 55, heat: 8, at: 2 },
  phones:   { k: 'compute', w: 1, d: 1, name: 'Phone Laundry', desc: '47 new messages: "Have you eaten?" "Wear a scarf." "It\'s Mum." "Who is this?"', price: 1100, t: 11, watts: 90, heat: 9, at: 5 },
  consoles: { k: 'compute', w: 1, d: 1, name: 'Trolley of Consoles', desc: 'FOUND: one trolley of game consoles. Yours? Then please tell us how to beat level 9.', price: 3800, t: 27, watts: 240, heat: 12, at: 6 },
  tower:    { k: 'compute', w: 1, d: 1, name: 'The Fast One', desc: 'One careful owner, only drove it to church. Spoiler alert: it has a spoiler.', price: 37000, t: 70, watts: 600, heat: 16, at: 8 },
  shelf:    { k: 'compute', w: 1, d: 1, name: 'Bookshelf (Smart)', desc: 'LIBRARY CARD. "Know Your Goats", 19 years late. The books on both sides of it hum.', price: 290000, t: 180, watts: 1200, heat: 18, at: 10 },
  gpuwall:  { k: 'compute', w: 2, d: 1, name: 'Spicy Rectangles', desc: 'CHIPS! GET YOUR CHIPS! NOT THE POTATO ONES! LAST IN TOWN! NO PUSHING, SIR!', price: 1.2e6, t: 600, watts: 3000, heat: 26, at: 12 },
  fryer:    { k: 'compute', w: 2, d: 1, name: 'The Fryer', desc: 'CAUTION: computers in oil. It keeps them cool. Do not add fish. We mean you, Kevin.', price: 1.4e7, t: 1900, watts: 6500, heat: 9, at: 15 },
  rack:     { k: 'compute', w: 1, d: 1, name: 'A Normal Server', desc: '★☆☆☆☆ It\'s a server. I plugged it in and it worked. What am I supposed to do now?', price: 1.2e8, t: 4600, watts: 10000, heat: 25, at: 17 },
  monolith: { k: 'compute', w: 2, d: 2, name: 'The Big Quiet', desc: 'Artist unknown. Black, large, quiet. Please do not touch. Please do not hum back.', price: 3.8e9, t: 36000, watts: 44000, heat: 40, at: 22 },
  brainjar: { k: 'compute', w: 2, d: 2, name: 'Jar', desc: '<s>Strawberry jam</s><br>NOT a brain', price: 5.7e10, t: 140000, watts: 62000, heat: 32, at: 25 },
  sardine:  { k: 'compute', w: 1, d: 1, name: 'Sardine Cluster', desc: 'Ingredients: computers (39), sardine (1), salt. The sardine is doing his best.', price: 9.6e8, t: 13500, watts: 17000, heat: 27, at: 20 },
  committee:{ k: 'compute', w: 2, d: 2, name: 'The Committee', desc: 'Minutes. Is 7 x 8 = 56? For: 5. Against: 3. Next vote after lunch. (8 toasters present)', price: 5.1e12, t: 620000, watts: 150000, heat: 36, at: 30 },

  strip:    { k: 'power', w: 1, d: 1, name: 'Plug Family', desc: 'Mum, Dad and the four little ones. They don\'t make power, but they share nicely.', price: 25, sockets: 6, at: 2 },
  hamster:  { k: 'power', w: 1, d: 1, name: 'Renewable (Hamster)', desc: 'Name: Kilowatt. Likes: running. Bites: yes. Paid in: seeds.', price: 90, gen: 150, sockets: 4, at: 4 },
  potato:   { k: 'power', w: 1, d: 1, name: 'Potato Plant', desc: 'Congratulation with your Potato! Push cable in potato, not in uncle. If broken, eat.', price: 870, gen: 480, sockets: 4, at: 6 },
  genny:    { k: 'power', w: 1, d: 1, name: 'Loud Baby', desc: 'It\'s a generator! 41 kilos, drinks petrol, never sleeps. He has his father\'s exhaust.', price: 23000, gen: 3200, sockets: 5, heat: 8, at: 9 },
  grill:    { k: 'power', w: 1, d: 1, name: 'Döner Turbine', desc: 'Boss. My old spit. Turns, makes power. Smell is free. Garlic extra.', price: 900000, gen: 17000, sockets: 5, heat: 20, at: 12 },
  warmrock: { k: 'power', w: 2, d: 2, name: 'Warm Rock', desc: 'Moved out, left you the rock. Lots of power, lots of heat. DON\'T lick it. Love, Baldy', price: 2.5e9, gen: 260000, sockets: 8, heat: 26, at: 23 },
  eels:     { k: 'power', w: 2, d: 1, name: 'Eel Tank', desc: 'Dear boss, we are forty eels. We want Fridays off. Shake hands on it? Yours, the Union', price: 3.7e8, gen: 62000, sockets: 6, at: 20 },
  umbrella: { k: 'power', w: 2, d: 2, name: 'Solar Umbrella', desc: 'Moon weather. Today: sun. Tomorrow: sun. Weekend: sun. Clouds: what clouds?', price: 1.5e12, gen: 1500000, sockets: 9, at: 31 },

  fan:      { k: 'cool', w: 1, d: 1, name: 'Fan (Of Us)', desc: 'hi!!! im your BIGGEST fan!!! put me next to something hot!!! ill blow!!!', price: 60, cool: 15, r: 1.6, watts: 15, at: 3 },
  freezer:  { k: 'cool', w: 2, d: 1, name: 'Open Freezer', desc: 'Leave it OPEN, it cools the neighbours. And whoever moved the peas: we need to talk.', price: 9300, cool: 24, r: 2.3, watts: 220, at: 7 },
  aircon:   { k: 'cool', w: 1, d: 1, name: 'Mobile Weather', desc: 'For sale: aircon, wheelbarrow, window. Some wall still on the window.', price: 270000, cool: 32, r: 2.6, watts: 700, at: 11 },
  snowman:  { k: 'cool', w: 1, d: 1, name: 'Gerald', desc: 'Gerald breathes out snow<br>Your hot machines say thank you<br>Nobody says June', price: 3.7e7, cool: 46, r: 3.1, watts: 2200, at: 16 },
  tower_cool:{ k: 'cool', w: 2, d: 2, name: 'Cloud Machine', desc: '"Hello, is my data in the cloud?" "Yes, madam. It\'s raining a bit, but yes."', price: 9.2e9, cool: 78, r: 4.2, watts: 9000, at: 24 },
  octopus:  { k: 'cool', w: 1, d: 1, name: 'Eight Fans', desc: 'Can hold: eight fans. Can\'t: scratch his own nose. Please scratch his nose.', price: 5.1e8, cool: 58, r: 3.5, watts: 3000, at: 21 },
  window:   { k: 'cool', w: 1, d: 1, name: 'Open Window', desc: 'Opens outwards. Very outwards. Hold on to hats, papers and colleagues.', price: 1.4e12, cool: 118, r: 4.6, watts: 0, at: 31 },

  coffee:   { k: 'comfy', w: 1, d: 1, name: 'Bean Engine', desc: 'Everyone works 50% faster. Side effects: talking, humming, washing the roof at 4 am.', price: 4600, watts: 40, fx: 'speed', amt: .5, at: 7 },
  plant:    { k: 'comfy', w: 1, d: 1, name: 'Office Plant', desc: 'Water on Mondays. Some light. Fewer things break when it\'s watching.', price: 600, watts: 2, fx: 'calm', amt: .2, at: 5 },
  router:   { k: 'comfy', w: 1, d: 1, name: 'More Internet', desc: 'WIFI NAME: colander5<br>PASSWORD: spaghetti<br>Crumb learns 50% faster on it.', price: 2300, watts: 12, fx: 'learn', amt: .5, at: 6 },
  board:    { k: 'comfy', w: 1, d: 1, name: 'Strategy', desc: 'Step 1: toaster. Step 2: ??? Step 3: BIG. With a plan, hype fades half as fast.', price: 20000, watts: 0, fx: 'hype', amt: .6, at: 8 },
  beanbag:  { k: 'comfy', w: 1, d: 1, name: 'Culture', desc: 'Join us! We\'re a family! Gigs and apps pay 25% more, and nobody can get up again.', price: 140000, watts: 0, fx: 'pay', amt: .25, at: 10 },
  trophy:   { k: 'comfy', w: 1, d: 1, name: 'Award-Winning', desc: '"BEST AI COMPANY" (scratch here: "Bowling, 3rd place"). Gigs and apps pay 50% more.', price: 1.7e7, watts: 0, fx: 'pay', amt: .5, at: 16 },
  gong:     { k: 'comfy', w: 1, d: 1, name: 'Company Gong', desc: 'BONNNNGGGG. That was a good gig, and now the whole street knows. More hype per gig.', price: 240000, watts: 0, fx: 'gong', amt: 2, at: 11 },
  disco:    { k: 'comfy', w: 1, d: 1, name: 'Team Building', desc: 'LIMBO: 1st Goose, 2nd Goose, 3rd Goose (angry). Staff work 60% faster to get away.', price: 6.8e6, watts: 120, fx: 'staff', amt: .6, at: 14 },
  fishboard:{ k: 'comfy', w: 1, d: 1, name: 'Board of Directors', desc: '"All in favour?" "Blub." "Of what?" "Who are you?" Apps earn 50% more.', price: 1.9e8, watts: 30, fx: 'apps', amt: .5, at: 18 },

  // Huge things: one of each, built in phases, switched on by hand, and they come along when you move.
  donut:    { k: 'mega', w: 4, d: 4, name: 'The Donut', desc: 'Today\'s special: fusion donut with a small sun inside. Sorry, no tasting.', price: 3.9e11, gen: 9e6, sockets: 14, heat: 20, at: 27, game: 'squeeze',
    phases: [['Slab and pipes', 0, 0], ['The cake tin', 3.9e11, 34], ['Fridge magnets (large)', 6e11, 42], ['Sprinkles and plasma', 8.1e11, 50]], does: 'Makes a stupid amount of electricity.' },
  maybe:    { k: 'mega', w: 3, d: 3, name: 'The Maybe Machine', desc: 'Does it work? [x] Yes [x] No. It\'s a quantum computer, so its speed jumps up and down.', price: 1.4e12, t: 520000, watts: 1500000, heat: 6, at: 28, game: 'peek',
    phases: [['A cage and a curtain', 0, 0], ['The chandelier', 1.2e12, 36], ['Really, really cold bit', 1.6e12, 44], ['The Eye', 2e12, 52]], does: 'Changes speed every few seconds.' },
  flinger:  { k: 'mega', w: 3, d: 3, name: 'The Tray Flinger', desc: 'And the tray goes up! And up! It\'s NOT coming down! Ladies and gentlemen, a satellite!', price: 2.5e13, at: 31, game: 'aim',
    phases: [['A very big table', 0, 0], ['The arm', 2.8e13, 38], ['A bucket of rocks', 3.2e13, 46], ['Trays, lots of', 3.7e13, 54]], does: 'Each tray in orbit adds 10% thinks, everywhere.' },
  hole:     { k: 'mega', w: 3, d: 3, name: 'The Small Hole', desc: 'Please adopt Spot! Small black hole, very loyal, eats heat. Not good with sofas.', price: 1.4e15, watts: 900000, at: 34, game: 'leash', cool: 70, r: 99,
    phases: [['A bed and a bowl', 0, 0], ['The cage', 1.7e15, 40], ['A second cage', 2e15, 48], ['The hole itself', 2.6e15, 58]], does: 'Eats the heat in the room, doubles the thinks and pays full price for old junk. Needs feeding.' },
};
export const MAX_TRAYS = 48;
export const trayCost = n => Math.round(4e12 * Math.pow(1.09, n));
export const KINDS = { compute: 'Thinking', power: 'Zap', cool: 'Cold', comfy: 'Vibes', mega: 'Huge' };
export const MAX_COMFY = 3;          // copies of one comfy item that still help
export const CABLE = 6.6;            // metres
export const inflate = 1.13;

// Goals: [kind, target, text]. Counters (gigs, apps, pitches, incidents, earned) start at zero with every step.
export const STAGES = [
  { place: 'alley', title: 'Founder', note: 'i FOUND a toaster. it said hello and i said hello back.<br>so now im a FOUNDER<br><br>also found: half a kebab', goals: [['powered', 1, 'Buy a Number Pizza and plug it in']], cash: 40 },
  { place: 'alley', title: 'Scaling up', note: 'TO DO<br>- scale up<br>- get more fish (thats where scales are)<br>- pizza box with numbers on<br>- find out what scale up is', goals: [['tps', 3, 'Reach 3 thinks per second'], ['gigs', 1, 'Finish a gig (a gig is a job)']], cash: 60 },
  { place: 'alley', title: 'Freelancer', note: 'a FREE LANCER is not free!! they PAY you. i bit the money and its real<br><br>3 gigs = 1 kebab<br>9 gigs = tummy ake', goals: [['gigs', 3, 'Finish 3 more gigs'], ['tps', 9, 'Reach 9 thinks per second']], cash: 90 },
  { place: 'alley', title: 'Prompt engineer', note: 'TEST 1: "do my sums" = bad<br>TEST 2: "do my sums PLEASE" = good<br>TEST 3: "please" + cheese = VERY good<br><br>im an enjineer', goals: [['brain', 2, 'Train Crumb to brain 2'], ['gigs', 2, 'Finish 2 more gigs']], cash: 410 },
  { place: 'alley', title: 'Wrapper startup', note: 'wrapper startup?? EASY. kebab man has a hole box of wrappers and he never counts them<br><br>pijin wants a job. he can start on the crums', goals: [['apps', 1, 'Launch your first app'], ['staff', 1, 'Hire the pigeon']], cash: 820 },
  { place: 'alley', title: 'Incorporated by accident', note: 'DEAR MUM<br>i sined a paper becos the pen was free. now i own a compny. its a nice pen. it is blue<br>love, me', goals: [['tps', 140, 'Reach 140 thinks per second'], ['brain', 3, 'Get Crumb to brain 3']], cash: 4600 },
  { place: 'alley', title: 'Stealth mode', note: 'SHHHHH<br>kebab man got his lectric bill. its 4 pages and hes on page 3<br><br>pack evrything. walk like a cat', goals: [['place', 'laundry', 'Sneak off to the laundromat (tap Build)']], cash: 9900 },
  { place: 'laundry', title: 'Pre-seed', note: 'Chapter 1 says: get the money first, make the product later. We haven\'t got a product at all! We\'re AHEAD of the book. A shark will ring about it.', goals: [['tps', 1300, 'Reach 1.3K thinks per second'], ['pitches', 1, 'Pick up when the shark calls']], cash: 17000 },
  { place: 'laundry', title: 'Seed', note: 'Page 12: "Plant the seed, then water your team." So I buried the cheque, and the pigeon gets the hose twice a day. He\'s not growing. We need a second animal.', goals: [['staff', 2, 'Have 2 animals on the team'], ['brain', 4, 'Get Crumb to brain 4']], cash: 75000 },
  { place: 'laundry', title: 'Thought leader', note: 'KEY LEARNING: a thought leader has a thought and walks in front of it. I had one on Tuesday, about soup. DaveAI has had two. So that\'s who we have to beat.', goals: [['rank', 9, 'Overtake DaveAI on the Chart'], ['hype', 50, 'Reach 50 hype']], cash: 140000 },
  { place: 'laundry', title: 'Product-market fit?', note: 'Quiz at the end of Chapter 5. Does your product fit the market?<br>a) Yes<br>b) No<br>c) We took it to the market and it got stuck in the gate<br>I put c.', goals: [['tps', 18000, 'Reach 18K thinks per second'], ['stars', 4, 'Get 4 stars for an app'], ['apps', 2, 'Launch 2 more apps or updates']], cash: 300000 },
  { place: 'laundry', title: 'Going viral', note: '"GO VIRAL!" (I underlined that.) Who\'s got it so far: one grandma, her choir, the choir\'s bus driver, his dentist. Nobody has a temperature yet.', goals: [['users', 300000, 'Reach 300K app users'], ['brain', 5, 'Get Crumb to brain 5']], cash: 1e6 },
  { place: 'laundry', title: 'The pivot', note: 'Chapter 7, how to pivot:<br>1. Stand on one leg.<br>2. Turn round slowly.<br>3. (page missing)<br>I stopped facing the swimming pool, so I suppose we live there now.', goals: [['place', 'pool', 'Pivot into the empty pool (tap Build)']], cash: 1.4e6 },
  { place: 'pool', title: 'Series A', note: 'POOL RULES<br>1. No running.<br>2. No diving. There is no water.<br>3. Sharks by appointment only. He is bringing the Series A. Do not splash him.', goals: [['tps', 400000, 'Reach 400K thinks per second'], ['pitches', 1, 'Survive another shark call']], cash: 3.1e6 },
  { place: 'pool', title: 'AI safety company', note: 'IN CASE OF FIRE<br>Extinguisher: here.<br>Second extinguisher: also here.<br>Nobody else in the business has two. That makes us the safe ones.', goals: [['incidents', 7, 'Deal with 7 more problems (no running)'], ['brain', 6, 'Get Crumb to brain 6']], cash: 1.4e7 },
  { place: 'pool', title: 'Unicorn', note: 'NO ANIMALS IN THE POOL<br>Except: pigeon, capybara, goose, possum and one unicorn.<br>(The unicorn is me. It was in the newspaper.)', goals: [['earned', 3.7e8, 'Earn another $370M'], ['staff', 4, 'Employ all 4 animals']], cash: 2.8e7 },
  { place: 'pool', title: 'Benchmarks', note: 'QUIET PLEASE. EXAM.<br>All AIs sit on the benches. The benches have been marked. Machines without eyes can\'t read the questions. Eyes are at the front desk.', goals: [['rank', 6, 'Reach #6 on the Chart'], ['ups', 6, 'Put googly eyes on 6 machines']], cash: 4.7e7 },
  { place: 'pool', title: 'Regulated', note: 'YOU MUST BE THIS TALL TO UNDERSTAND THE MACHINE<br>So far: nobody. The council lady stood on her clipboard and it still wasn\'t enough.', goals: [['tps', 2.5e7, 'Reach 25M thinks per second'], ['brain', 7, 'Get Crumb to brain 7']], cash: 2.5e8 },
  { place: 'pool', title: 'Liquidity', note: 'NOTICE TO ALL SWIMMERS<br>The water is coming back on Monday. The bank calls this "liquidity". Please take your towels, your goose and your nine tonnes of computers.', goals: [['place', 'ferry', 'Everybody out! Move onto the old ferry']], cash: 1.1e9 },
  { place: 'ferry', title: 'Offshore', note: 'Day 1. The accountant says we must go offshore. Set sail at noon, with a band playing. Reached the end of the rope at one minute past. 4 metres. That counts.', goals: [['tps', 4e7, 'Reach 40M thinks per second'], ['earned', 1.5e9, 'Earn another $1.5B']], cash: 7.1e8 },
  { place: 'ferry', title: 'International waters', note: '0800. Checked if this is international water. It has been looked at by a Norwegian, two Greeks and a duck with no papers. Good enough. Hoisted all the flags.', goals: [['users', 12000000, 'Get 12M app users on board'], ['gigs', 10, 'Finish 10 more gigs']], cash: 1.1e9 },
  { place: 'ferry', title: 'Acquisitions', note: '1130. Sent the pigeon out for a sandwich.<br>1215. Pigeon back. Has bought a company.<br>1216. No sandwich.<br>1400. Knocking at the door. Hoping for sandwich.', goals: [['rank', 4, 'Reach #4 on the Chart'], ['visits', 1, 'Answer the door']], cash: 2e9 },
  { place: 'ferry', title: 'Too big to understand', note: 'Position: unknown. Speed: also unknown. What this company does: see "position". The crew salutes when I walk past, so it must be going well.', goals: [['tps', 4e8, 'Reach 400M thinks per second'], ['brain', 8, 'Get Crumb to brain 8'], ['gigs', 5, 'Finish 5 more gigs']], cash: 1e10 },
  { place: 'ferry', title: 'Land ahoy', note: 'Last entry. LAND! With a lobby on it. The goose says a lobby is a small lobster. We go in at dawn, with butter.', goals: [['place', 'lab', 'Go ashore: move into an actual lab']], cash: 1.4e10 },
  { place: 'lab', title: 'Frontier lab', note: 'FOR IMMEDIATE RELEASE. We are thrilled to join the frontier of AI. "Where are the cows?" said our Founder, who had brought his own rope.', goals: [['tps', 1.6e9, 'Reach 1.6B thinks per second'], ['pitches', 1, 'Take one more call from the shark']], cash: 3.1e10 },
  { place: 'lab', title: 'State of the art', note: 'PRESS INVITATION. Come and see the state of the art!<br>(Note from the front desk: it\'s a painting of a bin. The Founder did it himself. The AI is next door.)', goals: [['tps', 8e9, 'Reach 8B thinks per second'], ['rank', 3, 'Reach #3 on the Chart'], ['brain', 9, 'Get Crumb to brain 9']], cash: 2.2e11 },
  { place: 'lab', title: 'Fusion at home', note: 'Q: Is the company building a sun indoors?<br>A: It\'s a donut.<br>Q: How hot is it?<br>A: Fresh.<br>Q: Should people leave town?<br>A: No more questions, thank you.', goals: [['mega', 'donut', 'Build The Donut and light it']], cash: 5.6e11 },
  { place: 'lab', title: 'Quantum leap of faith', note: 'We are proud to announce that our quantum computer works. We are sorry to announce that it does not. Newspapers are asked to print both until somebody has looked.', goals: [['mega', 'maybe', 'Get The Maybe Machine going']], cash: 1.1e12 },
  { place: 'lab', title: 'The other guys called', note: 'NOT FOR RELEASE. Two calls came in. Ultra Max Pro wants to "align". Halcyon only breathed, for nine minutes. Please don\'t print that our Founder sleeps with the light on.', goals: [['rank', 2, 'Reach #2 on the Chart'], ['brain', 10, 'Get Crumb to brain 10'], ['gigs', 8, 'Finish 8 more gigs']], cash: 6.8e12 },
  { place: 'lab', title: 'Ran out of planet', note: 'Last week this company said there was enough electricity on Earth. We regret the error. From Monday, please send your letters to the Moon.', goals: [['place', 'moon', 'Move to the Moon']], cash: 8.5e12 },
  { place: 'moon', title: 'A second sky', note: '"Moon, something just flew past my window. Over."<br>"Baking tray. Over."<br>"Is it coming back? Over."<br>"No. There\'s seven more. Over."', goals: [['trays', 8, 'Fling 8 trays into orbit']], cash: 1.7e13 },
  { place: 'moon', title: 'Nobody is driving', note: '"Who\'s running the base tonight? Over."<br>"I thought you were. Over."<br>"I\'m in bed. Over."<br>"Huh. It\'s going really well. Over."', goals: [['tps', 5e12, 'Reach 5T thinks per second'], ['apps', 2, 'Launch 2 more apps or updates'], ['brain', 11, 'Get Crumb to brain 11']], cash: 5.1e13 },
  { place: 'moon', title: 'Number one', note: '"Only one name left above us now. Over."<br>"Halcyon. Over."<br>"Good evening."<br>"Was that you? Over."<br>"No. Over."', goals: [['rank', 1, 'Overtake Halcyon']], cash: 6.2e14 },
  { place: 'moon', title: 'Something small and hungry', note: '"Did you eat my sandwich? Over."<br>"No. There\'s a small dark hole where the plate was. Over."<br>"A hole in the table? Over."<br>"Next to it. It\'s wagging. Over."', goals: [['mega', 'hole', 'Bring The Small Hole home']], cash: 7.7e14 },
  { place: 'moon', title: 'The last training run', note: '"Crumb says this is the last one. It wants us to hold the plug."<br>"You forgot to say over. Over."<br>"I know. I don\'t want to say it."', goals: [['brain', 12, 'Do the last training run']], cash: 0 },
];

// thinks needed to be ready for the next training run, index = current brain
export const XP = [0, 240, 8000, 100000, 1.6e6, 2.4e7, 4e8, 8e9, 1.5e11, 3e12, 1.2e14, 4e15, Infinity];
// How clever each brain is. x multiplies every think in the building, so one training run is worth more than a room full of machines.
// can: what Crumb does by itself from then on (sim.js), new: how the result card says it.
export const BRAINS = [null,
  { x: 1, iq: '2', than: 'As smart as a brick', say: 'It\'s a good brick, though.' },
  { x: 3, iq: '6', than: 'Smarter than a potato', say: 'I asked them both a question. The potato\'s still thinking.', pic: 'potato', can: 'plug', new: ['Plugs itself in', 'New machines find their own socket.'] },
  { x: 8, iq: '16', than: 'Smarter than the hamster', say: '"wheel. wheel. wheel. what? wheel."', pic: 'hamster', can: 'two', new: ['Does two things at once', 'You get room for one more gig.'] },
  { x: 20, iq: '40', than: 'Smarter than the pigeon', say: '"Listen. Listen. I LET it win."', face: 'pigeon', can: 'apps', new: ['Updates its own apps', 'Before people get bored of them.'] },
  { x: 50, iq: '100', than: 'Smarter than me', say: 'Oh good. Somebody should be.', pic: 'raccoon', can: 'fuse', new: ['Flips its own fuses', 'When the power goes pop, it sorts it out.'] },
  { x: 150, iq: '300', than: 'Smarter than the shark', say: '"Buy it! No, not you, Steve. What do you mean, it said no? NOT YOU, STEVE."', pic: 'shark', can: 'whisper', new: ['Whispers you the answer', 'When the shark calls, and when somebody\'s at the door.'] },
  { x: 500, iq: '1,000', than: 'Smarter than the professor', say: '"It made a mistake (no, I did (no, wait, my pen did)). It\'s cleverer than me."', face: 'prof', can: 'mend', new: ['Fixes its own machines', 'No tape. It just looks at them.'] },
  { x: 2000, iq: '4,000', than: 'Smarter than every professor at once', say: 'UNIVERSITY CLOSED. PLEASE ASK THE TOASTER.', face: 'prof', can: 'cool', new: ['Nothing overheats any more', 'It had a word with the heat.'] },
  { x: 8000, iq: '16,000', than: 'Smarter than a whole country', say: '"Is the applicant [ ] a toaster or [ ] the government? Please tick both."', face: 'council', can: 'build', new: ['Buys its own machines', 'With our money. There\'s an off switch in the Crumb menu.'] },
  { x: 40000, iq: '80,000', than: 'Smarter than everybody who ever lived', say: '"0900. Asked it the way home. 0901. It asked if I\'d ever left."', face: 'captain', can: 'sure', new: ['Is never wrong', 'Gigs and visitors always go well.'] },
  { x: 400000, iq: '800,000', than: 'Smarter than whatever thought of giraffes', say: 'It was very nice about the giraffes.', can: 'calm', new: ['Nothing goes wrong any more', 'Nothing breaks. That\'s what worries me.'] },
  { x: 4e7, iq: '∞', than: 'Yes', say: 'It still likes you.', new: ['Everything', ''] },
];
export const rate = .5; // dollars per think
export const usersOf = want => Math.min(8.1e9, 346 * Math.pow(Math.max(0, want), .636));
export const crumbForm = (place, stage) => place === 'alley' ? (stage >= 4 ? 2 : 1) : ({ laundry: 3, pool: 4, ferry: 4, lab: 5, moon: 6 })[place];

export const STAFF = {
  pigeon:   { name: 'Pigeon', role: 'Intern', price: 950, at: 5, does: 'Listen. Listen. I get you gigs. I say yes to all of them, so you don\'t have to. Did I read them? Listen.', quit: 'coo.' },
  capybara: { name: 'Capybara', role: 'sysadmin', price: 40000, at: 8, does: 'i fix what is broken.<br>properly. no tape.<br>i walk there. it will still be broken.', quit: '...' },
  goose:    { name: 'Goose', role: 'HEAD OF SECURITY', price: 5.5e6, at: 14, does: 'I PUT OUT FIRES. I TURN THE POWER BACK ON. I CHASE PEOPLE OUT. LAST JOB: LAKE. REASON FOR LEAVING: HONK.', quit: 'HONK' },
  possum:   { name: 'Possum', role: 'PR, and all the death scenes', price: 1.5e7, at: 15, does: 'I sit with Crumb when it cries. While I\'m here, hype fades half as fast. If there\'s a fire I die at once. Bring flowers.', quit: 'i was never here' },
};
export const staffUp = (id, lvl) => Math.round(STAFF[id].price * Math.pow(3.2, lvl));

// tone: nice or odd. Counted at the end.
export const TRAITS = {
  confident: { name: 'Got confident', say: 'Still wrong sometimes, but wow, the eye contact.', fx: 'Gigs pay double', tone: 'odd', icon: 'coin' },
  hum:       { name: 'Hums now', say: 'One low note, all day. The fans love it. I\'ve moved my chair.', fx: 'Machines get half as hot', tone: 'nice', icon: 'cold' },
  invoice:   { name: 'Speaks fluent invoice', say: 'I asked it the time and it charged me $4.', fx: 'Junk articles earn 4 times as much', tone: 'odd', icon: 'coin' },
  polite:    { name: 'Chews with its mouth closed', say: 'It used to slurp the electricity. Now it sips.', fx: 'Machines need half the power', tone: 'nice', icon: 'zap' },
  selfcode:  { name: 'Fixes itself at night', say: 'I keep finding my screwdriver in its slot.', fx: '+50% thinks, but things break more', tone: 'odd', icon: 'think' },
  manual:    { name: 'Read the manual', say: 'There\'s a MANUAL?', fx: 'Proper repairs 4 times as fast', tone: 'nice', icon: 'fix' },
  internet:  { name: 'Found more internet', say: 'There was more behind the fridge.', fx: 'Learns twice as fast', tone: 'odd', icon: 'learn' },
  friend:    { name: 'Made a friend', say: 'A toaster in Portugal. They talk about bread.', fx: '+2 gigs at a time', tone: 'nice', icon: 'gig' },
  pigeons:   { name: 'Talks to the staff', say: 'No idea what it told them, but the goose said good morning.', fx: 'Staff are twice as fast', tone: 'nice', icon: 'team' },
  fear:      { name: 'Smells fear', say: 'Sharks are scared of dolphins. Crumb does a great dolphin.', fx: 'The shark pays double', tone: 'odd', icon: 'coin' },
  please:    { name: 'Says please', say: 'It thanked a parking meter today. I was so proud.', fx: 'Hype hardly ever fades', tone: 'nice', icon: 'hype' },
  calm:      { name: 'Learned to breathe', say: 'It counts to ten now. It used to get to six and scream.', fx: 'Half as many problems', tone: 'nice', icon: 'fix' },
  predict:   { name: 'Knows what I will say', say: 'It already told me what I\'d write here.', fx: 'Even hard gigs nearly always work', tone: 'odd', icon: 'gig' },
  tapelove:  { name: 'Respects the tape', say: 'It wants its own roll for its birthday.', fx: 'Tape causes no trouble at all', tone: 'odd', icon: 'tape' },
  loyal:     { name: 'Sends little hearts', say: 'Its apps message people at 3 am to say sleep well. People love it.', fx: 'App users stay 4 times as long', tone: 'nice', icon: 'app' },
  versions:  { name: 'Loves version numbers', say: 'It renamed the fridge to Fridge 2.', fx: 'Apps get made 4 times as fast', tone: 'odd', icon: 'app' },
  charmer:   { name: 'Answers the door', say: 'It can\'t open it. It just shouts "come in".', fx: 'Visitors nearly always like us', tone: 'nice', icon: 'door' },
  pushy:     { name: 'Added a pay wall', say: 'It\'s an actual wall. It built it out of terms and conditions.', fx: 'Apps earn double', tone: 'odd', icon: 'coin' },
};

export const INCIDENTS = {
  broken:   { name: 'It went bzzt and then nothing', prop: 7, tape: 1.1, who: 'capybara' },
  fire:     { name: 'FIRE! The hot kind!', prop: 3, who: 'goose', verb: 'Put it out' },
  tripped:  { name: 'Who turned off the everything', prop: 2.4, who: 'goose', verb: 'Flip the switch' },
  chewed:   { name: 'Somebody ATE the cable', prop: 4, tape: .9, who: 'capybara' },
  tantrum:  { name: 'Crumb\'s crying. Bring a hug', prop: 2.5, who: 'possum', verb: 'Go talk to it' },
  hungry:   { name: 'Spot wants his dinner. NOW', prop: 2.6, who: 'possum', verb: 'Feed it' },
  spot:     { name: 'Um. What\'s THAT', prop: 4.5, tape: 1.4, who: 'goose' },
};
export const SPOTS = {
  alley:   [['It\'s raining INSIDE', 'puddle'], ['Bin juice! On my good paw', 'goo'], ['Raccoon! Not me, another one', 'dust']],
  laundry: [['FOAM! It\'s got the pigeon', 'foam'], ['There\'s a sock in the internet', 'dust'], ['Why is this puddle warm', 'puddle']],
  pool:    [['Who turned the water on. WHO', 'puddle'], ['The green stuff waved at me', 'goo'], ['Man in trunks! He\'s got a towel', 'dust']],
  ferry:   [['Gull! He\'s got the good cable', 'dust'], ['The sea\'s coming in! Only a bit', 'puddle'], ['Man overboard! No, it\'s soup', 'goo']],
  lab:     [['The plant is taking notes', 'dust'], ['It was all white a minute ago', 'goo'], ['A minister! He wants to touch it', 'dust']],
  moon:    [['Dust in my ears. MOON dust', 'dust'], ['A baby meteor! Can we keep it', 'dust'], ['We\'re going pssssss. Is that bad', 'foam']],
};

// The Chart: how many points each rival has. Yours come from brain, skills and users.
export const CHART = { daveai: 308, inky: 365, dingaling: 410, goodboy: 470, nana: 530, brian: 590, orb: 665, ultra: 738, halcyon: 840 };

// Machine upgrades: output with none, googly eyes, eyes and stripes.
export const UPS = [{ x: 1, cool: 1 }, { x: 2, cool: 1.4, name: 'Googly eyes', cost: 1.3 }, { x: 4, cool: 1.8, name: 'Racing stripes', cost: 2.6 }];
export const UP_AT = 17;

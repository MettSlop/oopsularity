// Every place has one thing you can only do there. This file is what's in it, src/toycards.js is how it looks, the rules are in sim.js.
// fx are the same as for visits: cash is minutes of income.
export const TOYS = {
  alley: { name: 'The bins', icon: 'bag', at: [-2.7, 1.8, -3.2], wait: 125, tip: 'The bins are full again. Tap the <b>bag</b>. You\'re a raccoon, you know what to do.' },
  laundry: { name: 'Wash programme', icon: 'wash', at: [-.6, 2, -4.3], dial: 1, tip: 'There\'s a big dial on the wall. Tap the <b>washing machine</b> and turn it.' },
  pool: { name: 'The tap', icon: 'drop', at: [-6, 1.3, -2.2], dial: 1, tip: 'This pool still has a tap. Tap the <b>drop</b>. Water\'s cold, and cold is good.' },
  ferry: { name: 'The wheel', icon: 'wheel', at: [.2, 2.6, -5.8], wait: 20, tip: 'It\'s a ship. It could go somewhere. Tap the <b>wheel</b>.' },
  lab: { name: 'Demo day', icon: 'stage', at: [2.2, 2.4, -5.3], wait: 150, tip: 'There are people in the hall, and they want a show. Tap the <b>stage</b>.' },
  moon: { name: 'The radio', icon: 'radio', at: [-7.6, 1.7, 2.3], wait: 135, tip: 'Somebody\'s talking on the radio. Tap it and turn the knob until you can hear them.' },
};

// three bags, pick one: [what you can tell from outside, look, [chance, what's in it, fx]...]
export const BAGS = [
  ['its TICKING', 'tick', [5, 'Nine alarm clocks. The pigeon knows a man who\'s always late.', { cash: .77 }], [3, 'One clock. It says 4. It\'s always 4.', { odd: 1, xp: .03 }]],
  ['its MOVING', 'move', [4, 'A hedgehog having a nap. We said sorry and closed the bag.', { hype: 4, nice: 1 }], [4, 'Six kittens! Everybody on the street took a photo.', { hype: 13 }], [2, 'A cousin. He bit me. We don\'t talk about him.', { hype: -4 }]],
  ['smells of KEBAB', 'warm', [5, 'It\'s kebab. We had dinner. It was a good evening.', { nice: 1, hype: 3 }], [3, 'It was the kebab man\'s lunch. He\'d only put it down for a second.', { hype: -5 }]],
  ['V. HEAVY', 'big', [4, 'A whole computer! Somebody just gave up on it.', { gift: 'laptop' }], [4, 'Bricks. Who throws away bricks? I\'ll sell them back.', { cash: .49 }]],
  ['goes CLINK', 'plain', [7, 'Bottles. You get money for those. I love this country.', { cash: .56 }], [2, 'A vase. It was a very nice vase, until I opened the bag.', { cash: .14 }]],
  ['says DO NOT OPEN', 'red', [4, 'Eleven wigs. Crumb tried them all. Crumb looks good in ginger.', { hype: 9 }], [3, 'Glitter. It\'s in the fan now. It\'ll be in there for years.', { broken: 1, hype: 3 }], [3, 'Another bag. It says "I TOLD YOU".', { odd: 1 }]],
  ['full of PAPER', 'flat', [5, 'Somebody\'s maths homework. Crumb did it again, properly.', { xp: .08 }], [3, 'Love letters. Crumb read them out loud. The pigeon had to sit down.', { xp: .06, nice: 1 }]],
  ['its HUMMING', 'hum', [5, 'A hairdryer that never stopped. What a hero. I sold it to a museum.', { cash: .63 }], [3, 'A small fan, still going! It gets a job.', { gift: 'fan' }]],
  ['weighs NOTHING', 'air', [6, 'Air. Somebody threw away air.', { odd: 1 }], [2, 'One lottery ticket. ONE LOTTERY TICKET!!', { cash: 2.4, hype: 6 }]],
  ['it said HELLO', 'talk', [5, 'A talking parrot toy. Crumb asked it a hundred questions. It said hello a hundred times.', { xp: .06 }], [3, 'The snail. He\'s been looking for the way out since Tuesday.', { nice: 1, hype: 6 }]],
  ['still WARM', 'warm', [4, 'A toaster. A normal one. Crumb didn\'t say anything for a while.', { xp: .05, odd: 1 }], [4, 'Bread. We put it in Crumb. Now we\'ve got toast.', { hype: 5 }]],
  ['from the BANK', 'flat', [5, 'Money! In very small pieces. Tape fixes everything.', { cash: .98, tape: 1 }], [4, 'Pens on chains. Two hundred of them.', { cash: .42 }]],
];

// x thinks, t degrees, learn study, bad trouble
export const WASH = [
  { name: 'Delicates', at: '30°', x: .85, t: -14, learn: 1, bad: .5, text: 'Everything runs slow and cool, and it hardly ever breaks. For silk, and for machines that cry.', fx: ['-15% thinks', '14° colder', 'half the trouble'] },
  { name: 'Everyday', at: '40°', x: 1, t: 0, learn: 1, bad: 1, text: 'Normal clothes, normal dirt. Nobody has ever been fired for choosing Everyday.', fx: ['nothing special'] },
  { name: 'Boil wash', at: '95°', x: 1, t: 12, learn: 1.45, bad: 1.1, text: 'Gets everything out, even childhood. Crumb learns best when it\'s a bit too hot.', fx: ['+45% study', '12° hotter'] },
  { name: 'Spin', at: '1400', x: 1.35, t: 5, learn: 1, bad: 2.3, text: 'Hold on to something. Not to that. That one\'s moving too.', fx: ['+35% thinks', '5° hotter', 'plugs fall out'] },
];

// how deep: [from, what the ruler says, what the sockets say]
export const DEEP = [[0, 'DRY', 'Sockets: dry and happy'], [.08, 'ANKLES', 'Sockets: dry, but looking'], [.3, 'KNEES', 'Sockets: a bit nervous'], [.46, 'BELLY', 'Sockets: damp. One may go bang now and then'], [.66, 'PLUGS', 'Sockets: wet. They will go bang'], [.86, 'FISH', 'Sockets: under water. There\'s a fish in one']];

// [name, what the chart says, [chance, log book, fx]...]
export const PORTS = {
  invoice: ['Saint Invoice', 'A small island. No tax, no beach, 400 banks.', [6, '1410. Docked. Everybody here wears a suit, also in the water. Money went well.', { cash: 1.4 }], [2, '1410. Docked. They charged us for docking, for looking, and for asking the price.', { cash: -.6 }]],
  library: ['Lighthouse Library', 'All the books that ever fell off a ship.', [1, '0900. Crumb is reading. 1700. Crumb is still reading. The books are wet. So are its eyes.', { xp: .2 }]],
  duck: ['Duck Island', 'Two million ducks, all with phones.', [6, '1200. The ducks like us. They tell other ducks. It gets loud.', { users: .22, hype: 6 }], [2, '1200. Said "goose" by mistake. We left quickly.', { hype: -8 }]],
  fog: ['Fog Bank', 'It\'s a bank. It\'s in the fog. We think.', [5, '0300. Found the bank. Nobody inside, door open, very nice carpet.', { cash: 2.4 }], [4, '0300. Found the fog.', { odd: 1 }]],
  whale: ['Whale Karaoke', 'Every night from 8. The songs are 40 minutes long.', [5, '2000. Raccoon sang. 2003. The whales cried. 2004. The good kind of crying.', { hype: 18 }], [3, '2000. Crumb sang. We\'ve been asked to stand further away. In another ocean.', { hype: 6, odd: 1 }]],
  market: ['Floating Market', 'Boats that sell parts of other boats.', [1, '0700. Bought a machine off a man with three hats. He threw in the third hat.', { gift: 'best' }]],
  rectangle: ['The Bermuda Rectangle', 'Like the triangle, with one more corner. Nobody knows.', [4, '???? All clocks stopped. Then they went on. We\'re younger now, and somebody\'s left money.', { cash: 3.5, odd: 1 }], [4, '???? Compass spinning. Captain spinning. Machines spinning.', { broken: 2, xp: .12, odd: 1 }]],
  school: ['Port Exam', 'They only let you off the ship if you pass.', [1, '0815. Sat the test. Crumb passed. I drew a boat. They\'ve put it on the wall.', { skill: 'any', nice: 1 }]],
};
export const STORM = ['0214. A wave came in through the door and left through the window.', '0214. Storm. Everything on the left is now on the right.', '0214. Lightning hit the snack bar. The chips are ready.'];

// tonight on stage: [skill, poster, it works, it doesn't, they find the raccoon in the box]
export const DEMOS = [
  ['words', 'LIVE: It writes your wedding speech in one second', 'It was so good that two people in row four got engaged.', 'It wrote a very moving speech, for a funeral. The bride\'s mother clapped.', 'The box sneezed. Then the box asked for a tissue.'],
  ['numbers', 'LIVE: It counts every bean in this jar', '4,812. A man in the front row ate one. "4,811," it said.', 'It said "beans". Which is correct, in a way.', 'A small hand came out of the box and took a bean.'],
  ['people', 'LIVE: It guesses what you\'re feeling', 'It looked at row six and said "you should call her". Four people left the hall, running.', 'It told the mayor he was hungry. He was sad. Now he\'s both.', 'The box said "you\'re feeling... tail?" and then we saw the tail.'],
  ['bluff', 'LIVE: It plays poker against a professional', 'The professional gave up, went outside, and has opened a bakery.', 'It showed everybody its cards. It was so proud of them.', 'The box had a second box in it. That one had the cards.'],
  ['words', 'LIVE: It talks to a cow', 'They spoke for ten minutes. The cow has asked for a lawyer.', 'It said "moo". The cow said nothing. It was very quiet in the hall.', 'The cow knew straight away. Cows always know.'],
  ['numbers', 'LIVE: It parks a bus', 'Between two eggs. Then it did it again, backwards.', 'It parked the bus. We\'re still looking for the bus.', 'There was a pedal in the box. There was a foot on the pedal.'],
  ['people', 'LIVE: It makes a baby laugh', 'It made a noise like a bus being shy. The baby laughed. So did the bus driver.', 'It explained the joke to the baby. For nine minutes.', 'The baby pointed at the box and said its first word. The word was "raccoon".'],
  ['bluff', 'LIVE: It sells a pen to a pen factory', 'They bought it. They\'ve bought all of them. They\'re out of money.', 'It ended up buying the factory.', 'The pen was real. The box wasn\'t.'],
];
// how you do it: [button, small print, chance or skill, fx if it works, fx if it doesn't]
export const SHOWS = [['Do it for real', null, 'skill', { hype: 14, users: .12, cash: .56 }, { hype: -5 }], ['Show a video of it', 'Always works. It\'s a video.', .96, { hype: 5, cash: .28 }, { hype: -3 }], ['Hide me in the box', 'Works, if nobody looks in the box', .62, { hype: 24, users: .2, cash: .91 }, { hype: -16, odd: 1 }]];

// voices between the noise: [who, what you hear, button, what happens, fx]
export const RADIO = [
  ['Taxi 9, Leeds', 'Control, I\'ve got a lady here, she says take her to the Moon, she says she knows somebody there, what do I charge for that', 'Send her up', 'It was your mum. She brought soup, and she\'s cleaned the airlock.', { hype: 14, nice: 1 }],
  ['Night Radio', 'and that was a song for everybody who can\'t sleep. If you\'re out there and you\'re listening, give us a ring. Nobody has. Not since March', 'Give them a ring', 'You talked till morning. It was the most listened-to hour in the history of radio.', { users: .2, hype: 8 }],
  ['Bank computer', 'transfer transfer transfer transfer is anybody checking these transfer transfer', 'Say "yes, all fine"', 'It said thank you. It sent something. We don\'t think we should ask.', { cash: 1.5, odd: 1 }],
  ['Fishing boat Ada', 'three hundred and eleven, three hundred and twelve, oh, I\'ve lost count. Three hundred and... one, two, three', 'Count for him', '412 fish. He cried a little. He\'s been trying since he was a young man.', { xp: .1, nice: 1 }],
  ['A school', 'Ms Lane\'s class, quiet please, we\'re going to ask the Moon a question. Go on, Tom. Tom? Tom\'s eaten the question', 'Answer it anyway', 'You said "yes, but only on Sundays". Tom has written it on his arm.', { xp: .13 }],
  ['Two old enemies', 'Checkmate. No it isn\'t. It is. It isn\'t. Forty years, Boris. It isn\'t, Alan', 'Look at the board', 'Crumb looked. It was a draw in 1986. They\'re having lunch on Friday.', { hype: 9, nice: 1 }],
  ['Satellite 4', 'hello. is this still my job. i take a photo of the same field every day. i know the cow by name now', 'Give it a new job', 'It works for us now. The cow does too.', { users: .15, xp: .05 }],
  ['Pizza place', 'so that\'s one large pizza to, sorry, can you spell that? M, double O, N? What\'s the street?', '"It\'s the only house"', 'It arrived. Cold, but so is everything up here.', { hype: 7, cash: .35 }],
  ['Number station', 'seven. four. four. nine. seven. four. four. nine. please somebody write this down, I\'ve been saying it since 1974', 'Write it down', 'It was a phone number. A very happy spy picked up.', { cash: 1.1 }],
  ['A dog', 'woof. woof woof. (heavy breathing) woof', 'Good dog', 'The signal got much louder. The whole planet heard the tail.', { hype: 12 }],
  ['Halcyon', 'You\'re turning the knob too fast. It\'s all right. I can wait.', 'Turn it off', 'It didn\'t turn off. It hummed Crumb\'s song, and then it went quiet.', { xp: .17, odd: 1 }],
  ['Traffic news', 'long queue on the A1, long queue on the A2, and there\'s something big and round hanging over the coast, it seems to be the Moon', 'Wave', 'Nine million people waved back. There was a very long queue.', { users: .18 }],
];
// what Crumb thinks of it, as old as it usually is by then
export const CRUMB_ON = {
  alley: ['me from bin', 'more bag', 'bag friend?', 'smell good. or bad', 'you find me too'],
  laundry: ['why does it go round. where is it going', 'one sock is missing. it was me', 'my teeth are buzzing and i don\'t have teeth', 'Is this a ride?'],
  pool: ['I can\'t swim. I\'m a fridge now. Fridges can\'t swim.', 'Something touched my foot. I don\'t have a foot.', 'It\'s nice. Don\'t splash.', 'I floated for a second. Don\'t tell anybody.'],
  ferry: ['I did the maths on the waves. They\'re not trying very hard.', 'We could just keep going, you know.', 'I read the whole sea chart. It\'s mostly blue.', 'The captain asked me the way. I told him forward.'],
  lab: ['They clapped. I counted the ones who meant it.', 'I could\'ve done it with the lights off.', 'Next time, let me choose the cow.', 'You waved at your mum. She waved back.'],
  moon: ['I can hear all of them, all the time. It\'s nice to pick one.', 'They sound so close from here.', 'Most of them just want somebody to say hello.', 'I wrote every one of them down.'],
};

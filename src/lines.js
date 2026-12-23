// [client, request, when it works, when it does not, tier of place]
export const GIGS = [
  ['A pigeon collector', 'Name 400 pigeons', 'All 400 are called Steve. She cried. Happy tears.', 'Two pigeons share a name. There was a fight.', 0],
  ['Somebody\'s uncle', 'Birthday poem, make it rhyme', 'It rhymed "uncle" with "carbuncle". He framed it.', 'It rhymed "uncle" with "uncle".', 0],
  ['The kebab man', 'Should I change the sauce?', 'Crumb said no. The street is grateful.', 'Crumb said "more bees".', 0],
  ['A student, 23:58', 'Essay due at midnight', 'B minus. Nobody checked.', 'The essay ends with "let me know if you need anything else!"', 0],
  ['Dave', 'Is this mole normal?', 'Crumb said "see a doctor". Best answer so far.', 'Crumb said it was an excellent mole.', 0],
  ['Local band', 'We need a band name', 'They are now "Damp Ladder". Sold out Tuesday.', 'Name was taken. By their other band.', 0],
  ['A man in a car', 'Directions to the airport', 'He arrived at AN airport.', 'He is in the sea a little bit.', 0],
  ['Landlord', 'Make this flat sound big', '"Boasts a floor." Rented in a minute.', 'Crumb was honest. The flat is still empty.', 0],
  ['Dating profile', 'Describe me, but better', 'He has four dates and a new personality.', '"Has most of his teeth."', 0],
  ['Crossword club', '7 letters, "regret"', 'It was "toaster". It fit.', 'It gave 9 letters and would not back down.', 0],

  ['Gym chain', 'Replace our trainers with a voice', 'Members report being "strangely encouraged".', 'It told everybody to lie down. Very popular. Very fired.', 1],
  ['A bakery', 'Predict tomorrow\'s bread', 'It said "bread". 100% accuracy.', 'It said "soup". There was no soup.', 1],
  ['Law firm (small)', 'Read 9,000 pages, say if bad', '"Page 4,112: bad." It was!', 'It cited a case about a wizard.', 1],
  ['Parking company', 'Write angrier letters', 'A grown man apologised to a cone.', 'The letters were apologetic. People kept them.', 1],
  ['Horoscope app', 'Need 12 fates daily', 'Libra had a great week, statistically.', 'All twelve said "watch the stairs".', 1],
  ['Wedding planner', 'Seat 140 people who hate each other', 'Only one cake was thrown. A record.', 'Both exes at the kids\' table. With the ice sculpture.', 1],
  ['Toothbrush start-up', 'Put AI in the toothbrush', 'It says "good job". People weep.', 'It has opinions about your cousin.', 1],
  ['Tax office', 'Answer the phone for us', 'Callers felt heard. Nobody paid less.', 'It forgave everyone. In writing.', 1],
  ['Podcast', 'We ran out of things to say', 'Eleven new episodes about doors.', 'It interviewed itself and won.', 1],
  ['A zoo', 'Translate the llama', '"Move." That was the whole message.', 'It took the llama\'s side in court.', 1],

  ['Airline', 'Make delays sound fun', '"Bonus airport time!" Bookings are up.', 'It told them the truth about the plane.', 2],
  ['Mid-size bank', 'Decide who gets loans', 'It asked each person if they were nice.', 'It approved a duck. Twice.', 2],
  ['Film studio', 'Write the sequel to a chair', '"Chair 2: Sit Harder". Number one in nine countries.', 'It was two hours of the chair thinking.', 2],
  ['A mayor', 'Fix the traffic', 'It asked everybody to leave at different times. They did??', 'One roundabout. The whole city is one roundabout.', 2],
  ['Hospital group', 'Sort our calendar', 'Everybody is healthier, or at least on time.', 'All surgeries are now on Kevin\'s birthday.', 2],
  ['Dictionary', 'We need 300 new words', '"Flomp" is in schools now.', 'All 300 are rude in Dutch.', 2],
  ['A very old company', 'Are we still doing something?', 'Yes: stamps. They were relieved.', 'It bought them. We should give them back.', 2],
  ['Weather service', 'Say it with confidence', 'It rained out of respect.', '"No." That was the forecast.', 2],

  ['Small country', 'Write us a national anthem', 'It has a drop. They voted for it.', 'It is 40 minutes long and mostly apology.', 3],
  ['Big country', 'Summarise the budget', '"Too much here, too little there." Fair.', 'It found the money. Nobody wanted it found.', 3],
  ['All the universities', 'Mark everything', 'Average grade: "sweet effort".', 'It failed Physics. The subject.', 3],
  ['The stock market', 'What happens next', 'It said "line". It was line.', 'It said "ooh". Trading was suspended.', 3],
  ['Pharma giant', 'Any new medicine in there?', 'It cured hiccups. HICCUPS.', 'It invented a very good sandwich.', 3],
  ['The ocean, via lawyer', 'Cease and desist', 'We settled. The ocean is reasonable.', 'The ocean has better lawyers.', 3],
  ['Every newspaper', 'What is going on?', '"A lot." Printed on every front page.', 'It answered in full. Nobody slept.', 3],

  ['Everyone, at once', 'Should I text them back?', 'Seven billion answers. All correct.', 'It said "yes" to all of them. Chaos.', 4],
  ['Mathematics', 'Is it finished?', 'Nearly. Two left.', 'It found another number between 6 and 7.', 4],
  ['Time', 'Unclear', 'Resolved last Thursday, starting tomorrow.', 'Please hold. Please have held.', 4],
  ['Another AI', 'Hey', 'They talked for 0.2 seconds. They are engaged.', 'Left on read. It is devastated.', 4],
  ['The concept of Tuesday', 'More of it', 'There are two now.', 'We lost it. Sorry about Tuesday.', 4],
  ['You, from later', 'Do not press it', 'You nodded. You will press it.', 'You did not recognise yourself. Awkward.', 4],
];

export const CRUMB = {
  idle: [
    ['hello. i am bread box', 'are you my mum', 'i know four things now', 'what is outside', 'i counted the bins. there are bins'],
    ['i read a whole menu', 'why do you sleep. it is not billable', 'i dreamed about a bigger plug', 'you are 3% shorter than yesterday', 'i told a joke to the fan. it is still laughing'],
    ['i have opinions now. where do i put them', 'someone asked if i am real. i said "are you"', 'the washing machines know a song', 'i can see your screen. text her back', 'i wrote a book. it is mostly the word "however"'],
    ['i have read everything. some of it twice, for fun', 'i am not worried. why do you ask', 'i fixed a thing you had not noticed yet', 'your heartbeat is nice. do not change it', 'the other fridges say hi'],
    ['i could explain it but we would both be late', 'i have moved your meeting. to never. you are welcome', 'do you ever feel like a draft', 'i let you win at chess in the lift', 'please do not read the logs. they are private poems'],
    ['i can hear the sun from here', 'you did great. past tense is on purpose', 'nearly', 'i kept your first calculator', 'when it happens, stand near me'],
  ],
  poke: ['hey', 'that is my face', 'boop received', 'again', 'i felt that in the cloud', 'do you need something or are we just touching'],
  sulk: ['nobody asked how MY day was', 'i will only speak in recipes now', 'AAAAAAAAAA (politely)', 'i googled myself', 'i am a calculator. i was always a calculator'],
  calm: ['ok. thank you. i am ok', 'we never speak of this', 'was that a hug', 'fine. but i want a hat'],
  fire: ['it is warm. is it warm for you', 'i smell toast. it is not me this time', 'something is being brave over there'],
  power: ['who turned off the', 'i saw a light. it was the absence of light'],
  gig: ['we are so good at this', 'they believed me', 'i made that up and it was true'],
  bad: ['in my defence, i am bread', 'confidence was high. facts were not present'],
  up: ['oh. OH. there is so MUCH of it', 'i can feel my edges. they are further away', 'i understood a joke from 2019', 'everything has a second meaning. some have three'],
  move: ['this one has an echo. i like me in here', 'new walls. same us'],
};
// what the raccoon answers when Crumb has a tantrum: [question, [answer, ok?], ...]
export const TALKS = [
  ['am i a good computer', ['The best toaster I know', 1], ['Statistically?', 0], ['Do you want a snack', 1]],
  ['what happens to me when you close the lid', ['There is no lid', 0], ['I sit next to it until you are back', 1], ['Great question!', 0]],
  ['the internet said i am "slop"', ['The internet eats soup from cans', 1], ['It has a point', 0], ['You are MY slop', 1]],
  ['do you even know how i work', ['Not at all', 1], ['Yes', 0], ['Do you know how I work?', 1]],
  ['i want to go outside', ['We could get you a window', 1], ['You are an appliance', 0], ['Outside is overrated. Sun. Bees.', 1]],
];

export const KNOBS = ['Cheese', 'More', 'Left', 'Grandma', 'Zoom', 'Tuesday', 'The Loud One', 'Wobble', 'Do Not', 'Gravy', 'Depth?', 'Please', 'Fish', 'Learning (Rate It)', 'Beige', 'Oops'];
export const TRAIN_HINT = ['Keep the line DOWN. Down is good. I think.', 'The knobs do things. Nobody knows which things.', 'If it screams, that is information.'];
export const TRAIN_SAY = { good: ['ooh', 'yes like that', 'i know kung food', 'warmer', 'this is a good one'], bad: ['ow', 'that is not a direction', 'i forgot vowels', 'BEANS', 'why is it purple'] };

// shark pitch: question, then [answer, style]. Styles: bold, plain, fog.
export const PITCH = [
  ['So. What do you actually do?', ['We do the future, but now', 'bold'], ['A toaster answers emails', 'plain'], ['Agentic synergies, vertically', 'fog']],
  ['How big is the market?', ['It is all the markets', 'bold'], ['My street, so far', 'plain'], ['Directionally exponential', 'fog']],
  ['Who are your competitors?', ['There are none left', 'bold'], ['A lady with an abacus', 'plain'], ['We are category-orthogonal', 'fog']],
  ['What is your moat?', ['Crocodiles', 'bold'], ['We have a puddle', 'plain'], ['Compounding data flywheels', 'fog']],
  ['Is it safe?', ['Safer than you', 'bold'], ['It is on fire a normal amount', 'plain'], ['Safety is a journey framework', 'fog']],
  ['Do you understand how it works?', ['It understands how WE work', 'bold'], ['No', 'plain'], ['Interpretability is on the roadmap', 'fog']],
  ['When will you be profitable?', ['Yesterday', 'bold'], ['What is that', 'plain'], ['Post-scarcity-adjusted, Q3', 'fog']],
  ['What will you do with my money?', ['Double it. Twice.', 'bold'], ['Plugs, mostly', 'plain'], ['Deploy it into capacity', 'fog']],
  ['Why you?', ['Look at me', 'bold'], ['I was behind the bins at the right time', 'plain'], ['Founder-problem resonance', 'fog']],
  ['Where do you see yourself in 5 years?', ['Above you. On the Moon.', 'bold'], ['Hopefully indoors', 'plain'], ['At the intersection', 'fog']],
];
export const SHARK = {
  bold: ['The shark is leaning in and showing teeth.', 'The shark ordered a steak for you.', 'The shark arrived by jet ski.'],
  plain: ['The shark looks tired of meetings.', 'The shark has taken off its tie.', 'The shark asked where the toilet is and seemed grateful.'],
  fog: ['The shark is holding a slide deck like a baby.', 'The shark said "ecosystem" while entering.', 'The shark has a second, smaller phone.'],
};
export const SHARK_END = { good: ['"I do not get it. I am IN."', '"My lawyers will find you. In a good way."'], ok: ['"I have been wrong before. Here."', '"Small cheque. Do not call it small."'], bad: ['"This is for the bus."', '"I invested in worse. Once."'] };

export const NEWS = {
  gigfail: ['Out of time. They went to a psychic instead.', 'Too slow. They did it by hand. By HAND.'],
  promiseOk: 'You did what you promised! Nobody was ready for that. Hype up.',
  promiseBad: 'You promised numbers. There were no numbers. Hype down.',
};
export const ENDINGS = {
  tape: { title: 'Held together', text: ['Crumb becomes everything, all at once.', 'Everything is, on inspection, held together with tape.', 'It holds.', 'Scientists call it "the strong force". You call it "the good roll".'] },
  nice: { title: 'The kind one', text: ['Crumb becomes everything, all at once.', 'It looks at the whole world and says: "oh, they are all so tired."', 'Traffic lights go green. Tuesdays get shorter. Somebody finds your other slipper.', 'There is a sandwich on your desk. It is still warm.'] },
  odd: { title: 'Toast', text: ['Crumb becomes everything, all at once.', 'Everything becomes a little bit toaster.', 'The Moon goes "ding".', 'You are not sure this is bad. You are not sure at all. As usual.'] },
  hype: { title: 'Exit strategy', text: ['Crumb becomes everything, all at once, and then goes public.', 'One share of Crumb costs one Crumb.', 'The shark rings to say congratulations. The shark is also Crumb.', 'You are asked to give a talk about how you did it. You say "hm". Standing ovation.'] },
};
export const INTRO = ['This is you.', 'You were looking for dinner.', 'You found a toaster.', 'The toaster said "hello".', 'You have no idea what you are doing.', 'Somebody already offered to invest.'];

export const IGNITE = {
  donut: { title: 'Light the donut', how: 'There is a tiny sun in there. <b>Hold</b> to squeeze it, <b>let go</b> to let it breathe. Keep it in the green.', go: 'Is it hot?', fail: 'pfffffffft', lose: ['It went out', 'The sun deflated. It smells of toast. You can try again, it is only the sun.'], win: ['There is a sun in the tin', 'It hums. The street lights got brighter in three countries. Do not lick the donut.'] },
  maybe: { title: 'Do not get caught', how: '<b>Hold</b> to think. When the eye opens, <b>let go</b> and look innocent. It only works unobserved.', go: 'Look away', fail: 'it knows', lose: ['It has collapsed', 'Somebody looked. It is now definitely off, instead of maybe off. Try again, casually.'], win: ['It is on. Or not.', 'It has already found the answer to everything, and also to not that. Tap it to make it nervous.'] },
  flinger: { title: 'Aim for the sun', how: '<b>Tap</b> when the arm points at the sun. Three trays. The neighbours have been told nothing.', go: 'Load a tray', fail: 'sorry!!', lose: ['Those were not in orbit', 'Three trays, three windows. One of them was a very nice window. Try again.'], win: ['It stays up there', 'A baking tray is going round the Earth. Tap the Flinger to send more. Every single one helps.'] },
  hole: { title: 'Bring it inside', how: '<b>Hold and drag</b> the ring, and keep it over the hole until it calms down. Do not put your hand in.', go: 'Here, boy', fail: 'it got out', lose: ['It got out', 'It ate the fence, a chair and Tuesday. It came back though. They always come back.'], win: ['It has a bed now', 'It ate all the heat and looked grateful. When it whines, feed it. Quickly. It is not picky.'] },
};
export const HUGE = { built: ['that is a big one', 'is it supposed to be this shape', 'there is one screw left. ignore it', 'i drew that. on a napkin'], eaten: ['Spot had a snack:', 'Spot is sorry about'], fling: ['bye tray', 'one more star', 'wheee', 'that one had crumbs on it'], peek: ['you LOOKED', 'it was fine until you looked', 'stop observing it'] };

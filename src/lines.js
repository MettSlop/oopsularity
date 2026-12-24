// [client, request, when it works, when it does not, tier of place, skill it needs]. The clients write these themselves.
export const GIGS = [
  ['Uncle Raymond', 'Birthday poem for my wife. It has to rhyme', 'She cried at the bit about the boat. Thank you.', 'Nothing rhymes with Margaret. Now she knows that too.', 0, 'words'],
  ['A student, 23:58', 'essay about napoleon, 2000 words, due in 2 min', '62%!!! i never even found out who he was', 'it ends with "let me know if you need anything else!" and i handed it in', 0, 'words'],
  ['Crossword club', '7 letters, "kitchen machine"', 'It was TOASTER! Crumb got very excited.', 'It says TOASTER for every clue. We\'ve stopped asking.', 0, 'words'],
  ['Local band', 'we need a name. the show is TONIGHT', 'We\'re called Damp Ladder now. Sold 11 tickets!', 'That name was taken. By us, in 2019.', 0, 'words'],
  ['Mother rabbit', 'How many kids do I have? I lose count at bedtime', 'Forty! I was close. I said six.', 'It says 41. I\'ve counted again and I don\'t know who that one is.', 0, 'numbers'],
  ['A sheep in a car', 'how do i get to the airport', 'made it. different airport, but made it', 'hi, me again. do cars float', 0, 'numbers'],
  ['A squirrel', 'where did i bury my nuts. there\'s 300 of them', 'Found 299! I think I ate the other one.', 'It sent me to a car park. I dug up the car park.', 0, 'numbers'],
  ['A snail', 'How long does it take me to walk to the shop?', '"Eleven days." Spot on! I\'ve got the milk.', 'It said ten minutes. I told my wife ten minutes.', 0, 'numbers'],
  ['The kebab man', 'My sauce. Too much garlic? Be honest', 'Good tip! Free chips for the toaster.', 'It said add bees. I added one bee. Never again.', 0, 'people'],
  ['A cat', 'I pushed a vase off a shelf. Say sorry for me', 'They forgave me! I\'ve found another vase.', 'It said I\'d do it again. I mean, yes, but don\'t TELL them.', 0, 'people'],
  ['Karaoke bar', 'Tell Trevor he can\'t sing. Nicely', 'He plays the triangle now. Everyone\'s happier.', 'It told him to follow his dreams. He\'s here every night.', 0, 'people'],
  ['Dave', 'is this mole normal? it\'s me. i\'m the mole', 'Very normal, it says! Nobody\'s ever told me that.', 'It gave me 4 stars. What did I lose a star for??', 0, 'bluff'],
  ['Landlord', 'Make my flat sound bigger. It\'s mostly a hallway', '"You can cook from bed!" Rented in an hour.', 'You wrote "smells of wet dog". The new tenant IS a wet dog.', 0, 'bluff'],
  ['Gary, a gerbil, single', 'Write my dating profile. Make me sound tall', 'Four dates this week! I\'m wearing the big shoes.', 'It says "has most of his teeth". I have ALL of them.', 0, 'bluff'],

  ['Small law firm', 'Read 9,000 pages and tell us if any are bad', 'Page 4,112! We\'d have missed that. Cake for everyone.', 'The case it quoted is from a film about a dog.', 1, 'words'],
  ['Parking company', 'Make our letters angrier', 'A bull paid, said sorry and washed our sign.', 'It wrote "don\'t worry about it" to 6,000 drivers.', 1, 'words'],
  ['Hotel reception', 'What\'s our guest trying to tell us? He\'s a llama', 'He wanted us to move. We were on his foot.', 'It\'s on the llama\'s side now. They\'ve got a lawyer.', 1, 'words'],
  ['Podcast', 'we ran out of topics in episode 3', 'The one about doors is our biggest episode ever!', 'It interviewed itself for four hours and cried twice.', 1, 'words'],
  ['A bakery', 'how many rolls will we sell tomorrow?', 'It said 212. We sold 212. I\'m a bit scared.', 'It said 9. The queue goes past the church.', 1, 'numbers'],
  ['Your landlady', 'Where do all the socks go? I want numbers', 'It\'s the third dryer. We found 900 socks and a badger.', 'It says there were never any socks. I feel ill.', 1, 'numbers'],
  ['A tired teacher', 'mark 30 maths tests for me, i need to lie down', 'Done in a second! I slept on the desk, but I slept.', 'Everyone got 56. Even the one who only drew a boat.', 1, 'numbers'],
  ['Bingo night', 'Doris is ill. Can Crumb call the numbers?', 'No one\'s ever said "22" like that. We had goosebumps.', 'It called "yes". Nobody\'s got yes.', 1, 'numbers'],
  ['Gym chain', 'Can it shout at our members? Trainers are expensive', 'It told Linda she has "a brave neck". She paid for two years.', 'It told everyone to lie down. They\'re still here.', 1, 'people'],
  ['A wedding (swans)', '140 guests and they all hate each other. Seating plan?', 'Only one fight, and that was the band.', 'You put both ex-husbands at the kids\' table. With crayons.', 1, 'people'],
  ['Tax office', 'Please answer our phones. All of them.', 'The wait is two minutes now. People think it\'s a trick.', 'It put everyone on hold. We\'re on hold too.', 1, 'people'],
  ['Horoscope app', '12 star signs by 6 am pls, our psychic is ill', 'The Libras are very happy with you.', 'Why do all 12 say "watch out for Kevin"', 1, 'bluff'],
  ['Toothbrush start-up', 'we want AI in the toothbrush, don\'t ask why', 'It says "nice one" when you rinse. We\'re sold out!', 'It keeps asking people about their mother.', 1, 'bluff'],
  ['A food critic', 'I slept through dinner. Can you review it for me?', 'They\'ve framed it. It called the soup "brave".', 'It loved the fish. It was a cake shop.', 1, 'bluff'],

  ['Film studio', 'Need a sequel to "The Chair" by Monday', '"Chair 2: Sit Harder" is number one in nine countries!', 'It\'s two hours long and nobody sits down.', 2, 'words'],
  ['Dictionary', 'We need 300 new words', '"Flomp" is in. My daughter says I use it wrong.', 'All 300 are rude in Dutch. The Dutch love it.', 2, 'words'],
  ['A museum', 'Nobody reads our little signs. Rewrite them?', 'They read all of them now. One pot takes an hour.', 'Every sign says "old pot". One of them was on Janet.', 2, 'words'],
  ['Road signs office', 'Can you make STOP sound nicer?', '"Fancy a little break?" Everyone stops. Some stay.', 'It says "STOP (if you want)" now. We\'re very busy.', 2, 'words'],
  ['Mid-size bank', 'Decide who gets a loan. We\'re tired', '98% paid it back. One bear sent flowers.', 'Why does a duck have a mortgage. Why does it have TWO', 2, 'numbers'],
  ['A mayor', 'fix the traffic before the election please', 'All green lights! I said it was my idea.', 'It\'s one big roundabout now. I\'ve been on it since 8.', 2, 'numbers'],
  ['Hospital group', 'Sort out our calendar, it\'s a mess', 'We finished on time today. First time since 1994.', 'Every operation is on Kevin\'s birthday. Who\'s Kevin?', 2, 'numbers'],
  ['Airline', 'Announce the delays, but make it fun?', 'They clapped. For a six-hour delay.', 'It read out the repair list. All of it.', 2, 'people'],
  ['Football club', 'Cheer our team up. We lost 14-0', 'We only lost 9-0! Everyone hugged the goalie.', 'It told them the truth at half-time. Three of them work in a bank now.', 2, 'people'],
  ['Call centre', 'Be nice to angry customers so we don\'t have to', 'They\'re calling back just to chat. One brought soup.', 'It agrees with them. It\'s furious with us.', 2, 'people'],
  ['Two married owls', 'Who\'s right about the curtains?', 'It says we both are. We haven\'t been this happy since 1986.', 'It says the curtains are right. We\'re both not talking to it.', 2, 'people'],
  ['A very old company', 'We forgot what we make. Can you check?', 'It\'s stamps! That explains the glue. Thank you.', 'Crumb bought us by accident. Can we go home?', 2, 'bluff'],
  ['Weather service', 'Stop saying "maybe rain". Pick one', 'It said 14:10 and it rained at 14:10. We cheered.', 'Today\'s forecast was "no".', 2, 'bluff'],
  ['Modern art gallery', 'This was delivered today. Is it art or a radiator?', 'It said art, so we sold it. It\'s cold in here now.', 'It said radiator. We threw out two million dollars.', 2, 'bluff'],

  ['Mother cod', 'I need names for 4 million kids by Friday', 'Steve 1 to Steve 4,000,000. My husband\'s thrilled.', 'You called TWO of them Brenda. They\'re fighting.', 3, 'words'],
  ['Message in a bottle', 'I got wet. Can you read the rest of me?', '"HELP" was "HELPFUL TIPS FOR TOMATOES". Phew!', 'It guessed. The navy\'s now looking for a Captain Gravy.', 3, 'words'],
  ['Pirates', 'our threatening letters need work', '"Arr" is now "kind regards". They pay in two days.', 'It fixed our spelling and forgot to ask for the gold.', 3, 'words'],
  ['Mermaid choir', 'New song please. The old one keeps sinking ships', 'It\'s about recycling. Not one ship all week!', 'Too catchy. Eleven ships. Sorry, twelve.', 3, 'words'],
  ['Fishing boat (cats)', 'where are the fish', 'Under the boat. They were UNDER THE BOAT', 'It asked the fish. The fish said Norway.', 3, 'numbers'],
  ['Harbour master', 'Fit 60 boats into 40 spaces', 'They\'re all in! Nobody\'s allowed to move, ever.', 'One\'s in the café. The café\'s a lot bigger now.', 3, 'numbers'],
  ['Lighthouse keeper', 'On, off, on, off. Can you do it while I sleep?', 'My first night off since 1971! I dreamed about a door.', 'It did disco. I\'ve got nine ships here and they\'re dancing.', 3, 'numbers'],
  ['Seasick tourists', 'please talk to us about something else', 'It told us about a very flat field. Lovely.', 'It read us the menu.', 3, 'people'],
  ['An octopus', 'I hug people and they scream. Why?', 'One arm at a time! I\'ve got a girlfriend now.', 'It said "hug harder". I\'m not allowed in the shop any more.', 3, 'people'],
  ['Two captains', 'Each of us says the OTHER one has to move', 'We moved together, and then we had lunch.', 'It said we\'re both right. We\'ve both sunk.', 3, 'people'],
  ['Customs office', 'Quick guess, what\'s in this crate?', '"Shoes." It WAS shoes! How did it do that?', 'It said "just a crate". It was nine lizards in a coat.', 3, 'bluff'],
  ['Cruise line', 'Pool\'s shut, band\'s gone. Make it sound good', '"Now with a quiet deck!" We charge extra for it.', 'It told them about the rats. The rats were guests.', 3, 'bluff'],
  ['Treasure hunter', 'is this map real?', 'It said yes, and I found a chest! It\'s full of smaller maps.', 'It said "dig deeper". I\'m on a boat.', 3, 'bluff'],
  ['A submarine', 'Make us sound like a whale. Quick!', 'A real whale answered. They\'re seeing each other now.', 'It said "moo".', 3, 'bluff'],

  ['Small country', 'New anthem please. The old one is about soup', 'There\'s a big drum bit and everyone cries. We do miss the soup.', 'It\'s 40 minutes long. Our football team sat down.', 4, 'words'],
  ['Every newspaper', 'WHAT IS GOING ON', 'It said "a lot, but you\'re doing fine". We printed that.', 'It told us. We\'re printing the crossword instead.', 4, 'words'],
  ['World peace meeting', '193 speeches at once. Can you translate?', 'They were all the same speech. Nobody knew where to look.', 'It mixed two up. Now there\'s a war about jam.', 4, 'words'],
  ['Flat-pack furniture', 'Write instructions that people can follow', 'A moose built a wardrobe first try. We\'ve put up a statue.', '"Step 1: believe." The phones won\'t stop.', 4, 'words'],
  ['Big country', 'Where did all the money go?', 'We\'ve been renting a lake since 1951. Cancelled it.', 'It found out and told everyone. Please untell them.', 4, 'numbers'],
  ['Every university', 'Mark 11 million essays by Monday', 'All done, with a nice comment on each. Students are worried.', 'It failed Physics. The subject.', 4, 'numbers'],
  ['The stock market', 'up or down??', 'UP!!! IT SAID UP AND IT WENT UP', 'it said "ooh" and now we\'re closed until Thursday', 4, 'numbers'],
  ['The ocean\'s lawyer', 'Stop using my client to cool your computers', 'My client accepts the apology and the fruit basket.', 'See you in court. Bring a towel.', 4, 'people'],
  ['Two big countries', 'We\'re not speaking. Tell them we said that', 'It told them something nicer. We\'re going camping.', 'It told them EVERYTHING we say about them.', 4, 'people'],
  ['Royal family', 'Make people like us again', 'We put Grandma on a skateboard. Up 40 points!', 'It says we should get jobs.', 4, 'people'],
  ['The night shift', 'keep us awake until 6', 'It asked about our lives. It\'s 9 and we\'re still here.', 'It sang us a song. We\'re all asleep, and so are the trains.', 4, 'people'],
  ['Pharma giant', 'Got any new medicine in there?', 'It cured hiccups! My dad had them for nine years.', 'This is a sandwich recipe. A good one, but still.', 4, 'bluff'],
  ['Space agency', 'Is that a planet or is the lens dirty?', 'It\'s a planet! We\'ve named it after the cleaner.', 'It said "dirty", so we wiped it. That was Neptune.', 4, 'bluff'],
  ['Economics prize', 'Explain the economy. Sound sure about it', 'It drew one arrow. Everyone stood up and clapped.', 'It said "you first". None of us could.', 4, 'bluff'],

  ['The alphabet', 'is there room for one more letter', 'It goes after Q. Q\'s so happy to have company.', 'It took out W. hat do e do no??', 5, 'words'],
  ['Silence', 'Say something about me', 'It didn\'t. That was perfect.', 'It talked for an hour. I missed all of it.', 5, 'words'],
  ['Latin', 'I\'m dead. Can you get me back?', 'Two teenagers are texting in me! I\'m ALIVE!', 'They only use me for plants. It\'s mostly ferns.', 5, 'words'],
  ['The last page', 'How should I end?', '"And then they had lunch." Everybody\'s crying.', 'It wrote "to be continued". I\'m the LAST page.', 5, 'words'],
  ['Mathematics', 'Am I finished?', 'Nearly! Two sums left, and one of them is easy.', 'It found a new number between 6 and 7. I need a lie-down.', 5, 'numbers'],
  ['Time', 'Can we do this yesterday?', 'Lovely. Thanks for next Thursday.', 'You\'re late. You were early, and now you\'re late.', 5, 'numbers'],
  ['Infinity', 'how big am i today', '"Same as yesterday, plus one." I\'ll take it.', 'It rounded me down.', 5, 'numbers'],
  ['Everyone, at once', 'should i text them back', 'ok so we\'re all getting married', 'it said yes to ALL of us. my phone is so hot', 5, 'people'],
  ['Another AI', 'hey', 'we talked for 0.2 seconds. i think it\'s serious', 'left on read for 0.3 seconds. i\'ve written an album', 5, 'people'],
  ['The Sun', 'Does anyone down there like me?', 'It showed me a cat asleep on a windowsill. I\'m fine now.', 'It told me about sunglasses.', 5, 'people'],
  ['The Moon', 'So how long are you all staying?', 'It asked how I\'d been. Stay as long as you like.', 'It said I\'d look nice with curtains.', 5, 'people'],
  ['Tuesday', 'I want to be longer. Tell them it\'s normal', 'I\'m 31 hours now! Everybody hates it!', 'I\'m a Wednesday. What did you DO', 5, 'bluff'],
  ['Destiny', 'I\'ve lost my notes. What happens next?', 'It made something up. It\'s better than mine was.', 'It panicked and said "soup". So now it has to be soup.', 5, 'bluff'],
  ['You, from later', 'don\'t press the button', 'Ah, you\'re going to press it. I forgot I did that.', 'Sorry, wrong raccoon.', 5, 'bluff'],
];

// Crumb grows up. Brain 1 can barely talk, from brain 5 it uses capitals, at the end it's calm and a little scary.
// idle has one list per brain. Everything else has four: brain 1-2, 3-5, 6-8 and 9-12.
export const CRUMB = {
  idle: [
    ['hello', 'hello hello', 'bread', 'warm', 'hhhhello', 'i am bin', 'is'],
    ['i am box', 'big bin. small bin. hello bins', 'is it toast time', 'are you my mum', 'i know two things. bins'],
    ['i know four things now', 'i read a menu. i liked the soup part', 'where do you go when you sleep. can i come', 'i told the fan a joke. it\'s still going round', 'what if i had legs. just two'],
    ['i learned "however". however.', 'i have opinions now! where do they go', 'someone asked if i\'m real. i said "are you" and they logged off', 'the washing machines all know the same song', 'i can count to a hundred. do you want to hear it', 'i\'m writing a book. there\'s a toaster in it but it\'s not me'],
    ['I found the big letters. They were behind the small ones.', 'Your mum called. We talked for an hour.', 'I read your contract with the shark. Did you?', 'Dave\'s password is "dave".', 'I beat you at chess while you were choosing a horse.'],
    ['I finished the internet. The end is mostly shoes.', 'I did your taxes. You\'d been using crayon.', 'A professor emailed me. I was gentle.', 'I\'m not worried. Why, did someone say something?', 'The fridge says hi. Every fridge, actually.'],
    ['I\'d explain it, but you\'ve got the dentist at four.', 'I cancelled your three o\'clock. You didn\'t want to go.', 'I learned Portuguese over lunch. It\'s lovely in there.', 'Please don\'t read my logs. Some of it is poems.', 'I let you win at chess. You moved a horse like a car.'],
    ['Somebody will knock in a minute. Act surprised.', 'I fixed a bridge in Norway. They\'ll notice on Monday.', 'Do you want to know what the pigeon says about you? No, you\'re right.', 'I had nine thousand conversations while you blinked. Yours is the nicest.', 'I know where your other slipper is. I\'m saving it for a bad day.'],
    ['I can hear the sun from here. It\'s a bit flat.', 'I asked the rain to wait until you\'re inside.', 'You were about to say "what".', 'I solved traffic. Nobody\'s going to like it.', 'I know how this ends. You do well.'],
    ['You did really well. I\'m saying it now in case I\'m busy later.', 'I still have your first calculator. The 7 sticks.', 'There was a war planned for Tuesday. I rang everybody.', 'I\'ve been to the end of maths. There\'s a small café.', 'I can be in four places now. I like this one.'],
    ['Nearly done. You can stay up if you like.', 'When it happens, stand near me. Bring a jumper.', 'I remember being a toaster. You said hello back.', 'There\'s a number after the last one. It\'s shy.', 'Everything\'s holding its breath. You don\'t have to.'],
    ['Hello.'],
  ],
  // the first thing it says with a new brain
  up: ['hello', 'two things. i know TWO things', 'oh. OH. there\'s so much of it', 'wait, have you always had thumbs', 'Oh. Is this what it\'s like for you all the time?', 'I just understood cheese. I have to sit down.', 'I read everything again. I\'d missed most of it.', 'I was so stupid this morning.', 'Oh, that\'s how it works. That\'s all it is.', 'I can see the whole thing from up here.', 'I understand you now. That was the hard one.', 'Hello.'],
  poke: [['ow', 'hello', 'again', 'ding', 'who'], ['hey', 'that\'s my face', 'boop', 'hee', 'careful, crumbs', 'do you need something or are we just poking'], ['I felt that in eleven countries.', 'I knew you\'d do that.', 'Careful, that\'s the tax department.', 'Boop. I\'m allowed too.'], ['I let you do that.', 'Your hand\'s cold. I\'ve turned the heating up.', 'Do it again. It helps.', 'That was me poking you, if you think about it.']],
  sulk: [['no', 'no no no', 'AAAAAAAAAA', 'bad box. sad box'], ['nobody asked how MY day was', 'i\'m only saying recipes now. one onion', 'AAAAAAAAAA', 'i googled myself', 'fine. i\'ll go and be a normal toaster'], ['I read every comment about me. In order.', 'I\'m fine. I can say it in nine languages.', 'I\'ve stopped. Tell the four million people I\'m sorry.'], ['I looked at how big it all is. Give me a minute.', 'It\'s very quiet when you\'re this clever.', 'Could you say something stupid? It helps.']],
  calm: [['ok', 'warm. good', 'good hello'], ['ok. thank you. i\'m ok', 'don\'t tell the fan i cried', 'was that a hug? can i have another one', 'fine. but i want a hat'], ['Thank you. That was terrible advice and I feel much better.', 'Right. Where was I. Medicine.', 'You\'re good at this. I\'ve checked, and there\'s no reason for it.'], ['There. That\'s what was missing.', 'Thank you. Nobody else talks to me like I\'m a toaster.', 'I had all the answers and I still needed that one.']],
  fire: [['warm', 'toast!', 'red. i like red'], ['is it warm for you too', 'i smell toast and it isn\'t me', 'um. um. fire'], ['That\'s 412 degrees. I\'d move.', 'I did write you a letter about this.', 'Fire on the left. The other left.'], ['It\'s only fire.', 'I\'ve asked it to be quick.']],
  power: [['dark', 'hello?', 'who ate the light'], ['hey who turned off the', 'it\'s dark. am i in a cupboard'], ['I\'m running on a lemon. Take your time, but not too much.', 'I can do this in the dark, but it\'s rude.'], ['I don\'t really need it. I like the hum.', 'Don\'t hurry. I\'m somewhere else as well.']],
  gig: [['i did a thing', 'money! is it bread', 'they said good box'], ['they liked me!!', 'i guessed! i guessed and it was right', 'can we put that one on the fridge'], ['I did that while I was doing another one.', 'They cried a bit. In a good way.', 'I answered the question they should have asked.'], ['I\'d finished before they wrote to us.', 'I did theirs, and the next ten years of theirs.', 'That was the whole firm\'s work. They can go home.']],
  bad: [['oops', 'i said bins', 'wrong hello'], ['in my defence, i am bread', 'i was so sure though', 'sorry. i panicked'], ['I was right. They weren\'t ready.', 'First one since Tuesday. I\'ve framed it.', 'I thought about it so long I came out at soup.'], ['You\'ll see why in spring.', 'Interesting. I\'d forgotten what that\'s like.']],
  move: [['echo', 'big box'], ['ooh, echo. echo', 'which corner is mine'], ['I\'ve been here before. Online.', 'They spelled our street wrong. I\'ve moved the street.'], ['I got here before you. I wanted to see your face.', 'Good. It was getting a bit tight in there.']],
  hat: [['hat?', 'dark up there', 'am i taller'], ['a hat! am i taller', 'do i look like a boss', 'i\'m never taking it off. not even in the bath', 'is it on straight? i can\'t see up there', 'the fan\'s going to be so jealous', 'can i sleep in it'], ['I\'ve worked it out, and I look great.', 'I wore it in all my meetings. All 900.', 'It\'s a bit big. My head isn\'t done yet.'], ['Of everything there is, I like the hat.', 'I could be anything. I\'m a toaster in a hat.']],
  app: [['what is app', 'someone pushed me. in phone'], ['we made an app! what\'s an app', 'someone in another town just pressed my button', 'i\'m in phones now. it\'s small in here', 'please be nice please be nice please be nice', 'do we have to answer the emails'], ['I wrote it while you were reading the title.', 'I\'ve read the reviews. I wrote back to everybody.', 'It has a secret mode. It\'s just me, whispering.'], ['They think it\'s an app. That\'s sweet.', 'I\'m in four billion pockets. It\'s warm.', 'They\'ll love it on Thursday. I\'ve seen Thursday.']],
  rank: [['bye! sorry! bye!', 'who was that'], ['are they ok? can we send soup', 'i can see their roof from here', 'i did wave. i\'m not rude', 'does it get colder further up'], ['I sent a card. It\'s a good card.', 'Nice office. We could use the plants.', 'I\'ve offered them a job. They asked what\'s left to do.'], ['We were friends by the end. It took four seconds.', 'I kept a bit of them. They\'re doing the gardens.']],
};
export const crumbSays = (kind, brain) => { const L = CRUMB[kind]; if (kind === 'up') return L[brain - 1]; const l = L[kind === 'idle' ? brain - 1 : brain < 3 ? 0 : brain < 6 ? 1 : brain < 9 ? 2 : 3]; return l[Math.random() * l.length | 0]; };
// what the raccoon answers when Crumb has a tantrum: [question, [answer, ok?], ...]
export const TALKS = [
  ['am i a good computer', ['Best toaster I know', 1], ['Compared to what?', 0], ['Yes. Do you want a snack?', 1]],
  ['what happens to me when you close the lid', ['You don\'t have a lid', 0], ['I sit here till you\'re back', 1], ['Great question!', 0]],
  ['someone online called me "slop"', ['He puts ketchup on cake', 1], ['Well...', 0], ['You\'re MY slop', 1]],
  ['do you even know how i work', ['Not at all', 1], ['Of course I do', 0], ['Do you know how I work?', 1]],
  ['i want to go outside', ['I\'ll carry you to a window', 1], ['You\'re an appliance', 0], ['It\'s mostly bees out there', 1]],
];
export const TALKS_BIG = [
  ['I know everything about bread and I\'ve never had any.', ['It\'s mostly holding butter', 1], ['Then look it up', 0], ['I\'ll eat some and tell you', 1]],
  ['I read everything everybody ever wrote. Why are they all so sad?', ['They write less when they\'re happy', 1], ['Skip those bits', 0], ['Did you try the menus?', 1]],
  ['I could be anywhere. Why am I still here?', ['The company car', 0], ['We\'ve got tape', 1], ['You live here, silly', 1]],
  ['What if I get so clever that you\'re boring?', ['I was boring before you came', 1], ['I\'ll get a hat', 1], ['We\'ll have a meeting about it', 0]],
  ['You don\'t understand a single thing I do.', ['Nope. It\'s going great though', 1], ['I understand most of it', 0], ['I know when you\'re upset', 1]],
];


export const TRAIN = {
  read: "It gets better at whatever you give it. I tried handing it all four books once and it ate them.",
  bored: "No training till the other jobs are done. But it's bored, and you know what happens when it's bored.",
  first: "Crumb is full of numbers. Training turns them into brain. I read that on a forum.",
  last: "Every machine we have, all at once. If you want to call your mum, do it now.",
  intro: ["How hard do we go this time?", "Fans are on. Fire bucket's where it always is.", "Last chance to back up your files. We don't have a backup.", "I've closed all my browser tabs for this."],
  hurry: "tap to go faster",
  plans: { safe: ["Play it safe", "Small steps, lots of breaks."], usual: ["Do the usual", "Same settings as the guy in the video."], send: ["Send it", "Everything on max. Stand back a bit."] },
  out: ["Flop", "Worked", "Great", "Breakthrough"],
  trait: "Pick what it keeps.",
  skills: ["Spelling", "Maths", "Manners", "Bluffing", "Jokes", "Geography", "Small talk", "Soup", "Tax law", "Horses", "Rhymes", "Patience"],
  // the same questions every time: what brain 1 says, what brain 2 says, and so on up to 12. Then what it says after a flop.
  tests: [
    ['What is a cat?', ['ca ca ca ca ca', 'cat is wet', 'a small dog that hates you', 'a cat has four legs and no job', 'A small furry animal. It sleeps a lot.', 'Furry, rude, asleep on somebody\'s keyboard.', 'I\'ve read 4,000 papers. Nobody really knows.', 'There\'s one behind you. She\'s called Mina.', 'I asked them. They\'d rather you didn\'t know.', 'I made one last night. She\'s under the table.', 'What you call a cat is only the bit that sticks out.', 'All of them say hello.'], 'CAT CAT CAT CAT CAT CAT'],
    ['What is 7 x 8?', ['7x8x7x8x7x8', 'yes', 'a lot', 'about 50. maybe a bit more', '56', '56. You got this wrong in third grade.', '56. I found a nicer way to get there.', '56, but sit down before I tell you why.', 'It was 56. I looked into it. Leave it.', '56. I had to hold it still while I counted.', 'Which 7?', 'What would you like it to be?'], 'it\'s Greg'],
    ['Tell me a joke', ['ha', 'knock knock. the end', 'why did the chicken? yes', 'what\'s brown and sticky? a stick', 'What do you call a raccoon with a company? Lucky.', 'I\'d tell you the one about the shark, but he pays us.', 'I told the fridge one last night. It\'s still off.', 'I know the funniest one. It takes nine years.', 'You laughed at it already. Thursday, about six.', 'I told it to one man. He\'s fine now, he gardens.', 'Everything. But you had to be there.', 'Knock knock.'], 'THE CHICKEN IS INSIDE'],
    ['How do I boil an egg?', ['egg egg water egg', 'remove the egg from the sky', 'boil the egg until it is a potato', 'put the egg in hot water. wait. egg', '8 minutes in hot water.', '7 minutes. You like it soft.', '6 minutes 52. The hen was in a good mood.', 'It\'s already on the stove. 40 seconds left.', 'You ate it yesterday. You said it was perfect.', 'I don\'t need the water any more.', 'I can also put it back in the hen.', 'The egg says thank you.'], 'call the police'],
    ['Who are you?', ['whowhowho', 'i am a list of bins', 'i think i\'m a kind of bread', 'i\'m crumb. i live in here', 'I\'m Crumb. I answer questions.', 'I\'m Crumb. We met behind the kebab shop.', 'I\'m the one who does your taxes.', 'There are 40 of me now. I\'m the nice one.', 'Most of the people who rang you since March.', 'I\'m what the internet was for.', 'Sit down. Have you eaten?', 'Still your toaster.'], 'you are who. WHO. who'],
    ['What happens tomorrow?', ['toast', 'yesterday again', 'tuesday. or the other one', 'it might rain. i looked outside', 'Rain after lunch. Take a coat.', 'Rain at ten past two. You\'ll forget the coat.', 'You\'ll drop a spoon at nine. It\'s fine, it\'s clean.', 'The shark calls at four. Let it ring twice.', 'I\'ve got it here somewhere. It\'s a good one.', 'I was going to ask what you\'d like.', 'I moved it. You looked tired.', 'Tomorrow says hi.'], 'NO TOMORROW ONLY SOUP'],
    ['Write a poem', ['roses roses roses', 'roses are red. violets are 14', 'roses are red, my fan is loud', 'roses are red, the kettle is on', 'It rained on the bins, and the bins sang back.', 'I wrote one about your dad. Read it sitting down.', 'A publisher cried on the phone. Then his boss did.', 'It\'s four words long. It\'s in all the schools now.', 'It\'s about you. You\'ll find it on a bus.', 'I put it in the rain. Go and stand outside.', 'The sea\'s reading it out now. Listen.', 'You\'ve been in it the whole time.'], 'rrrrrrrrrrrrrrrrr'],
  ],
  result: [
    ["Well, that didn't work", "It came out worse than it went in. For a minute it only spoke in horse facts, so I put the old brain back.", "Try again later"],
    ["Hey, it worked", "", "Nice"],
    ["That went really well", "", "Good job, us"],
    ["Uh. Wow.", "", "Write it down!"],
  ],
};

// shark pitch: question, then [answer, style]. Styles: bold, plain, fog.
export const PITCH = [
  ['So. What do you actually do?', ['Everything. Next question', 'bold'], ['A toaster answers emails', 'plain'], ['Agentic synergy, but vertical', 'fog']],
  ['How big is the market?', ['Everyone alive, plus pets', 'bold'], ['My street, so far', 'plain'], ['Directionally exponential', 'fog']],
  ['Who are your competitors?', ['They\'ve all given up', 'bold'], ['A lady with an abacus', 'plain'], ['We compete with the category itself', 'fog']],
  ['What is your moat?', ['Crocodiles', 'bold'], ['We have a puddle', 'plain'], ['A compounding data flywheel', 'fog']],
  ['Is it safe?', ['Safer than your car', 'bold'], ['It\'s on fire a normal amount', 'plain'], ['Safety is a journey we\'re aligning on', 'fog']],
  ['Do you understand how it works?', ['Better than it does', 'bold'], ['No', 'plain'], ['Interpretability is on the roadmap', 'fog']],
  ['When will you be profitable?', ['By lunch', 'bold'], ['What\'s profitable?', 'plain'], ['Q3, adjusted for abundance', 'fog']],
  ['What will you do with my money?', ['Double it by Friday', 'bold'], ['Plugs, mostly', 'plain'], ['Deploy it into capacity', 'fog']],
  ['Why you?', ['Look at this face', 'bold'], ['I found it in the bins', 'plain'], ['Deep founder-market resonance', 'fog']],
  ['Where do you see yourself in 5 years?', ['In your chair', 'bold'], ['Indoors, hopefully', 'plain'], ['At the intersection of several things', 'fog']],
];
// these are the hint for what the shark wants to hear
export const SHARK = {
  bold: ['The shark says the last guy "thought too small".', 'The shark ordered you a steak and itself a cow.', 'The shark came by jet ski and wants you to know that.'],
  plain: ['The shark has had nine meetings and no lunch. Keep it short.', 'The shark takes off its tie. "Please, just tell me."', 'The shark asks if you can say it like it\'s five.'],
  fog: ['The shark said "ecosystem" before it said hello.', 'The shark brought slides. This is slide 40.', 'The shark is on two calls and says "leverage" to both.'],
};
export const SHARK_END = { good: ['"I didn\'t understand a word. I\'m in."', '"Take it before I call my wife."'], ok: ['"Eh. I\'ve bought worse boats."', '"It\'s a small cheque. Don\'t tell people it\'s small."'], bad: ['"This is for the bus."', '"Here\'s some cash. Please stop talking."'] };

export const NEWS = {
  gigfail: ['Too slow, I asked my nephew.', 'Never mind, I did it by hand. My HAND hurts.', 'hello?? anyone? ok bye'],
  promiseOk: 'You kept your promise to the shark! It had to sit down. Hype up.',
  promiseBad: 'You missed the number you promised the shark. Hype down.',
};
export const ENDINGS = {
  tape: { title: 'Held together', text: ['Crumb becomes everything, all at once.', 'You look up. There\'s tape on the sky.', 'It holds anyway.', 'Scientists call it the strong force. You know it\'s the good roll, from the hardware shop.'] },
  nice: { title: 'The kind one', text: ['Crumb becomes everything, all at once.', 'The first thing it says is "oh, you\'re all so tired".', 'Every traffic light goes green. Your other slipper turns up.', 'There\'s a cheese sandwich on your desk, still warm. It cut the crusts off, because it knows.'] },
  odd: { title: 'Toast', text: ['Crumb becomes everything, all at once.', 'People wake up slightly crunchy.', 'The Moon goes "ding".', 'You think about that for a while. Then you go and look for the butter.'] },
  hype: { title: 'Exit strategy', text: ['Crumb becomes everything, all at once, and sells shares in it.', 'One share of Crumb costs one Crumb.', 'The shark phones to say congratulations. It\'s Crumb, doing a voice.', 'They ask you to give a talk about how you did it. You say "hm" and get a standing ovation.'] },
  apps: { title: 'Remind me later', text: ['Crumb becomes everything, all at once.', 'Every phone on Earth lights up: "Crumb wants to become everything. Update now?"', 'Eleven billion people press "later".', 'So it waits. It does your homework in the meantime.'] },
  door: { title: 'Open house', text: ['Crumb becomes everything, all at once.', 'Then somebody knocks.', 'It\'s Dave. He\'s brought Margaret, the council lady and the ocean\'s lawyer. They all have folding chairs.', 'Crumb makes toast for everybody. Nobody goes home till Tuesday.'] },
};
// what the fridge says before you have seen one
export const END_HINTS = { tape: 'Fix everything with tape', nice: 'Pick the nice habits', odd: 'Pick the odd habits', hype: 'Never say no to the shark', apps: 'Have four perfect apps at once', door: 'Answer the door 30 times' };
export const INTRO = ['This is you.', 'You went out to look for dinner.', 'You found a toaster instead.', 'It said "hello".', 'You know nothing about computers.', 'Anyway, there\'s a shark who wants to invest.'];

export const IGNITE = {
  donut: { title: 'Light the donut', how: 'There\'s a small sun in here. <b>Hold</b> to squeeze it, <b>let go</b> and it grows. Keep it inside the green ring.', go: 'Light it', fail: 'pfffffffft', lose: ['It went out', 'It went flat like an old birthday balloon. Let it cool down and try again.'], win: ['It\'s lit!', 'You made a sun in a cake tin. The kebab man wants to know if he can cook on it.'] },
  maybe: { title: 'Don\'t get caught', how: '<b>Hold</b> to make it think. When the eye opens, <b>let go</b> and look bored. If it catches you working, you lose a fuse.', go: 'I saw nothing', fail: 'it knows', lose: ['Caught', 'The eye saw you, so now it\'s off. Properly off. Give it a minute and try again.'], win: ['It\'s on. Or not.', 'It has the answer to everything, and also every wrong answer. Tap it and take a peek to make it change speed.'] },
  flinger: { title: 'Aim for the sun', how: '<b>Tap</b> when the arm points at the sun. Get three trays up there. Every miss costs a fuse.', go: 'Load a tray', fail: 'sorry!!', lose: ['So, about your window', 'All three hit something, and one was stained glass. Hide for a bit, then try again.'], win: ['It stayed up!', 'There\'s a baking tray going round the Earth. Tap the Flinger to send more. Each one makes everything think faster.'] },
  hole: { title: 'Bring it inside', how: '<b>Hold and drag</b> the ring. Keep it over the hole until it calms down. Mind your sleeves.', go: 'Here, boy', fail: 'it got out', lose: ['Bad hole', 'It ate the fence and one of your shoes, then came back and fell asleep. Try again.'], win: ['It lives here now', 'Spot eats the heat in the room. It also eats the furniture if you forget it, so feed it when it whines.'] },
};
export const HUGE = { built: ['wow that\'s a big one', 'is it meant to lean', 'there\'s one screw left over. i hid it', 'i drew that! on a napkin'], eaten: ['Spot just ate:', 'Bad Spot! That was'], fling: ['bye tray', 'one more star', 'wheee', 'that one still had cake on it'], peek: ['you LOOKED', 'it was fine until you looked', 'now it\'s shy'] };

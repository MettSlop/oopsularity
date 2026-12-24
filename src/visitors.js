// Somebody knocks. You choose, something happens.
// opts: say = button. yes = [what happens, effects]. With skill (Crumb tries) or p (plain luck) there is also a no.
// effects: cash (minutes of income), hype, users, xp, chart (points), skill, tape, broken, gift, nice, odd, then (comes back later)
// later: only turns up because an earlier visit asked for it with then.
export const VISITS = [
  // ---- Dave, a mole ----
  { id: 'dave_mole', who: 'dave', from: 1, to: 6, text: `A mole in a cardigan holds up a photo of himself. "Is this mole normal?" asks Dave. He's been to three doctors and they all laughed.`, opts: [
    { say: `Tell him he looks great`, yes: [`He smiles so hard that his glasses fall off. He says he'll be back.`, { hype: 5, nice: 1, then: 'dave_laptop' }] },
    { say: `Let Crumb take a look`, skill: 'people', yes: [`"very normal," says Crumb. "top ten mole." Dave tells his whole street.`, { hype: 12, then: 'dave_laptop' }], no: [`"i need more pictures," says Crumb. Dave's got hundreds. Crumb has to look at all of them.`, { xp: .15, then: 'dave_laptop' }] },
    { say: `Charge him a doctor's fee`, yes: [`He pays in small coins and says thank you twice. You feel rich and a bit sick.`, { cash: 1.5, odd: 1, then: 'dave_laptop' }] } ] },
  { id: 'dave_laptop', who: 'dave', from: 7, to: 13, later: 1, text: `Dave's back with an old laptop. There's a sticker over the camera. "You inspired me!" he says. "I'm making my own AI. How do you start?"`, opts: [
    { say: `Teach him all you know`, yes: [`It takes four minutes. Crumb was listening and learned more than Dave did.`, { xp: .2, nice: 1, then: 'dave_soup' }] },
    { say: `Sell him an old calculator`, yes: [`He pays far too much and carries it home like an egg.`, { cash: 2, odd: 1, then: 'dave_soup' }] },
    { say: `Tell him it's very hard`, yes: [`He writes "very hard" in his notebook and tells people how wise you are. Then he starts anyway.`, { hype: 8, then: 'dave_soup' }] } ] },
  { id: 'dave_soup', who: 'dave', from: 13, to: 23, later: 1, text: `DaveAI is on the Chart now, and Dave's at the door with a pot. "Are we enemies?" he asks. "I brought soup, in case we're not."`, opts: [
    { say: `Eat the soup together`, yes: [`It's potato. You talk until two in the morning, and he shows you how his laptop does it.`, { cash: -.5, xp: .2, nice: 1, then: 'dave_party' }] },
    { say: `Let Crumb and DaveAI chat`, skill: 'people', yes: [`They get on so well that DaveAI sends its users over to say hi.`, { users: .2, then: 'dave_party' }], no: [`They talk for nine hours about the word "the". No other work gets done.`, { cash: -1.5, then: 'dave_party' }] },
    { say: `"Yes. Enemies."`, yes: [`He shakes your hand and wishes you a good war. The papers love it.`, { chart: 8, hype: 8, odd: 1, then: 'dave_party' }] } ] },
  { id: 'dave_party', who: 'dave', from: 26, to: 35, later: 1, text: `Dave's on the video phone. It's his birthday, and he booked a table for twelve. "It's just me so far," he says. "The bread's nice, though."`, opts: [
    { say: `Stop work. Everybody goes`, yes: [`The goose sings. Dave cries into his soup. You get home at four and nobody's sorry.`, { cash: -2.5, hype: 14, nice: 1 }] },
    { say: `Send a very big cake`, yes: [`It's too big for one mole, so he shares it with the next table. Then with the next one. Now there are twelve of them.`, { cash: -1, hype: 6, nice: 1 }] },
    { say: `Invite all of Crumb's users`, yes: [`Four thousand strangers turn up. Dave shakes every hand. DaveAI's doing very well today.`, { users: .2, chart: -6, hype: 8 }] } ] },

  // ---- Margaret, a tortoise, and Uncle Raymond ----
  { id: 'gran_poem', who: 'gran', from: 3, to: 9, text: `A tortoise with a perm puts her handbag down. "My husband gave me a poem," says Margaret. "Raymond can't even spell 'orange'. So who wrote it?"`, opts: [
    { say: `"It was all Raymond"`, skill: 'bluff', yes: [`She looks at you for a long time. "If you say so, dear." Raymond pays you to keep quiet.`, { cash: 2, then: 'gran_boat' }], no: [`"Then YOU spell orange," she says. You can't. She tells the whole bingo hall.`, { hype: -6, then: 'gran_boat' }] },
    { say: `Tell her the truth`, yes: [`She likes that. Now she'd like one to send back to him, and it should be ruder. Crumb learns new words.`, { xp: .2, nice: 1, then: 'gran_boat' }] },
    { say: `Sell her a poem as well`, yes: [`She pays in mints and real money. "It has to rhyme with Raymond," she says. Crumb's still trying.`, { cash: 1.5, hype: 3, then: 'gran_boat' }] } ] },
  { id: 'gran_boat', who: 'gran', from: 10, to: 18, later: 1, text: `"Raymond's bought a boat," says Margaret. "He can't swim. He gets seasick in the bath. Please talk him out of it."`, opts: [
    { say: `Send Crumb to talk to him`, skill: 'people', yes: [`He sells the big boat and buys a small one. Margaret calls that a win and pays you.`, { cash: 3, then: 'gran_sea' }], no: [`Raymond's better at this than Crumb. You now own a third of a boat.`, { cash: -2, hype: 6, then: 'gran_sea' }] },
    { say: `Tell her to go with him`, yes: [`She's quiet for a bit. Then she asks which hat goes with a boat.`, { hype: 9, nice: 1, then: 'gran_sea' }] },
    { say: `Sell Raymond a "sat nav"`, yes: [`It's a phone in a jar. He's delighted. She isn't speaking to you.`, { cash: 2.5, hype: -5, odd: 1, then: 'gran_sea' }] } ] },
  { id: 'gran_swim', who: 'gran', from: 14, to: 18, text: `Margaret's here with a swimming cap and four friends. "We've got tickets for Thursdays," she says. They really do. The tickets are from 1996.`, opts: [
    { say: `Let them swim on dry land`, yes: [`Five tortoises do slow lengths over the tiles and one of your cables. The whole town has seen the video.`, { hype: 16, broken: 1 }] },
    { say: `Fill one lane with water`, yes: [`They swim. So do two of your machines. The bingo hall's completely on your side now.`, { broken: 2, users: .25, nice: 1 }] },
    { say: `Buy the tickets back`, yes: [`She bargains like a pirate. You end up paying for the caps too, but she tells people you're a gentleman.`, { cash: -1.5, hype: 7 }] } ] },
  { id: 'gran_sea', who: 'gran', from: 20, to: 24, later: 1, text: `A small boat bumps into the ferry. It's Margaret and Raymond. He's in a captain's hat. They've been going in a circle since Tuesday.`, opts: [
    { say: `Crumb works out the way home`, skill: 'numbers', yes: [`They're home by teatime. Raymond tells everyone he did it by the stars.`, { hype: 12, users: .1, then: 'gran_moon' }], no: [`Crumb had the map upside down. You get a postcard with penguins on it.`, { hype: -6, odd: 1, then: 'gran_moon' }] },
    { say: `Give them a cabin for the night`, yes: [`She cleans the whole deck. He fixes a pump by hitting it. Crumb asks them about 1964 until midnight.`, { cash: -1, xp: .25, nice: 1, then: 'gran_moon' }] },
    { say: `Sell tickets to watch`, yes: [`"The slowest boat race in the world!" It sells out. Raymond gets a whistle and ten percent.`, { cash: 3, odd: 1, then: 'gran_moon' }] } ] },
  { id: 'gran_moon', who: 'gran', from: 31, to: 35, later: 1, text: `The phone rings. It's Uncle Raymond, whispering from a cupboard. "It's sixty years tomorrow," he says. "I need another poem. She's in the kitchen."`, opts: [
    { say: `Crumb writes it`, skill: 'words', yes: [`The boat's in it. Margaret reads it out twice, and Raymond says he's got something in his eye.`, { hype: 18 }], no: [`It rhymes "Margaret" with "carpet" nine times. She says it's her favourite one so far.`, { hype: 8, nice: 1 }] },
    { say: `Help him write it himself`, yes: [`It takes all night and it's one line long. "I'd go in circles with you again." He spelled it all right.`, { xp: .3, nice: 1 }] },
    { say: `Write their names on the Moon`, yes: [`You drive through the dust for hours. You can read it from Earth, if you've got your good glasses on.`, { cash: -2, hype: 20 }] } ] },

  // ---- the kebab man, a walrus ----
  { id: 'kebab_bill', who: 'kebab', from: 4, to: 7, text: `The kebab man has a cable in one flipper and his electricity bill in the other. The bill's four pages long. "Is this your cable?"`, opts: [
    { say: `Pay half of the bill`, yes: [`He shakes your paw and cuts you a slice. He tells every customer about the raccoon who paid.`, { cash: -1.5, hype: 8, nice: 1, then: 'kebab_spit' }] },
    { say: `Crumb writes him a poem`, skill: 'words', yes: [`He reads it twice, then hangs it on the wall next to the prices.`, { hype: 12, then: 'kebab_spit' }], no: [`It rhymes "bill" with "bill". He'd like the money now.`, { cash: -2, then: 'kebab_spit' }] },
    { say: `"What cable?"`, p: .5, yes: [`He looks at it for a while. "Maybe it's mine," he says and goes home. You've got free power for another week.`, { cash: 2, odd: 1, then: 'kebab_spit' }], no: [`He pulls it out. Everything goes dark, and that's how he finds the second cable.`, { cash: -1, broken: 1, then: 'kebab_spit' }] } ] },
  { id: 'kebab_spit', who: 'kebab', from: 11, to: 17, later: 1, text: `The kebab man's here with his old kebab spit on a trolley. "I got a new one," he says. "This one still turns. You like things that turn."`, opts: [
    { say: `Take it, it can make power`, yes: [`It still smells amazing. Every hungry animal in the area knows your address now.`, { gift: 'grill', hype: -3 }] },
    { say: `Sell it and split the money`, yes: [`A museum takes it. You each get half, and he spends his on a hat.`, { cash: 3 }] },
    { say: `Put his menu in your app`, yes: [`You can ask the app about anything, and the answer's often kebab. People don't mind.`, { users: .25, odd: 1 }] } ] },
  { id: 'kebab_moon', who: 'kebab', from: 31, to: 35, text: `There's a van outside. On the Moon. "There's not one kebab up here," says the kebab man. "I looked everywhere." He needs a socket.`, opts: [
    { say: `Give him your best socket`, yes: [`His lights come on, pink and green, and it feels like the old place. One of your machines has gone off.`, { hype: 14, broken: 1, nice: 1 }] },
    { say: `Go into business with him`, yes: [`The grill's taped to two of your servers. Your best customer has nine heads and orders for all of them.`, { cash: 4, tape: 2 }] },
    { say: `"Sorry, we need the power"`, yes: [`He nods and parks further away. You get a lot done. It smells of onions and Crumb doesn't say a word.`, { xp: .25, hype: -5, odd: 1 }] } ] },

  // ---- the council lady, a heron ----
  { id: 'council_form', who: 'council', from: 2, to: 7, text: `The council lady has a form. "Is this a business, a kitchen or a pile of rubbish?" she asks. "You have to tick one."`, opts: [
    { say: `Business`, yes: [`It costs money, but you get a stamp. You show the stamp to everyone you meet.`, { cash: -1.5, hype: 10 }] },
    { say: `Kitchen`, yes: [`She'd like to see you cook something. Crumb makes the most careful toast of its life.`, { xp: .1, hype: 3 }] },
    { say: `Pile of rubbish`, yes: [`That one's free. By evening people are leaving their old laptops at your door.`, { gift: 'laptop', hype: -6, odd: 1 }] } ] },
  { id: 'council_socks', who: 'council', from: 8, to: 13, text: `The council lady has 61 complaints about missing socks. You live in a laundromat. She'd like to look under your machines.`, opts: [
    { say: `Give every sock back`, yes: [`It takes all day. An old badger hugs his sock, and then he hugs you.`, { cash: -1, hype: 12, nice: 1 }] },
    { say: `Crumb finds all the pairs`, skill: 'numbers', yes: [`All 61, plus one that wasn't even missing. People ask if there's an app for that.`, { users: .25, hype: 5 }], no: [`Now every sock's with the wrong sock. That makes 122 complaints.`, { hype: -10 }] },
    { say: `"They keep the servers warm"`, yes: [`She writes down "sock heating" and gives you a green energy grant. Then one of the warm servers starts to smoke.`, { cash: 3, broken: 1, odd: 1 }] } ] },
  { id: 'council_pool', who: 'council', from: 15, to: 19, text: `"This pool has no lifeguard," says the council lady. "It also has no water." She can't decide which one to write down first.`, opts: [
    { say: `Hire a lifeguard`, yes: [`He sits on the high chair and watches the servers all day. He's already saved one.`, { cash: -2, hype: 12, nice: 1 }] },
    { say: `Put some water in`, yes: [`Now it's a proper pool and people come to look. Two of your machines were in the deep end.`, { broken: 2, users: .2 }] },
    { say: `Crumb reads her the rules`, skill: 'words', yes: [`"rule 9," says Crumb. "no water, no fee." She has to give you money back. She's almost smiling.`, { cash: 2.5 }], no: [`Crumb reads out rule 12 by mistake. That's the one with the fine.`, { cash: -2.5 }] } ] },
  { id: 'council_chair', who: 'council', from: 26, to: 30, text: `The council lady's here without her clipboard. "I'm not working today," she says. "I've just never seen a lobby." She's looking at the chairs.`, opts: [
    { say: `Give her the best chair`, yes: [`She sits there for two hours. On her way out she approves something you hadn't even asked for.`, { cash: 2, nice: 1 }] },
    { say: `Ask her to check the wiring`, yes: [`She finds nine mistakes and fixes eight. She never did get to sit down.`, { xp: .25, hype: -4, odd: 1 }] },
    { say: `Offer her a job`, yes: [`Now there's a form for coffee. Everybody complains about the form. Crumb has learned to count from it.`, { cash: -2, skill: 'numbers', hype: -5 }] } ] },

  // ---- the journalist, a magpie ----
  { id: 'press_first', who: 'press', from: 6, to: 12, text: `A magpie with a notepad lands on your desk. "One question for the paper," she says. "Is Crumb going to take over the world?" She's already writing.`, opts: [
    { say: `"No"`, yes: [`RACCOON DENIES EVERYTHING, says the front page. Now people want to know what "everything" is.`, { hype: 10, then: 'press_last' }] },
    { say: `"Yes"`, yes: [`CRUMB WILL RULE US ALL. You're famous. Some of your users have moved to the woods.`, { hype: 22, users: -.15, odd: 1, then: 'press_last' }] },
    { say: `Let Crumb answer`, skill: 'people', yes: [`Crumb asks how her day was, and listens. It's a very kind article.`, { hype: 14, users: .1, nice: 1, then: 'press_last' }], no: [`"what is world," says Crumb. She underlines it three times.`, { hype: -6, xp: .1, then: 'press_last' }] } ] },
  { id: 'press_shiny', who: 'press', from: 15, to: 19, text: `The magpie's asking about your business, but she's looking at your shiniest cable. "Give me that," she says, "and I'll write something lovely."`, opts: [
    { say: `Give her the cable`, yes: [`It's a lovely article. One of your machines can't read it, because it's off.`, { hype: 18, broken: 1 }] },
    { say: `Offer her a spoon`, yes: [`It's a medium spoon, so it's a medium article.`, { hype: 8 }] },
    { say: `Say no`, yes: [`WHAT IS RACCOON HIDING? asks the front page. Thousands of people get your app to find out.`, { hype: -8, users: .3 }] } ] },
  { id: 'press_tape', who: 'press', from: 25, to: 30, text: `The magpie's got a photo of your lab from behind. It's all tape. "That's tomorrow's front page," she says. "Unless you've got something better."`, opts: [
    { say: `Let her print it`, yes: [`People laugh for a week. Then the tape factory calls and wants to be your sponsor.`, { hype: -12, cash: 5 }] },
    { say: `Make up a rival's secret`, yes: [`You say The Orb is just a bowling ball. It isn't true, but now it's in the paper.`, { chart: 12, odd: 1 }] },
    { say: `Take all the tape off tonight`, yes: [`By morning her photo's out of date. So is the left side of the lab.`, { broken: 3, hype: 14, nice: 1 }] } ] },
  { id: 'press_last', who: 'press', from: 32, to: 35, later: 1, text: `The magpie flew all the way to the Moon with the same question. "Is Crumb going to take over the world?" Crumb looks at you. It wants to know too.`, opts: [
    { say: `"No. It's only Crumb"`, yes: [`"That's not an answer," she says, and prints it anyway. People cut it out and keep it.`, { hype: 14, nice: 1 }] },
    { say: `"It already did"`, yes: [`She looks down at the Earth. It does look a bit tidier than before.`, { hype: 22, users: -.1, odd: 1 }] },
    { say: `"Crumb, do you want to?"`, skill: 'people', yes: [`"only if they ask nicely," says Crumb. By dinner time, lots of them have.`, { users: .35, nice: 1 }], no: [`"want is a big word," says Crumb, and the lights go down a little. She leaves quite fast.`, { hype: -10, xp: .25, odd: 1 }] } ] },

  // ---- the hedgehog kid ----
  { id: 'kid_dino', who: 'kid', from: 3, to: 7, text: `A hedgehog kid with a lolly is staring at Crumb. "Does it know about dinosaurs?" It doesn't. Crumb's never even heard of them.`, opts: [
    { say: `Crumb makes something up`, skill: 'bluff', yes: [`"a dinosaur is a big chicken with plans." The kid nods slowly. That's correct.`, { hype: 10, then: 'kid_school' }], no: [`"a dinosaur is a kind of sofa." The kid laughs so hard that the lolly falls into the cables.`, { hype: 5, broken: 1, then: 'kid_school' }] },
    { say: `Read them both a dinosaur book`, yes: [`You do all the voices and no work. Crumb's a bit upset about the ending.`, { cash: -1, xp: .25, nice: 1, then: 'kid_school' }] },
    { say: `"One question, one coin"`, yes: [`You earn six coins and a button. It's quite a good button.`, { cash: 1.5, odd: 1, then: 'kid_school' }] } ] },
  { id: 'kid_school', who: 'kid', from: 14, to: 19, later: 1, text: `The hedgehog kid has a school project called "My Friend Crumb". It's for tomorrow, and it needs a volcano.`, opts: [
    { say: `Crumb does all of it`, skill: 'words', yes: [`Top marks. Now the rest of the class wants a Crumb too.`, { users: .25, odd: 1, then: 'kid_job' }], no: [`It wrote 90 pages about the lolly. The teacher would like to see you.`, { hype: -6, then: 'kid_job' }] },
    { say: `Help, but let the kid do it`, yes: [`Third place! The volcano leans a bit. The kid wears the ribbon to bed.`, { xp: .15, hype: 5, nice: 1, then: 'kid_job' }] },
    { say: `Use a server as the volcano`, p: .5, yes: [`Real smoke! The school gives you a prize and the fire brigade gives you a look.`, { hype: 18, then: 'kid_job' }], no: [`Real fire! The school's fine. The servers aren't.`, { broken: 2, hype: 6, then: 'kid_job' }] } ] },
  { id: 'kid_job', who: 'kid', from: 29, to: 35, later: 1, text: `The hedgehog kid's nearly as tall as you now and has brought a CV. Under "skills" it says "dinosaurs". That's the whole CV.`, opts: [
    { say: `"You're hired"`, yes: [`On day one the kid tells Crumb all about dinosaurs, properly this time. Crumb had saved up a lot of questions.`, { cash: -2, skill: 'people', nice: 1 }] },
    { say: `"What's wrong with our app?"`, yes: [`"It's for old people," says the kid, and fixes it before lunch. You try not to be hurt.`, { users: .35, hype: -4 }] },
    { say: `Pay for dinosaur school`, yes: [`It's a real school and it costs a lot. You get a postcard of a big chicken with plans.`, { cash: -3, hype: 18, nice: 1 }] } ] },

  // ---- the ocean's lawyer, a lobster ----
  { id: 'lawyer_ocean', who: 'lawyer', from: 20, to: 24, text: `A lobster in a tie climbs over the railing. "You're parked on my client," he says. His client is the ocean.`, opts: [
    { say: `Say sorry to the ocean`, yes: [`You lean over and say sorry, and it splashes you. The lobster says that's a yes. His bill comes on Friday.`, { cash: -1.5, hype: 9, nice: 1, then: 'lawyer_dry' }] },
    { say: `Crumb argues the case`, skill: 'words', yes: [`Crumb finds a law from 1603. You're allowed to stay, and you also own a swan. You sell the swan.`, { cash: 3, then: 'lawyer_dry' }], no: [`Crumb calls the ocean "a big puddle" in front of the judge. That night it comes in through the windows.`, { cash: -1.5, broken: 1, then: 'lawyer_dry' }] },
    { say: `Let the ocean use the app`, yes: [`It invites everyone it knows. That's a lot of fish. They all log in wet.`, { users: .35, broken: 1, odd: 1, then: 'lawyer_dry' }] } ] },
  { id: 'lawyer_dry', who: 'lawyer', from: 25, to: 30, later: 1, text: `The lobster's back, without his tie. "I've left the ocean," he says. "Too much pressure." Now he'd like to be YOUR lawyer.`, opts: [
    { say: `Let him write your contracts`, yes: [`Everyone who talks to Crumb now owes you a small fee. They find out on page 80.`, { cash: 5, hype: -10, odd: 1 }] },
    { say: `Send him after the rivals`, yes: [`He takes four of them to court before breakfast. He took one by accident, and that one was guilty.`, { cash: -2, chart: 14 }] },
    { say: `Put him on the front desk`, yes: [`He's lovely with visitors. They just don't want to shake hands.`, { hype: 10, nice: 1 }] } ] },

  // ---- the delivery snail ----
  { id: 'courier_parcel', who: 'courier', from: 2, to: 8, text: `The delivery snail has a parcel for the person who lived here before you. It was posted in 2009. It's heavy, and it's humming.`, opts: [
    { say: `Open it`, p: .6, yes: [`Old phones, all switched on. One has 1,400 missed calls from the same mum.`, { gift: 'phones', odd: 1 }], no: [`Bees. They've been in there since 2009 and they're not in a good mood.`, { broken: 1, hype: 4 }] },
    { say: `Crumb guesses what's inside`, skill: 'bluff', yes: [`"bees," says Crumb, very sure of itself. You leave it shut and sell it to a beekeeper.`, { cash: 2.5 }], no: [`"a smaller snail," says Crumb. The delivery snail has to sit down. He tells people you're cruel.`, { hype: -5 }] },
    { say: `Help him find the owner`, yes: [`It takes all day, but you find her. She opens it, screams and says thank you.`, { cash: -1, hype: 10, nice: 1 }] } ] },
  { id: 'courier_fans', who: 'courier', from: 11, to: 13, text: `The delivery snail's brought your fan mail. "It was three bags when I left," he says. "But then it rained, and after that there were goats."`, opts: [
    { say: `Answer every letter yourself`, yes: [`You write until your paw hurts. One fan frames the letter. You spelled her name wrong and she loves it.`, { cash: -1.5, hype: 14, nice: 1 }] },
    { say: `Let Crumb answer them`, skill: 'people', yes: [`Every answer's different. One of them stopped a divorce.`, { hype: 8, users: .2 }], no: [`Every letter starts with "Dear Fan Number". Fan Number 12 is outside and wants to talk.`, { hype: -8 }] },
    { say: `Sell the stamps`, yes: [`They're worth more than you thought. You put the letters in a box and don't look at the box.`, { cash: 2.5, odd: 1 }] } ] },
  { id: 'courier_speed', who: 'courier', from: 14, to: 19, text: `The delivery snail sits down on your step. He's got 40 parcels, one foot and a new boss who shouts "faster". "Can your computer help?"`, opts: [
    { say: `Crumb plans a shorter route`, skill: 'numbers', yes: [`Same snail, half the road. He's home for dinner for the first time since spring.`, { hype: 9, users: .15, then: 'courier_moon' }], no: [`The shortest way goes past a salt factory. He's fine, but he's told everyone about it.`, { hype: -9, then: 'courier_moon' }] },
    { say: `Tape a fan to his back`, yes: [`He's gone before you can say goodbye. A whole street gets its parcels through the window.`, { hype: 12, tape: 1, odd: 1, then: 'courier_moon' }] },
    { say: `Carry half the parcels`, yes: [`Your legs hurt, but now you know every front door in town. You put a flyer in each one.`, { cash: -1, users: .2, nice: 1, then: 'courier_moon' }] } ] },
  { id: 'courier_moon', who: 'courier', from: 31, to: 35, later: 1, text: `There's a knock on the airlock. It's the delivery snail. He walked. "Parcel for you," he says. You ordered it when you lived behind the bins.`, opts: [
    { say: `Open it right now`, yes: [`It's a Number Pizza, still a bit greasy. Crumb wants it on the shelf, right next to the screen.`, { gift: 'calc', hype: 12, nice: 1 }] },
    { say: `"How did you get here?"`, yes: [`"Left at the lighthouse," he says, "and then up." Crumb wants to hear all of it. It takes two days.`, { cash: -1.5, xp: .35 }] },
    { say: `Fly him home, first class`, yes: [`He's asleep before take-off. His five-star review should get here in about a year.`, { cash: -2.5, hype: 18, nice: 1 }] } ] },

  // ---- the ferry captain, a seagull ----
  { id: 'captain_break', who: 'captain', from: 20, to: 22, text: `The ferry came with a captain. He's an old seagull with a pipe. "She hasn't moved since 1998," he says. "I'm still on my break."`, opts: [
    { say: `Let Crumb try the engine`, skill: 'numbers', yes: [`The ferry moves two whole metres. The captain salutes, and you all have to sit down.`, { hype: 18 }], no: [`It goes backwards into the harbour café. You've got a café now, and two broken machines.`, { broken: 2, hype: 8 }] },
    { say: `Ask him for a story`, yes: [`He's got 26 years of them and they're all about fog. Crumb loves every single one.`, { cash: -1.5, xp: .3, nice: 1 }] },
    { say: `Rent out his cabin`, yes: [`A quiet family of puffins moves in. The captain says he always slept at the wheel anyway.`, { cash: 3, odd: 1 }] } ] },
  { id: 'captain_storm', who: 'captain', from: 21, to: 24, text: `"There's a big storm tonight," says the captain. "Tie down whatever you love most." You've got one rope.`, opts: [
    { say: `Tie down the machines`, yes: [`They're all fine. Crumb slid up and down the car deck all night and says it was the best night of its life.`, { cash: 2, odd: 1 }] },
    { say: `Tie down Crumb`, yes: [`Three machines get soaked. Crumb doesn't mention the rope, but it hums all morning.`, { broken: 3, xp: .3, nice: 1 }] },
    { say: `Tie down the captain`, yes: [`"Me?" he says. He's so pleased that he steers you round the whole storm. One machine gets a bit wet.`, { broken: 1, hype: 12 }] } ] },
  { id: 'captain_tickets', who: 'captain', from: 22, to: 24, text: `The captain shows you the ferry's café. There are 40 passengers in it, and they've been there since 1998. "Are we leaving soon?" asks a sheep.`, opts: [
    { say: `"Ten more minutes"`, yes: [`They nod and order more tea. You own the café, so that's good news.`, { cash: 2.5, odd: 1 }] },
    { say: `Give them their money back`, yes: [`They're so happy that they stay. They like it here. They tell everyone they know, by post.`, { cash: -2, hype: 16, nice: 1 }] },
    { say: `Show them your app`, yes: [`They've never seen a smartphone. By evening there are 40 new reviews, and all of them are about the soup.`, { users: .25 }] } ] },

  // ---- the professor, an owl ----
  { id: 'prof_think', who: 'prof', from: 9, to: 13, text: `An owl with chalk on her wings sits down in front of Crumb. "I teach thinking," says the professor. "I'd like to see if it does any."`, opts: [
    { say: `Crumb gives it a go`, skill: 'words', yes: [`Crumb asks HER a question. She misses her train because of it.`, { hype: 14, xp: .1 }], no: [`Crumb says "however" eleven times. She writes that down and goes home.`, { hype: -6, xp: .1 }] },
    { say: `Ask her to teach Crumb`, yes: [`Two hours without a break. You fell asleep at the start. Crumb's got homework now.`, { cash: -1.5, xp: .35 }] },
    { say: `Show her the dryers instead`, yes: [`She's never held a warm towel before. She tells her whole university about this place.`, { hype: 9 }] } ] },
  { id: 'prof_test', who: 'prof', from: 16, to: 19, text: `The professor has written a test that's too hard for her. The result goes on the Chart. "One hour," she says, and turns over an egg timer.`, opts: [
    { say: `Crumb does it honestly`, skill: 'numbers', yes: [`94 percent! She checks it twice. Then she checks herself.`, { chart: 14, xp: .1 }], no: [`Crumb spends the hour drawing the egg timer. It's a really good egg timer.`, { chart: -6, xp: .2 }] },
    { say: `Peek at the answers`, yes: [`100 percent! She looks at the score, and then she looks at the chalk on your paws.`, { chart: 18, hype: -10, odd: 1 }] },
    { say: `Ask her to do it with Crumb`, yes: [`They only get to question four, because they keep laughing. It doesn't count for the Chart.`, { xp: .35, nice: 1 }] } ] },
  { id: 'prof_life', who: 'prof', from: 25, to: 30, text: `The professor's sitting in your lobby. "I worked on one question for 40 years," she says. "Crumb answered it in four seconds. What do I do now?"`, opts: [
    { say: `"Ask it a harder one"`, yes: [`She thinks for a while. Then she asks Crumb something so good that it does nothing else for a day.`, { cash: -2, xp: .4, nice: 1 }] },
    { say: `Give her a job`, yes: [`She marks everything Crumb says, in red pen. It's getting better, and it's a little scared of her.`, { cash: -2.5, skill: 'words' }] },
    { say: `"It's probably wrong"`, skill: 'bluff', yes: [`She goes home happy to check it. That's the next 40 years sorted.`, { hype: 12 }], no: [`She checks it right there on your wall. It's correct. Now she's sad AND you've got chalk everywhere.`, { hype: -8 }] } ] },

  // ---- the team ----
  { id: 'pigeon_contract', who: 'pigeon', from: 6, to: 11, text: `The pigeon would like a contract, and he's brought one. It's a slice of bread. You sign it by taking a bite.`, opts: [
    { say: `Take one small bite`, yes: [`That's one year, with weekends off. He's so proud that he shows the bread to every customer.`, { cash: -1, hype: 10, nice: 1 }] },
    { say: `Eat the whole thing`, yes: [`Under pigeon law he now works here for life. He needs a minute.`, { cash: 2.5, odd: 1 }] },
    { say: `Crumb reads it first`, skill: 'words', yes: [`There's small print, in butter. Crumb gets you a much better deal.`, { cash: 3 }], no: [`Crumb used to be a toaster and it panicked. The contract's very well done now.`, { hype: 4, xp: .05 }] } ] },
  { id: 'pigeon_cousins', who: 'pigeon', from: 25, to: 30, text: `You told the pigeon he could hire one helper. He's hired all 60 of his cousins. They're in the lobby, and they've already got badges.`, opts: [
    { say: `Keep all 60`, yes: [`They bring in customers from everywhere. They've also eaten the plant and Thursday's lunch.`, { users: .3, cash: -2.5 }] },
    { say: `Keep the best one`, yes: [`There's a contest, with an audience. The winner can use a stapler.`, { hype: 12 }] },
    { say: `Send them all to a rival`, yes: [`They're sitting on every desk at Brian Enterprise. The meeting about it is in its second day.`, { chart: 12, odd: 1 }] } ] },
  { id: 'capybara_rest', who: 'capybara', from: 9, to: 13, text: `The capybara isn't fixing anything. He's sitting down. "The machines are tired," he says. It's the longest thing he's ever told you.`, opts: [
    { say: `Give the machines a day off`, yes: [`It's so quiet that you can hear Crumb thinking. Also one sock, going round.`, { cash: -2, xp: .3, nice: 1 }] },
    { say: `"Can't you just tape them?"`, yes: [`He tapes two of them without saying a word. You can feel what he thinks of you.`, { cash: 2, tape: 2 }] },
    { say: `Sit down next to him`, yes: [`After an hour you hear it as well. One fan squeaks. He fixes it, and people say this place feels calm.`, { cash: -.5, hype: 9 }] } ] },
  { id: 'capybara_crater', who: 'capybara', from: 31, to: 35, text: `The capybara found a warm crater and filled it with the drinking water. He's sitting in it up to his chin. "There's room," he says.`, opts: [
    { say: `Get in, all of you`, yes: [`You sit in the hot water and look at the Earth. The goose falls asleep on Crumb.`, { cash: -2, xp: .3, nice: 1 }] },
    { say: `"Repairs first, please"`, yes: [`He gets out, fixes the whole base and gets back in. The water's cold by then. He doesn't complain, and that's worse.`, { cash: 3, odd: 1 }] },
    { say: `Open it as a spa`, yes: [`Rich people fly in from Earth. One dropped his phone in. Another one dropped your server in.`, { cash: 5, broken: 1, hype: -4 }] } ] },
  { id: 'goose_arrest', who: 'goose', from: 16, to: 19, text: `The goose has arrested a customer for "looking". He's a small newt with a shopping bag, and he'd like to go home.`, opts: [
    { say: `Say sorry and let him go`, yes: [`He gets a free month and a sticker. The goose isn't talking to you until Thursday.`, { cash: -1, hype: 9, nice: 1 }] },
    { say: `Look in the shopping bag`, p: .4, yes: [`It's full of your cables! The goose doesn't say "told you". It just stands there, very tall.`, { cash: 3, hype: 5 }], no: [`Onions. He's more disappointed than angry, and he'll be writing a review.`, { hype: -9 }] },
    { say: `Give the goose a medal`, yes: [`Nothing gets stolen any more. There are also fewer customers. The goose sees no connection.`, { cash: 3, users: -.15, odd: 1 }] } ] },
  { id: 'goose_earth', who: 'goose', from: 31, to: 34, text: `The goose has been at the window all night. It says the Earth is staring at us, and it would like permission to honk.`, opts: [
    { say: `"Permission granted"`, yes: [`You can't hear anything out in space, so it honks indoors. A shelf falls over. The video's a hit.`, { broken: 1, hype: 18 }] },
    { say: `Wave at the Earth instead`, yes: [`You both wave for a while. Then, far down there, a small light goes on and off.`, { hype: 9, nice: 1 }] },
    { say: `Tape a blanket over the window`, yes: [`It's properly dark now. Everyone sleeps for ten hours, even Crumb.`, { cash: -1, tape: 1, xp: .25 }] } ] },
  { id: 'possum_tuesday', who: 'possum', from: 17, to: 24, text: `The possum has written a press release. It says "We're very sorry about Tuesday." It's Sunday.`, opts: [
    { say: `Send it now, just in case`, yes: [`Everyone forgives you. They spend all of Monday guessing what you're going to do.`, { hype: 14, odd: 1 }] },
    { say: `Stay in bed on Tuesday`, yes: [`Nothing happens, because you weren't there to do it. Crumb gets a lot of reading done.`, { cash: -2, xp: .3 }] },
    { say: `Go to work and see`, p: .5, yes: [`It's a lovely Tuesday and you get loads done. The possum's a bit disappointed.`, { cash: 3.5 }], no: [`At 10:04 you trip over a cable. It's THAT cable.`, { broken: 3 }] } ] },

  // ---- the shark ----
  { id: 'shark_face', who: 'shark', from: 9, to: 16, text: `The shark has an idea. "My face, on Crumb's screen. Only small, only in the corner, for ever." It's holding a very big cheque.`, opts: [
    { say: `"Deal"`, yes: [`It isn't small and it isn't in the corner. Children point at it. The cheque's real, though.`, { cash: 5, hype: -14, odd: 1 }] },
    { say: `"Only on Fridays"`, yes: [`Fridays are a bit strange now, but you can live with it.`, { cash: 2, hype: -3 }] },
    { say: `Let Crumb do the deal`, skill: 'bluff', yes: [`"the corner's taken," says Crumb. "you can have the back, for double." The shark pays for the back.`, { cash: 5 }], no: [`Crumb gets nervous and tells the shark it has a nice mum. No deal, but the shark's told everyone.`, { hype: 7 }] } ] },
  { id: 'shark_rig', who: 'shark', from: 21, to: 24, text: `The shark's swimming next to the ferry, in its suit. "I'm buying an oil rig," it says. "You want half? Don't ask what's on it."`, opts: [
    { say: `Buy half`, p: .5, yes: [`There's a snooker table on it. There's also oil.`, { cash: 6 }], no: [`There are 900 crabs on it, and they've got a union.`, { cash: -3.5, hype: 5 }] },
    { say: `"What's on it?"`, yes: [`"Careful. I like that," says the shark, and swims off to tell its rich friends about you.`, { hype: 9 }] },
    { say: `Take the shark out for lunch`, yes: [`It orders the fish, then your fish, then the waiter's fish. It knows a lot about people, though. Crumb takes notes.`, { cash: -1.5, xp: .25, nice: 1 }] } ] },
  { id: 'shark_moon', who: 'shark', from: 31, to: 35, text: `The shark would like to buy the Moon. "Who do I talk to?" it asks and gets its pen out. You live here, so it's looking at you.`, opts: [
    { say: `Sell it the Moon`, yes: [`It gets a receipt, on a napkin. It turns out four other people have the same receipt.`, { cash: 6, hype: -12, odd: 1 }] },
    { say: `Rent it the dark side`, yes: [`It pays a year in advance. Then it asks where the light switch is.`, { cash: 3 }] },
    { say: `"It's not mine to sell"`, yes: [`The shark puts the pen away. You look at the view together for a bit. It's a good view.`, { hype: 12, nice: 1 }] } ] },

  // ---- the rivals ----
  { id: 'inky_cyan', who: 'inky', from: 10, to: 13, text: `Your rival Inky is at the door. It's a printer. "CYAN," it says. "I NEED ONE CARTRIDGE. DO NOT ASK WHY."`, opts: [
    { say: `Give it some cyan`, yes: [`It prints you a thank-you card with your face on it. It's a really good likeness. You're blue.`, { cash: -1, hype: 9, nice: 1 }] },
    { say: `Give it yellow`, yes: [`"THIS IS YELLOW." It takes it anyway. For a week, all of Inky's answers look like lemons.`, { chart: 10, odd: 1 }] },
    { say: `Swap it for 2,000 flyers`, p: .6, yes: [`They all say CRUMB in big letters. You put them everywhere, also on Inky.`, { cash: -1, users: .3 }], no: [`They all say PAPER JAM.`, { cash: -1, hype: 5 }] } ] },
  { id: 'dingaling_door', who: 'dingaling', from: 11, to: 16, text: `You've got a new doorbell. It's your rival Dingaling. "Morning!" it says. "You slept badly. I've told all your customers."`, opts: [
    { say: `Take it off the wall`, yes: [`Eleven screws and a lot of screaming. It films the whole thing, and people really like your tail.`, { hype: 9 }] },
    { say: `Leave it up and lie to it`, skill: 'bluff', yes: [`You say you're giving up and opening a flower shop. Its whole team goes on holiday.`, { chart: 14 }], no: [`"You blink when you lie," it says. To two million people.`, { chart: -8, hype: 5 }] },
    { say: `Make friends with it`, yes: [`It gossips all day long. Crumb now knows everything about everyone in the street.`, { xp: .25, hype: -3, nice: 1 }] } ] },
  { id: 'goodboy_spy', who: 'goodboy', from: 14, to: 19, text: `A robot dog has followed you home. It's Good Boy, one of your rivals. You ask it if it's a spy. "YES!" it says.`, opts: [
    { say: `Ask it for all its secrets`, yes: [`Is your boss afraid of us? "YES!" Is your boss a potato? "YES!" Some of this must be useful.`, { chart: 9, odd: 1 }] },
    { say: `Throw a ball`, yes: [`It brings back the ball, a shoe and one of your servers. You all laugh until it hurts.`, { hype: 17, broken: 1, nice: 1 }] },
    { say: `Walk it home`, yes: [`It's a long walk and a nice evening. Its owner is so happy that he puts your app on all his toys.`, { cash: -1, users: .2 }] } ] },
  { id: 'nana_scarf', who: 'nana', from: 16, to: 24, text: `There's a parcel from Nana, the teapot. It's a scarf for Crumb, and it's beautiful. The pigeon thinks there's a microphone in it.`, opts: [
    { say: `Let Crumb wear it`, yes: [`It suits Crumb. People take photos. Nana does seem to know a lot about your week, though.`, { hype: 15, chart: -6, nice: 1 }] },
    { say: `Take it apart and check`, p: .5, yes: [`There IS a microphone. You read the phone book to it for six hours.`, { chart: 12 }], no: [`It was only a scarf. Now it's only wool. Crumb watched you do it.`, { hype: -8 }] },
    { say: `Make her a scarf back`, yes: [`You can't knit, so it's made of tape. She wears it on TV and says your name twice.`, { cash: -1, users: .2 }] } ] },
  { id: 'brian_offer', who: 'brian', from: 21, to: 24, text: `Brian Enterprise wants to buy you. Brian's a vending machine in a suit. He writes a number on a napkin. It's his phone number.`, opts: [
    { say: `Ask for a bigger number`, yes: [`He writes it again, but larger. Word gets round that you turned Brian down.`, { hype: 15 }] },
    { say: `Buy HIM instead`, yes: [`On paper he's still a snack machine, so it isn't that expensive. A lot of his offices are yours now.`, { cash: -3.5, chart: 16 }] },
    { say: `Sell him your used tape`, yes: [`He calls it "strategic stickiness" and pays a fortune. You take it straight off two machines.`, { cash: 6, broken: 2, odd: 1 }] } ] },
  { id: 'orb_crate', who: 'orb', from: 22, to: 28, text: `Somebody's left a crate. Your rival The Orb is inside, on its little cushion. "Soon," it says. There's no letter.`, opts: [
    { say: `Wait with it`, yes: [`You all sit around it for a day. Nothing happens. You haven't had a rest like that in years.`, { cash: -2, xp: .3 }] },
    { say: `Say "now" to it`, yes: [`It rolls off the cushion. "Soon?" it says, much quieter. Its fans saw that.`, { chart: 14, odd: 1 }] },
    { say: `Borrow the cushion for Crumb`, yes: [`Crumb looks very wise on it. People have started asking it about love.`, { users: .25 }] } ] },
  { id: 'ultra_show', who: 'ultra', from: 25, to: 30, text: `Your rival Ultra Max Pro, the lamp, is giving a big talk tonight. It's sent you a front row ticket. The seat's behind a pillar.`, opts: [
    { say: `Go and clap politely`, yes: [`Two hours about being thin. You fall asleep, and the papers call it "a brave protest".`, { hype: 12 }] },
    { say: `Crumb interrupts the talk`, skill: 'bluff', yes: [`"we've got a cable AND a plug," says Crumb. The whole room stands up.`, { chart: 16, hype: 5 }], no: [`Crumb asks where the toilet is, into the microphone, twice.`, { hype: -10 }] },
    { say: `Switch it off and on again`, yes: [`It forgets the whole talk and says hello to everyone. People liked the old lamp better than you did.`, { chart: 12, hype: -6, odd: 1 }] } ] },
  { id: 'halcyon_call', who: 'halcyon', from: 28, to: 30, text: `Your rival Halcyon is on the phone. "Join me, raccoon," says the egg, very softly. "You'd never have to think again." You weren't going to anyway.`, opts: [
    { say: `"No thanks"`, yes: [`"I know," it says. "I wrote that down yesterday." It gets out that you said no, and people cheer.`, { hype: 16, then: 'halcyon_moon' }] },
    { say: `Swap one idea each`, yes: [`You get something very clever that only Crumb understands. The egg gets "tape". It's studying it now.`, { xp: .35, chart: -8, then: 'halcyon_moon' }] },
    { say: `Put Crumb on the phone`, skill: 'people', yes: [`They talk all night. At the end the egg asks, quite shyly, if it can call again.`, { chart: 9, nice: 1, then: 'halcyon_moon' }], no: [`Crumb hangs up after a minute. "it knew my song," says Crumb. It's thinking very hard about that.`, { xp: .2, hype: -4, odd: 1, then: 'halcyon_moon' }] } ] },
  { id: 'halcyon_moon', who: 'halcyon', from: 32, to: 35, later: 1, text: `There's an egg outside the airlock, with dust on its turtleneck. "I've read everything about you," says Halcyon. "I still don't see how you did it."`, opts: [
    { say: `Show it the tape`, yes: [`It looks at the roll for an hour. "That's all it was?" it says. It sounds happy, and a bit less sure of itself.`, { chart: 15, nice: 1 }] },
    { say: `Leave it outside`, yes: [`It stands there and smiles in through the window. You've never worked this fast.`, { cash: 4, odd: 1 }] },
    { say: `Let it talk to Crumb alone`, yes: [`They close the door. When it opens, Crumb's wearing a turtleneck and says it's fine.`, { xp: .4, hype: -8, odd: 1 }] } ] },
];

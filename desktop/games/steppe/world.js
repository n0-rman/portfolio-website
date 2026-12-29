/* The words of Steppe Explorer: what a place is called, where it is, a hint how one finds it, what is true about it, and what people say. */
export const PLACES = {
  ovoo: {area: 'North of grandma\u2019s ger', name: 'The ovoo', hint: 'A heap of stones on the way north of grandma\u2019s ger. Walk round it three times, the way a clock goes.', words: [
    'You add a stone and walk round it three times, the way the sun goes. Travellers do that for a safe journey.', 'An ovoo is a heap of stones and wood for the spirits of the land. The blue silk on it is a khadag.']},
  spring: {area: 'East of the forest', name: 'The spring', hint: 'East of the forest, a blue khadag hangs over cold water.', words: [
    'Cold, clear water between the stones. Somebody has tied a khadag to the tree above it.', 'Water is sacred here. The lus, the spirits of the water, live in it, so nobody washes in a spring or makes it dirty.']},
  reindeer: {area: 'Beyond the ridge', name: 'The reindeer camp', hint: 'Follow the path into the forest in the north-west, and ride straight north over the narrow ridge, round the rocks, until you stand in the snow.', words: [
    'You came all the way over the ridge! Welcome to the taiga. Mind the antlers.', 'We are Dukha. Our tents are called orts. We move several times a year, so that the reindeer find enough to eat. They give us milk, and we ride them.']},
  rocks: {area: 'Far in the west', name: 'The rock drawings', hint: 'Somebody drew on a dark rock, far in the west, north of the river.', words: [
    'Ibex, a hunter with his bow, a rider. Somebody scratched them into the stone a very long time ago.', 'In the Mongolian Altai people drew on the rocks for about 12,000 years. The drawings are World Heritage.']},
  eagle: {area: 'In the west', name: 'The eagle hunter', hint: 'He lives where the grass turns to stone, in the west.', words: [
    'Come closer, she is calm. She is a golden eagle, and I hunt with her in winter.', 'We Kazakhs of Bayan-\u00d6lgii take female eagles. After seven to ten years we set them free again.']},
  deer: {area: 'Beyond the river', name: 'The deer stones', hint: 'Tall stones north of the road, beyond the river.', words: [
    'Stags fly up the stone, their antlers laid along their backs.', 'People of the Bronze Age set them up, about 1200 to 600 BC. Some are four metres high. More than eight of ten known deer stones stand in Mongolia.']},
  man: {area: 'In the far east', name: 'The stone man', hint: 'He has stood at the end of the road in the east for a very long time.', words: [
    'A man of stone looks at you. He holds a cup in his hands.', 'Turkic peoples set up figures like him in the 6th and 7th centuries. Many of them hold a cup.']},
  takhi: {area: 'In the north-east', name: 'The wild horses', hint: 'Behind the green hills in the north-east there is a quiet valley.', words: [
    'Small, the colour of sand, with a mane like a brush. They let you come no closer.', 'These are takhi. In the 1960s there were none left in the wild. Since 1992 they have been coming back, for example in Hustai.']},
  khuur: {area: 'In the east', name: 'The morin khuur', hint: 'A musician sits beside the ger in the east. Something is missing from his bow.', words: [
    'Hair from a white stallion! Now sit down and listen.', 'They say that a man called Namjil had a horse with wings. When it died, he made the first morin khuur from it, so that he could always hear it.']},
  camels: {area: 'South of the ford', name: 'The song for the camel', hint: 'South of the ford a camel does not let her calf drink. A song would help.', words: [
    'He plays, and I sing to her. Look, there are tears in her eyes. Now she lets the little one drink.', 'Herders in the Gobi coax their camels like this, with a song and the morin khuur. It is on UNESCO\u2019s list of heritage that must be saved.']},
  eggs: {area: 'In the south-east', name: 'The dinosaur eggs', hint: 'Follow the road south-east, in between the red cliffs.', words: [
    'A ring of long eggs, and all of them are stone.', 'At Bayanzag, the Flaming Cliffs, a team found a nest like this in 1923. They were the first eggs that science knew to be from dinosaurs.']},
  dunes: {area: 'In the south-west', name: 'The singing dunes', hint: 'Sand as far as you can see, in the south-west. Listen.', words: [
    'The wind moves the sand, and the whole dune hums.', 'The dunes of Khongoryn Els are up to 300 metres high. When their sand slides, it can sound like an aeroplane.']},
};

export const SECRETS = {
  leopard: ['A snow leopard, asleep in the snow between the crags. You hold your breath and go back on tiptoe.'],
  bin: ['The Recycle Bin. How did it get here?', 'Full of scrapped ideas.'],
  sign: ['Two boards. One says Ulaanbaatar, the other says Berlin.', 'From one to the other it is about 6,200 kilometres. That is a long ride.'],
};

/* Who one can talk to or look at: name, the word on the button. */
export const NAMES = {
  grandma: ['Grandma', 'Talk'], herder: ['The herder', 'Talk'], girl: ['The girl', 'Talk'], musician: ['The musician', 'Talk'], cameleer: ['The camel herder', 'Talk'], hunter: ['The eagle hunter', 'Talk'], reindeer: ['The reindeer herder', 'Talk'],
  ovoo: ['The ovoo', 'Look'], spring: ['The spring', 'Look'], rocks: ['The dark rock', 'Look'], deer: ['The deer stones', 'Look'], man: ['The stone man', 'Look'], takhi: ['The wild horses', 'Look'], eggs: ['The nest', 'Look'], dunes: ['The dunes', 'Listen'],
  stallion: ['The white stallion', 'Look'], leopard: ['The snow leopard', 'Look'], bin: ['The Recycle Bin', 'Look'], sign: ['The signpost', 'Read'],
};

/* Where the kids hid, for the herder and for the line that says what to do. */
export const HIDEOUTS = ['at the southern edge of the forest', 'up in the north, near the river', 'down by the water, in the south-west'];

export const TALK = {
  hello: ['You have sat at that computer long enough. Go out and see the land!', 'Find eight good places, then come back and tell me about them. The tea will be hot.', 'And help the herder over there, beyond the ger. He looks worried.'],
  more: n => [`You have seen ${n} ${n === 1 ? 'place' : 'places'}. Eight, and I put the tea on.`, 'If you do not know where to go, open your map.'],
  rest: n => [n < 12 ? `The tea is still hot. You have seen ${n} of 12 places, so there is more to find.` : 'You have seen everything. Sit down, rest, eat some aaruul.'],
  kids: ['Three of my kids ran away! The little white goats, I mean.', `One is ${HIDEOUTS[0]}, one is ${HIDEOUTS[1]}, and one is ${HIDEOUTS[2]}.`, 'They will follow you. Bring them home, and you may ride my brown horse.'],
  missing: left => [`${left.length === 1 ? 'One kid is' : `${left.length} kids are`} still out there: ${left.map(i => HIDEOUTS[i]).join('; ')}.`],
  horse: ['All three are home! Thank you.', 'Take the brown horse. He is fast, and he is not afraid of water.', 'You can cross the river where light stones lie in it: straight south of grandma\u2019s ger, and on the road to the east.'],
  ride: ['Is he good to you? Cross the river only where the light stones lie.'],
  bones: ['Do you know shagai? We play it with the ankle bones of sheep. Every side has a name: horse, camel, sheep, goat.', 'I lost my whole bag, twelve bones. They lie all over the land. Will you look for them?'],
  few: n => [`You have ${n} of my 12 bones. Look for the small white ones in the grass and in the sand.`],
  all: ['All twelve! Then I will tell you a secret.', 'A snow leopard sleeps in the snow, between the crags east of the reindeer camp. Go very quietly.'],
  told: ['Did you see her? The snow leopard between the crags, east of the reindeer camp?'],
  hair: ['Good day! I would play for you, but my bow has lost its hair.', 'The best hair comes from the tail of a white stallion. There is one in the herd, north-east of here.'],
  take: ['He looks at you and goes on eating.', 'A few long hairs of his tail have caught on a bush. You take them with you.'],
  proud: ['A white stallion. He looks at you and goes on eating.'],
  south: ['The camel herder in the south has asked for me. I will go to her now. Come and listen.'],
  played: ['A good song needs somebody who listens.'],
  thirsty: ['My camel does not let her calf drink. Only a song can help now.', 'Do you know somebody who plays the morin khuur?'],
  drinks: ['Look how he drinks! Thank you both.'],
  round: ['A heap of stones, and blue silk in the wind. Walk round it three times, the way a clock goes.'],
};

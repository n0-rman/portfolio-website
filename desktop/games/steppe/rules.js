/* The rules of Steppe Explorer. Pure: no page, no clock. Places are in units, times in seconds; y grows to the south.
   Whatever one has reached is a word in `seen`, so that is all that has to be kept. */
import {BONES, EDGE, FORDS, KIDS, RIVER, SOLID, SPOTS} from './land.js';
import {ANIMALS, NAMES, PLACES, SECRETS, TALK} from './world.js';

const FOOT = 135, HORSE = 235, FORD = 46, ROUND = Math.PI * 2;
export const TEA = 8, PLACE_IDS = Object.keys(PLACES), SECRET_IDS = Object.keys(SECRETS), ANIMAL_IDS = Object.keys(ANIMALS), KID_IDS = KIDS.map((_, i) => 'kid-' + i), BONE_IDS = BONES.map((_, i) => 'bone-' + i);
export const IDS = [...new Set([...PLACE_IDS, ...SECRET_IDS, ...ANIMAL_IDS, ...KID_IDS, ...BONE_IDS, 'hello', 'asked', 'horse', 'shagai', 'told', 'strings', 'hair', 'south', 'tea', 'feast'])];

/* Who stands in the way, and from how far one can talk to or look at what is large or shy. */
const PEOPLE = ['grandma', 'herder', 'girl', 'musician', 'cameleer', 'hunter', 'reindeer'], REACH = {ovoo: 135, takhi: 135, dunes: 110, rocks: 90, spring: 88, eggs: 80, stallion: 75, leopard: 75, buryat: 160, uyghur: 125, kyrgyz: 95, inner: 85, tuva: 72, oirat: 80, mazaalai: 90, khavtgai: 90, khulan: 95, saiga: 95, argali: 85, khuder: 75, crane: 85, saker: 80};
const SONG = [1340, 1612], PEN = [775, 1035];

/* `seen`: what is kept from before. */
export function start(seen = []) {
  const [x, y] = SPOTS.start;
  return {seen: new Set(seen), x, y, way: 'front', flip: false, going: false, gone: 0, angle: 0, rounds: 0, trail: [], kids: KIDS.map(([x, y], i) => ({x, y, flip: false, going: false, with: false, home: seen.includes('kid-' + i)})), stuck: 0, wet: 0};
}
const count = (state, ids) => ids.filter(id => state.seen.has(id)).length;
export const places = state => count(state, PLACE_IDS), bones = state => count(state, BONE_IDS), animals = state => count(state, ANIMAL_IDS), rides = state => state.seen.has('horse');
/* The musician goes to the camels once he can play. */
export const where = (state, id) => id === 'musician' && state.seen.has('south') ? SONG : SPOTS[id];

/* ---------- the way ---------- */
/* The nearest point of the river: how far, from where, and half its width there. */
function shore(x, y) {
  let best = {far: Infinity};
  for (let i = 1; i < RIVER.length; i++) {
    const [ax, ay, a] = RIVER[i - 1], [bx, by, b] = RIVER[i], dx = bx - ax, dy = by - ay, k = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)));
    const px = ax + dx * k, py = ay + dy * k, far = Math.hypot(x - px, y - py);
    if (far < best.far) best = {far, px, py, half: a + (b - a) * k};
  }
  return best;
}
/* A ford lies right across the river, from bank to bank. */
const across = ({px, py}) => FORDS.some(([x, y]) => Math.hypot(px - x, py - y) < FORD);
/* Whether one is in the water: '' for dry land, 'ford' or 'deep'. */
export function water(x, y) { const at = shore(x, y); return at.far >= at.half ? '' : across(at) ? 'ford' : 'deep'; }

/* The land is not a rectangle: `[x, y]` itself where one is inside its edge, else the nearest point of the edge. */
const SIDES = EDGE.flatMap(line => line.map(([x, y], i) => [...line.at(i - 1), x, y]));
function inland(x, y) {
  let odd = false, least = Infinity, to;
  for (const [ax, ay, bx, by] of SIDES) if ((ay > y) !== (by > y) && x < (bx - ax) * (y - ay) / (by - ay) + ax) odd = !odd;
  if (odd) return [x, y];
  for (const [ax, ay, bx, by] of SIDES) {
    const dx = bx - ax, dy = by - ay, k = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))), px = ax + dx * k, py = ay + dy * k, far = Math.hypot(x - px, y - py);
    if (far < least) { least = far; to = [px, py]; }
  }
  return to;
}
/* Where one stands who wants to go to x, y: beside whatever is there. `wet`: the river was in the way. */
function clear(state, x, y) {
  let wet = false;
  const ovals = [...SOLID, ...PEOPLE.map(id => { const [a, b] = where(state, id); return [a, b - 2, 17, 15]; })];
  for (let turn = 0; turn < 3; turn++) {
    for (const [cx, cy, a, b] of ovals) {
      const w = a + 11, h = b + 6, dx = (x - cx) / w, dy = (y - cy) / h, far = Math.hypot(dx, dy);
      if (far < 1) { x = cx + (far ? dx / far : 1) * w; y = cy + (far ? dy / far : 0) * h; }
    }
    const at = shore(x, y), {far, px, py, half} = at, bank = half + 7;
    if (far < bank && !(rides(state) && across(at))) {
      wet = true;
      x = px + (far ? (x - px) / far : 1) * bank;
      y = py + (far ? (y - py) / far : 0) * bank;
    }
    [x, y] = inland(x, y);
  }
  return {x, y, wet};
}
/* Whether one can stand there. */
export const free = (state, x, y) => { const to = clear(state, x, y); return Math.hypot(to.x - x, to.y - y) < .5; };

/* `input`: {x, y}, a direction, or {goal: [x, y]}, a place to walk to. Returns what happened. */
export function step(state, input, seconds) {
  const events = [], {seen} = state, fast = (rides(state) ? HORSE : FOOT) * seconds;
  let dx = input.x ?? 0, dy = input.y ?? 0, long = Math.hypot(dx, dy), most = fast;
  if (input.goal) {
    dx = input.goal[0] - state.x;
    dy = input.goal[1] - state.y;
    long = Math.hypot(dx, dy);
    most = Math.min(fast, long);
    if (long < 3) { long = 0; events.push({type: 'there'}); }
  }
  state.wet = Math.max(0, state.wet - seconds);
  state.going = false;
  if (long > 0) {
    const from = {x: state.x, y: state.y}, to = clear(state, from.x + dx / long * most, from.y + dy / long * most);
    /* Nothing carries one over the river or through a rock: from one bank to the other is farther than a step. */
    if (Math.hypot(to.x - from.x, to.y - from.y) <= most * 2 + 1) Object.assign(state, {x: to.x, y: to.y});
    const moved = Math.hypot(state.x - from.x, state.y - from.y);
    if (Math.abs(dx) > Math.abs(dy) * .8) { state.way = 'side'; state.flip = dx > 0; } else state.way = dy > 0 ? 'front' : 'back';
    state.going = moved > most * .15;
    state.gone += moved;
    if (to.wet && !state.wet) { state.wet = 5; events.push({type: 'deep'}); }
    state.stuck = moved < most * .3 ? state.stuck + seconds : 0;
    if (input.goal && state.stuck > .4) { state.stuck = 0; events.push({type: 'there'}); }
    if (!water(from.x, from.y) && water(state.x, state.y)) events.push({type: 'ford'});
    circle(state, from, events);
  }
  if (!state.trail.length || Math.hypot(state.x - state.trail[0][0], state.y - state.trail[0][1]) > 6) state.trail = [[state.x, state.y], ...state.trail.slice(0, 24)];
  follow(state, seconds, events);
  BONES.forEach(([x, y], i) => { if (!seen.has('bone-' + i) && Math.hypot(x - state.x, (y - state.y) * 1.3) < 32) { seen.add('bone-' + i); events.push({type: 'bone', news: ['bone-' + i], many: bones(state)}); } });
  /* He leaves while nobody looks. */
  if (seen.has('khuur') && !seen.has('south') && Math.hypot(state.x - SPOTS.musician[0], state.y - SPOTS.musician[1]) > 620) { seen.add('south'); events.push({type: 'left', news: ['south']}); }
  return events;
}

/* How far round the ovoo one has come; back again takes it away. */
function circle(state, from, events) {
  const [x, y] = [SPOTS.ovoo[0], SPOTS.ovoo[1] - 10], turn = (a, b) => Math.atan2((b - y) * 1.8, a - x);
  if (state.seen.has('ovoo')) return;
  if (Math.hypot(state.x - x, (state.y - y) * 1.3) > 260) { state.angle = state.rounds = 0; return; }
  let by = turn(state.x, state.y) - turn(from.x, from.y);
  by -= Math.round(by / ROUND) * ROUND;
  state.angle = Math.max(0, state.angle + by);
  const rounds = Math.floor(state.angle / ROUND + .02);
  if (rounds <= state.rounds) return;
  state.rounds = rounds;
  if (rounds < 3) return void events.push({type: 'round', rounds});
  state.seen.add('ovoo');
  events.push({type: 'place', id: 'ovoo', news: ['ovoo'], name: PLACES.ovoo.name, words: PLACES.ovoo.words});
}

function follow(state, seconds, events) {
  let place = 0;
  state.kids.forEach((kid, i) => {
    kid.going = false;
    if (kid.home) return;
    const far = Math.hypot(kid.x - state.x, kid.y - state.y);
    if (!kid.with) {
      if (far < 46) { kid.with = true; events.push({type: 'kid', left: state.kids.filter(({with: on, home}) => !on && !home).length}); }
      return;
    }
    const [x, y] = state.trail[Math.min(state.trail.length - 1, 5 + 5 * place++)], dx = x - kid.x, dy = y - kid.y, long = Math.hypot(dx, dy), by = Math.min(long, FOOT * 1.35 * seconds);
    if (long > 4 && far > 34) Object.assign(kid, {x: kid.x + dx / long * by, y: kid.y + dy / long * by, flip: Math.abs(dx) > 2 ? dx > 0 : kid.flip, going: true});
    if (Math.hypot(kid.x - PEN[0], kid.y - PEN[1]) < 130) {
      Object.assign(kid, {with: false, home: true});
      state.seen.add('kid-' + i);
      events.push({type: 'home', news: ['kid-' + i], many: count(state, KID_IDS)});
    }
  });
}

/* ---------- people and things ---------- */
/* What one can talk to or look at from here: {id, name, word}. */
export function near(state) {
  let best, least = 1;
  for (const id in NAMES) {
    const [x, y] = where(state, id), far = Math.hypot(x - state.x, (y - state.y) * 1.25) / (REACH[id] ?? 62);
    if (far < least) { least = far; best = id; }
  }
  return best && {id: best, name: NAMES[best][0], word: NAMES[best][1]};
}

/* What somebody says now, and what it changes: {words, news}. */
function answer(state, id) {
  const {seen} = state, has = what => seen.has(what), many = places(state), found = bones(state), say = (words, ...news) => ({words, news});
  switch (id) {
    case 'grandma':
      if (many === PLACE_IDS.length && !has('feast')) return {...say([], 'hello', 'tea', 'feast'), tea: 'feast'};
      if (many >= TEA && !has('tea')) return {...say([], 'hello', 'tea'), tea: 'tea'};
      return has('tea') ? say(TALK.rest(many)) : has('hello') ? say(TALK.more(many)) : say(TALK.hello, 'hello');
    case 'herder': {
      if (has('horse')) return say(TALK.ride);
      const left = KID_IDS.flatMap((kid, i) => has(kid) ? [] : [i]);
      return !left.length ? say(TALK.horse, 'asked', 'horse') : has('asked') ? say(TALK.missing(left)) : say(TALK.kids, 'asked');
    }
    case 'girl': return found === BONE_IDS.length ? has('told') ? say(TALK.told) : say(TALK.all, 'shagai', 'told') : has('shagai') ? say(TALK.few(found)) : say(TALK.bones, 'shagai');
    case 'musician':
      if (has('south')) return say(TALK.played);
      return has('khuur') ? say(TALK.south) : has('hair') ? {...say([...PLACES.khuur.words, ...TALK.south], 'khuur'), place: 'khuur'} : say(TALK.hair, 'strings');
    case 'stallion': return has('strings') && !has('hair') ? say(TALK.take, 'hair') : say(TALK.proud);
    case 'cameleer': return has('camels') ? say(TALK.drinks) : has('south') ? {...say(PLACES.camels.words, 'camels'), place: 'camels'} : say(TALK.thirsty);
    case 'ovoo': return say(has('ovoo') ? PLACES.ovoo.words : TALK.round);
  }
  if (!(id in PLACES) && !(id in SECRETS) && id in ANIMALS) return say([], id);
  if (id in SECRETS) return {...say(SECRETS[id], id), secret: !has(id)};
  const place = id === 'hunter' ? 'eagle' : id;
  return {...say(PLACES[place].words, place), place: has(place) ? undefined : place};
}

/* Talks to or looks at what is near: {id, name, words, news, place, secret, tea, animal, beside}; nothing if nobody is there.
   `beside`: where one stands so as not to hide whom one talks to. */
export function act(state) {
  const thing = near(state);
  if (!thing) return;
  const told = answer(state, thing.id), news = told.news.filter(id => !state.seen.has(id)), [x, y] = where(state, thing.id), dx = x - state.x, dy = y - state.y;
  news.forEach(id => state.seen.add(id));
  Object.assign(state, Math.abs(dx) > Math.abs(dy) * .8 ? {way: 'side', flip: dx > 0} : {way: dy > 0 ? 'front' : 'back'});
  return {...thing, ...told, news, animal: ANIMALS[thing.id], beside: PEOPLE.includes(thing.id) ? [x + (dx > 0 ? -1 : 1) * (rides(state) ? 62 : 36), y + 6] : undefined};
}

/* Whether somebody has something new to say, or something new is there to see; for the sign above them. */
export function fresh(state, id) {
  const {news, place, secret, tea} = answer(state, id);
  return !!(tea || place || id === 'ovoo' && !state.seen.has(id) || !secret && news.some(what => !state.seen.has(what)));
}

/* What to do next, in one line. */
export function goal({seen, kids}) {
  const has = id => seen.has(id), many = PLACE_IDS.filter(has).length, beasts = ANIMAL_IDS.filter(has).length, home = KID_IDS.filter(has).length, led = kids.filter(kid => kid.with).length;
  if (!has('hello')) return 'Talk to grandma, beside the ger.';
  if (many === PLACE_IDS.length) return !has('feast') ? `All ${many} places! Go home and tell grandma.` : beasts < ANIMAL_IDS.length ? `You know every place. Find the rare animals: ${beasts} of ${ANIMAL_IDS.length}.` : `You have seen all ${many} places and all the animals.`;
  if (many >= TEA && !has('tea')) return 'Tea is ready at grandma\u2019s ger.';
  if (led) return `Lead the ${led === 1 ? 'kid' : 'kids'} home to the herder.`;
  if (!has('asked')) return 'Talk to the herder, west of grandma\u2019s ger.';
  if (home === 3 && !has('horse')) return 'All kids are home. Talk to the herder.';
  if (!has('horse')) return `Find the lost kids: ${home} of 3 are home.`;
  if (has('hair') && !has('khuur')) return 'Bring the white hair to the musician.';
  if (has('khuur') && !has('camels')) return 'Go to the camel in the south, and listen.';
  return has('tea') ? `See the rest of the land: ${many} of ${PLACE_IDS.length} places.` : `See the land: ${many} of ${TEA} places for tea.`;
}

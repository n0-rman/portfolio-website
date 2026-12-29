/* Naadam, the rules of the race: ten horses, how strong they still are and what lies in their way. No page, no clock and no chance
   that cannot be repeated: the same seed and the same keys give the same race. view.js draws it. Lengths in units, time in seconds. */
export const LANES = 3;

/* gap: the room between two rows of trouble; pairs: how often a row blocks two lanes; price: how often a bonus is hard to get;
   steep: the hills; pace, skill: the others from the weakest to the best, how fast their horses are and how well they ride. */
export const RACES = [
  {id: 'daaga', name: 'Daaga', what: 'two-year-olds', km: 12, length: 15600, gap: [820, 1150], pairs: 0, price: 0, steep: .08, pace: [.9, 1.06], skill: [0, .5]},
  {id: 'shudlen', name: 'Sh\u00fcdlen', what: 'three-year-olds', km: 14, length: 17800, gap: [730, 1010], pairs: .25, price: .2, steep: .105, pace: [.93, 1.09], skill: [.15, .65]},
  {id: 'khyazaalan', name: 'Khyazaalan', what: 'four-year-olds', km: 17, length: 20200, gap: [650, 890], pairs: .4, price: .3, steep: .125, pace: [.95, 1.11], skill: [.3, .8]},
  {id: 'soyoolon', name: 'Soyoolon', what: 'five-year-olds', km: 22, length: 22600, gap: [570, 790], pairs: .5, price: .4, steep: .145, pace: [.97, 1.115], skill: [.5, .95]},
  {id: 'ikhnas', name: 'Ikh nas', what: 'six and older', km: 25, length: 24800, gap: [500, 700], pairs: .6, price: .45, steep: .165, pace: [.95, 1.13], skill: [.65, 1]},
];

/* Speeds, and how fast they are reached and lost. In marsh and water nobody gets faster than `WET`. */
const TROT = 170, CANTER = 250, GALLOP = 420, FLY = 35, STUMBLE = 120, WET = {marsh: 200, stream: 240}, FASTER = 260, SLOWER = 200, BRAKE = 1200;
/* Strength: what a second of gallop costs and a second of canter gives back, a stumble, a bowl of airag. */
const COST = 13, REST = 8.5, TRIP = 12, DRINK = 30;
/* A spent horse trots until it has got back this much. */
export const READY = 30;
/* Seconds of a stumble and of flying; how far the forelegs are ahead of x. */
const STUN = .7, BOOST = 2.2, REACH = 45;
/* Where they stand before the start: lane, x, off. No nose is over the line at 250, and nobody hides the player's horse. */
const LINE_UP = [[1, 0, 0], [0, -185, 4], [0, -70, -5], [0, 40, 6], [0, 140, -3], [1, -240, 3], [1, -125, -6], [1, 125, 5], [2, -190, -4], [2, 120, 7]];

const within = (n, low, high) => Math.max(low, Math.min(high, n));
const ease = t => { t = within(t, 0, 1); return t * t * (3 - 2 * t); };
const trips = kind => kind === 'hole' || kind === 'stone';

/* Chance that can be repeated: the same whole numbers always give the same number between 0 and 1. */
function chance(...from) {
  let mix = 0x9e3779b9;
  for (const n of from) {
    mix = Math.imul(mix ^ n, 0x85ebca6b);
    mix = Math.imul(mix ^ mix >>> 13, 0xc2b2ae35);
    mix ^= mix >>> 16;
  }
  return (mix >>> 0) / 2 ** 32;
}

/* The ground rolls in long waves with shorter ones on them, and is flat where they start and where they come in. */
export function height(state, x) {
  const rise = ease((x - 300) / 2500) * ease((state.length - 300 - x) / 2500);
  return rise && rise * state.waves.reduce((sum, [high, long, from]) => sum + high * Math.sin(x / long + from), 0);
}
export const slope = (state, x) => (height(state, x + 1) - height(state, x - 1)) / 2;

/* What lies in the way. One lane is always free, and after each row there is room to cross over to any other. */
function course({length, gap, pairs, price}, first, roll) {
  const things = [], ground = [], pick = list => list[Math.floor(roll(0, list.length))];
  const put = (kind, x, lane) => things.push({kind, x, lane, taken: false});
  /* The first race shows one thing after the other. */
  const lessons = first ? ['stone', 'marsh', 'stone', 'stream', 'sand'] : [];
  /* `aim` is where one probably rides: there the next trouble lies more often than elsewhere. */
  let aim = 1, last, many = 0, treat = 0;
  for (let x = roll(950, 1100), next; x < length - 1400; x = next) {
    const lane = roll() < .6 ? aim : pick([0, 1, 2]), lanes = roll() < pairs ? [lane, (lane + pick([1, 2])) % LANES] : [lane];
    let kind = lessons.shift();
    if (!kind) do kind = pick(['stone', 'stone', 'stone', 'marsh', 'sand', 'stream']); while (kind === last && kind !== 'stone');
    last = kind;
    const to = x + ({stone: 0, stream: 150}[kind] ?? 420);
    if (kind === 'stone') lanes.forEach(lane => put(pick(['hole', 'stone']), x + roll(-20, 20), lane));
    else ground.push({kind, x, to, lanes: kind === 'stream' ? [0, 1, 2] : lanes});
    if (kind !== 'stream' && lanes.includes(aim)) aim = pick([0, 1, 2].filter(n => !lanes.includes(n)));
    next = to + roll(...gap);
    if (to > treat) {
      treat = to + roll(1900, 3000);
      const bonus = ['airag', 'khadag'][many++ % 2], dear = kind !== 'stream' && roll() < price;
      aim = pick(dear ? lanes : [0, 1, 2]);
      put(bonus, dear ? x + (kind === 'stone' ? pick([-170, 230]) : 210) : (to + next) / 2, aim);
    }
  }
  things.sort((a, b) => a.x - b.x);
  return {things, ground};
}

export function start(race, seed) {
  let count = 0;
  const own = RACES[race], roll = (from = 0, to = 1) => from + (to - from) * chance(seed, race, count++), turn = Math.floor(roll(0, 9));
  const horse = ([lane, x, off]) => ({x, lane, y: lane, off, v: 0, pace: 1, stamina: 100, spent: false, gallop: false, boost: 0, stun: 0, lee: false, done: null, under: null, late: 0, at: 0});
  /* The nine others are spread evenly from weak to strong, but who is strong changes from race to race. Mostly the strong ones reach for airag and khadag. */
  const rival = i => {
    const rank = ((i * 4 + turn) % 9 + roll()) / 9, from = ([weak, best]) => weak + (best - weak) * rank, skill = from(own.skill), low = roll(3, 25);
    return {pace: from(own.pace), sight: .55 + .43 * skill, feel: 400 * skill, look: roll(330, 480), low, high: low + roll(20, 65), nerve: roll(25, 38), late: roll(.02, .35), want: .3 * rank ** 3, resting: false, home: false, think: 0, wants: -1};
  };
  const waves = [[.65, 400], [.28, 230], [.07, 110]].map(([part, long]) => [part * own.steep * long, long, roll(0, 2 * Math.PI)]);
  return {race, seed, time: -2.4, length: own.length, over: false, horses: LINE_UP.map((place, i) => ({...horse(place), ...i && rival(i)})), waves, ...course(own, !race, roll), khadags: 0};
}

/* What one of the others presses: the same keys as the player. It has a feeling for hills, rests from `low` to `high`, lets go in water
   and sand, and at the end goes for home; one with too much nerve does that too early. */
function ride(state, h, i) {
  const strong = h.stamina - slope(state, h.x) * h.feel;
  h.resting = h.stamina < 5 || strong < h.low || h.resting && strong < h.high;
  h.home ||= state.length - h.x < h.stamina * h.nerve;
  return {gallop: !h.under && (h.home || !h.resting), lane: state.time < h.think ? 0 : steer(state, h, i)};
}
function steer({seed, time, things, ground, horses}, h, i) {
  const bad = [0, 1, 2].map(lane => Math.abs(lane - h.lane) * .4), end = h.x + h.look;
  h.think = time + .25;
  for (let n = h.at; things[n]?.x < end; n++) {
    const {kind, x, lane, taken} = things[n], luck = chance(seed, i, n);
    if (x < h.x + REACH) continue;
    if (trips(kind)) { if (luck < h.sight) bad[lane] += 9; }
    else if (!taken && chance(seed, n, i) < h.want) { bad[lane] -= 3; h.wants = n; }
  }
  for (const {kind, x, to, lanes} of ground) if (kind !== 'stream' && to > h.x && x < end && chance(seed, i, x) < h.sight) lanes.forEach(lane => { bad[lane] += 4; });
  for (const other of horses) if (other !== h) bad[other.lane] += Math.max(0, 1.7 - Math.abs(other.x - h.x - 40) / 100);
  const best = bad.indexOf(Math.min(...bad));
  return bad[h.lane] - bad[best] > .8 ? Math.sign(best - h.lane) : 0;
}

function move(state, h, i, press, seconds, events) {
  const tell = type => events.push({type, horse: i}), free = h.done === null, was = h.x;
  const lane = within(h.lane + (free ? press.lane : 0), 0, LANES - 1);
  if (lane !== h.lane) { h.lane = lane; tell('lane'); }
  h.y += within((lane - h.y) * 10, -4, 4) * seconds;

  /* The next horse ahead in this lane keeps the wind off; the others do not ride into it. */
  const front = Math.min(...state.horses.map(({x, y}) => x > h.x && Math.abs(y - h.y) < .5 ? x - h.x : Infinity)), pace = h.pace * (i && front < 80 ? .92 : 1);
  h.lee = front < 300;
  const flies = h.boost > 0, up = slope(state, h.x), under = h.under = flies ? null : state.ground.find(({x, to, lanes}) => h.x >= x && h.x < to && lanes.includes(Math.round(h.y)))?.kind ?? null;
  /* A gallop feels the hill more than a canter does. */
  const canter = pace * CANTER * (1 - up * .6), gallop = pace * GALLOP * (1 - up * 1.6);
  h.gallop = free && (flies || press.gallop && !h.spent && !h.stun);
  const goal = Math.min(WET[under] ?? Infinity, h.stun ? STUMBLE : !free ? TROT : flies ? gallop + FLY : h.spent ? TROT : h.gallop ? gallop : canter);
  h.v = h.v < goal ? Math.min(goal, h.v + FASTER * seconds) : Math.max(goal, h.v - (h.stun || under in WET ? BRAKE : SLOWER) * seconds);
  h.x += h.v * seconds;

  /* A horse that still runs fast still tires, so letting go for a moment wins nothing. While it flies it rests, while it stumbles it does not. */
  const effort = flies ? 0 : h.gallop ? 1 : within((h.v - canter) / (gallop - canter), 0, 1);
  if (free && !h.stun) h.stamina = within(h.stamina + ((1 - effort) * REST * (h.spent && press.gallop ? .6 : 1) - effort * COST * (1 + up * 5) * (h.lee ? .5 : 1) * (under === 'sand' ? 2.4 : 1)) * seconds, 0, 100);
  h.boost = Math.max(0, h.boost - seconds);
  h.stun = Math.max(0, h.stun - seconds);

  if (!flies && state.ground.some(({kind, x}) => kind === 'stream' && was < x && h.x >= x)) tell('splash');
  while (state.things[h.at]?.x < h.x - REACH) h.at++;
  for (let n = h.at; free && state.things[n]?.x < h.x + REACH; n++) {
    const thing = state.things[n], {kind, x, taken} = thing, aside = Math.abs(h.y - thing.lane);
    if (trips(kind)) {
      if (!flies && was + REACH <= x && aside < .45) { h.stun = STUN; h.stamina = Math.max(0, h.stamina - TRIP); tell('trip'); }
    } else if (!taken && aside < .6 && (!i || h.wants === n)) {
      thing.taken = true;
      if (kind === 'airag') h.stamina = Math.min(100, h.stamina + DRINK);
      else { h.boost = BOOST; h.stun = 0; if (!i) state.khadags++; }
      tell(kind);
    }
  }
  if (free && !h.spent && h.stamina <= 0) { h.spent = true; tell('spent'); }
  if (h.stamina >= READY) h.spent = false;
  if (free && h.x >= state.length) { h.done = state.time - (h.x - state.length) / h.v; tell('finish'); state.over ||= !i; }
}

export function step(state, input, seconds) {
  const events = [], waiting = state.time < 0;
  state.time += seconds;
  if (state.time < 0) return events;
  if (waiting) events.push({type: 'go', horse: 0});
  state.horses.forEach((h, i) => { if (state.time >= h.late) move(state, h, i, i ? ride(state, h, i) : input, seconds, events); });
  return events;
}

/* The horses from first to last: who is in by time, the others by how far they are. */
export function order({horses}) {
  const time = i => horses[i].done ?? Infinity;
  return horses.map((_, i) => i).sort((a, b) => time(a) - time(b) || horses[b].x - horses[a].x);
}

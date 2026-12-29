/* Naadam archery, the rules: a bow, the wind, and thirty surs of plaited leather in a row. No page, no clock and no chance that cannot be
   repeated: the same seed and the same hands give the same round. view.js draws it. Metres and seconds; x to the right, y up, z away. */

/* wind: how strong it is at least and at most; gust: how much it changes, and swift: how quickly; steady: so many seconds one can hold the
   bow drawn before the hand trembles; sight: how much of the flight one sees beforehand. `title` is for whoever passes. */
export const ROUNDS = [
  {id: 'near', name: 'First arrows', what: '40 metres', air: 'light wind', distance: 40, wind: [.6, 1.8], gust: .3, swift: .4, steady: Infinity, sight: .6, title: 'Mergen'},
  {id: 'sixty', name: '60 metres', what: 'as the women shoot', air: 'wind', distance: 60, wind: [2.5, 5], gust: 1.2, swift: .5, steady: 4, sight: .5, title: 'Aimgiin mergen'},
  {id: 'seventyfive', name: '75 metres', what: 'as the men shoot', air: 'gusts', distance: 75, wind: [3.5, 6.5], gust: 2.6, swift: .8, steady: 3, sight: .4, title: 'Ulsyn mergen'},
];
export const ARROWS = 8, PASS = 24;

/* The bow: how high it is held and pointed, how fast its arrow is with no and with full draw, and how long a key needs for the full draw.
   Below WEAK the string is let down. TURN is as far to the side as one can aim. */
const G = 9.81, STRING = 1.5, LIFT = .22, SPEED = [20, 50], DRAW = 1.4, TURN = .1;
export const WEAK = .15;
/* What the air does to an arrow with large feathers, and the grass to one that slides: what is left of its speed, and what it loses in a second. */
const DRAG = .0055, SKID = .32, GRASS = 8.5;
/* A trembling hand: seconds until it is at its worst, and then so much to the side and in the draw. */
const TIRES = 2.5, SHAKE = [.014, .035];
/* The row. The surs are larger than real ones, so that one sees them from the bow. */
export const SUR = {wide: .21, high: .18};
const WORTH = [5, 4, 4, 3, 3, 2], HALF = 9 * SUR.wide, TOP = 2 * SUR.high, TOUCH = .14;
/* How long everybody looks at the row before the next arrow. */
const LOOK = {hit: 2.5, miss: 1.7};

const within = (n, low, high) => Math.max(low, Math.min(high, n));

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

/* Twelve dombo, two surs on each other, the two in the middle red; at both ends three more that lie across, the khuzuu. */
function row(z) {
  const sur = (x, y, worth, across = false) => ({x, y, z, red: worth === 5, across, worth, vx: 0, vy: 0, vz: 0, turn: 0, spin: 0, down: false});
  return Array.from({length: 18}, (_, i) => {
    const x = (i - 8.5) * SUR.wide, out = Math.floor(Math.abs(i - 8.5));
    return out > 5 ? [sur(x, 0, 1, true)] : [sur(x, 0, WORTH[out]), sur(x, SUR.high, WORTH[out])];
  }).flat();
}

export function start(round, seed) {
  const {distance} = ROUNDS[round];
  return {round, seed, time: 0, distance, phase: 'aim', since: 0, arrow: 0, aim: 0, power: 0, tremble: 0, drawn: false, held: 0, turned: 0, resting: false, shots: [], points: 0, flight: null, surs: row(distance)};
}

/* The wind blows mostly across the field; it swells and falls and never turns round at once. */
export function wind({round, seed, time}) {
  const {wind: [low, high], gust, swift} = ROUNDS[round], roll = n => chance(seed, round, n), wave = (fast, n) => Math.sin(time * swift * fast + roll(n) * 2 * Math.PI);
  const strong = low + (high - low) * roll(1) + gust * (.65 * wave(1, 2) + .35 * wave(2.3, 3)), way = (roll(4) - .5) * 1.4 + (roll(5) < .5 ? Math.PI : 0);
  return {x: strong * Math.cos(way), z: strong * Math.sin(way)};
}

/* An arrow in the air, for a moment: it falls, and the air holds it back or takes it along. */
function fly(arrow, air, seconds) {
  const x = arrow.vx - air.x, y = arrow.vy, z = arrow.vz - air.z, drag = DRAG * Math.hypot(x, y, z);
  for (const [place, speed, pull] of [['x', 'vx', -drag * x], ['y', 'vy', -G - drag * y], ['z', 'vz', -drag * z]]) {
    arrow[place] += (arrow[speed] + pull * seconds / 2) * seconds;
    arrow[speed] += pull * seconds;
  }
}

/* The arrow as it would leave the bow now, with all the trembling of the hand. */
function loosed({seed, time, aim, power, tremble}) {
  const shake = (fast, n) => tremble * Math.sin(time * fast + chance(seed, n) * 2 * Math.PI), to = aim + SHAKE[0] * (.6 * shake(13, 1) + .4 * shake(23, 2));
  const speed = SPEED[0] + (SPEED[1] - SPEED[0]) * within(power + SHAKE[1] * shake(17, 3), 0, 1), along = speed * Math.cos(LIFT);
  return {x: 0, y: STRING, z: 0, vx: along * Math.sin(to), vy: speed * Math.sin(LIFT), vz: along * Math.cos(to), slides: false};
}

/* The first part of the flight if there were no wind, a point for each thirtieth of a second. */
export function path(state) {
  const arrow = loosed(state), points = [], still = {x: 0, z: 0};
  for (; arrow.y > 0; fly(arrow, still, 1 / 30)) points.push({x: arrow.x, y: arrow.y, z: arrow.z});
  return points.slice(0, Math.ceil(points.length * ROUNDS[state.round].sight));
}

function hold(state, {aim = 0, pull = null, draw = false, cancel = false}, seconds, events) {
  const down = () => { state.power = state.tremble = state.held = 0; state.drawn = false; };
  if (cancel) { down(); state.resting = true; }
  /* A string that was let down stays down until the hand is off it. */
  if (!draw) state.resting = false;
  if (draw && !state.resting) {
    if (!state.drawn) events.push({type: 'draw'});
    state.drawn = true;
    state.power = pull ? within(pull.power, 0, 1) : Math.min(1, state.power + seconds / DRAW);
    state.held += seconds;
    state.tremble = within((state.held - ROUNDS[state.round].steady) / TIRES, 0, 1);
  }
  if (pull) state.aim = -within(pull.x, -1, 1) * TURN;
  else {
    /* A short press moves the bow a little, a long one quickly. */
    state.turned = aim ? state.turned + seconds : 0;
    state.aim = within(state.aim + aim * Math.min(.06, .012 + state.turned * .08) * seconds, -TURN, TURN);
  }
  if (draw || !state.drawn) return;
  if (state.power < WEAK) return down();
  state.flight = {...loosed(state), power: state.power, aim: state.aim, tremble: state.tremble, past: null};
  state.phase = 'fly';
  state.since = 0;
  down();
  events.push({type: 'loose', power: state.flight.power});
}

/* The arrow is told: by the row, or when it lies still. */
function tell(state, type, how, events) {
  const {x, z, power, aim, tremble} = state.flight, shot = {x, z, power, aim, tremble, points: 0, hits: 0, ...how};
  state.shots.push(shot);
  state.points += shot.points;
  state.phase = 'judge';
  state.since = 0;
  events.push({type, ...shot});
}

/* The arrow has come to the row at x, y. The surs that it strikes jump, those beside them are pushed. */
function strike(state, x, y, events) {
  const {flight, surs, arrow, seed} = state, away = sur => Math.abs(sur.x - x), struck = surs.filter(sur => away(sur) < TOUCH);
  surs.forEach((sur, n) => {
    if (away(sur) > TOUCH + .1) return;
    const roll = (from, to, k) => from + (to - from) * chance(seed, arrow, n, k), hard = away(sur) < TOUCH ? 1 - .4 * Math.min(1, Math.abs(sur.y + SUR.high / 2 - y) / SUR.high) : .3;
    Object.assign(sur, {down: true, vx: (sur.x - x) * 9 * hard + roll(-.7, .7, 1), vy: hard * roll(2.8, 5, 2), vz: hard * roll(1.6, 4, 3), spin: hard * roll(6, 14, 4) * Math.sign(sur.x - x)});
  });
  Object.assign(flight, {x, y, z: state.distance - SUR.wide / 2});
  for (const speed of ['vx', 'vy', 'vz']) flight[speed] *= .16;
  tell(state, 'hit', {points: Math.max(...struck.map(sur => sur.worth)), hits: struck.length}, events);
}

/* Why nothing was hit, and by how many metres. */
function missed({past, x, z}, distance) {
  if (!past) return {miss: 'short', by: distance - z};
  const aside = Math.abs(past.x) - HALF;
  return aside > 0 ? {miss: past.x < 0 ? 'left' : 'right', by: aside} : {miss: 'over', by: past.y - TOP};
}

function travel(state, seconds, events) {
  const {flight, phase} = state, {x, y, z} = flight, front = state.distance - SUR.wide / 2;
  if (flight.slides) {
    const speed = Math.hypot(flight.vx, flight.vz), rest = Math.max(0, speed - GRASS * seconds) / (speed || 1);
    flight.vx *= rest;
    flight.vz *= rest;
    flight.x += flight.vx * seconds;
    flight.z += flight.vz * seconds;
  } else fly(flight, wind(state), seconds);
  if (phase === 'fly' && z < front && flight.z >= front) {
    const part = (front - z) / (flight.z - z), at = x + (flight.x - x) * part, high = Math.max(0, y + (flight.y - y) * part);
    /* The khuzuu are one sur high, the dombo two. */
    if (Math.abs(at) < HALF && high < (Math.abs(at) < 6 * SUR.wide ? TOP : SUR.high)) return strike(state, at, high, events);
    flight.past = {x: at, y: high};
  }
  if (!flight.slides && flight.y <= 0) {
    Object.assign(flight, {y: 0, vy: 0, vx: flight.vx * SKID, vz: flight.vz * SKID, slides: true});
    if (phase === 'fly') events.push({type: 'land', x: flight.x, z: flight.z});
  }
  if (!flight.slides || Math.hypot(flight.vx, flight.vz) > .05) return;
  if (phase === 'fly') tell(state, 'miss', missed(flight, front), events);
  else Object.assign(state.shots.at(-1), {x: flight.x, z: flight.z});
  state.flight = null;
}

/* A sur that was struck flies, hops and rolls until the grass holds it. */
function tumble(sur, seconds) {
  if (!sur.down) return;
  sur.vy -= G * seconds;
  sur.x += sur.vx * seconds;
  sur.y += sur.vy * seconds;
  sur.z += sur.vz * seconds;
  sur.turn += sur.spin * seconds;
  if (sur.y > 0) return;
  sur.y = 0;
  sur.vy = sur.vy < -1 ? sur.vy * -.42 : 0;
  const rest = Math.exp(-seconds * (sur.vy ? 14 : 2.6));
  sur.vx *= rest;
  sur.vz *= rest;
  sur.spin *= rest;
}

export function step(state, input, seconds) {
  const events = [];
  if (state.phase === 'over') return events;
  state.time += seconds;
  state.since += seconds;
  if (state.phase === 'aim') hold(state, input, seconds, events);
  else if (state.flight) travel(state, seconds, events);
  state.surs.forEach(sur => tumble(sur, seconds));
  if (state.phase === 'judge' && state.since > LOOK[state.shots.at(-1).points ? 'hit' : 'miss']) {
    state.flight = null;
    if (state.arrow < ARROWS - 1) Object.assign(state, {phase: 'aim', since: 0, arrow: state.arrow + 1, surs: row(state.distance)});
    else { state.phase = 'over'; events.push({type: 'over', points: state.points}); }
  }
  return events;
}

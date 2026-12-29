/* Naadam Horse Race: what one sees, presses and feels. The picture is a canvas, drawn in units and not in pixels, so it fits every window.
   What one reads or presses is HTML. What is fair is decided in rules.js, which knows nothing of all this. */
import {best, faster, score} from '../../progress.js';
import {play, reduced} from '../../settings.js';
import {make, roam} from '../../windows.js';
import {lead, loop, poster} from '../stage.js';
import {RACES, READY, height, order, slope, start, step} from './rules.js';

/* The box shows at least so many units; a wider one shows more of the way, a higher one more of the sky. The ground ends at 420. */
const WIDE = 640, HIGH = 454, FLOOR = 420;
/* The upper edge of the grass, and for each lane where the feet are and how large its horses look. */
const EDGE = 236, FEET = [268, 308, 352], SIZE = [.82, .91, 1];
/* So far a horse of the near lane comes with one film of eight pictures, and so far its nose is ahead of its middle. */
const STRIDE = [144, 224], NOSE = 100;

/* Pictures: width, height, frames, and where in a frame its foot is. */
/* 0 to 7 the gallop, 8 to 15 the canter, 16 the stumble. */
const HORSE = [230, 190, 17, 108, 178], FAST = 290;
const ART = {
  '../sun': [600, 600], '../flames': [600, 600], '../spray': [320, 320], '../cloud-1': [620, 220], '../cloud-2': [440, 220], '../cloud-3': [560, 220],
  far: [1800, 230], hills: [1600, 200], grass: [1400, 290], reeds: [1300, 120, 1, 650, 120], marsh: [420, 52, 2], sand: [420, 52, 2], line: [90, 250, 1, 45, 0], shadow: [170, 30, 1, 85, 15], streamer: [212, 76, 4, 208, 122], stream: [260, 190],
  hole: [90, 60, 1, 45, 48], stone: [90, 60, 1, 45, 48], airag: [70, 70, 1, 35, 60], khadag: [80, 90, 1, 40, 82], dust: [90, 60, 4, 45, 52], splash: [90, 60, 3, 45, 52],
  crowd: [900, 230, 2, 450, 214], gate: [150, 330, 2, 75, 316], wayside: [330, 200, 5, 165, 186],
  stand: [230, 190, 6, 108, 178], 'rider-0': HORSE, 'rider-1': HORSE, 'rider-2': HORSE, 'rider-3': HORSE, 'rider-4': HORSE, 'rider-5': HORSE,
};
const pictures = {};
/* Asks for those that are not there yet. One that does not come is not drawn; the race can be ridden all the same. */
const load = () => Promise.all(Object.keys(ART).filter(name => !pictures[name]).map(async name => {
  const picture = new Image();
  picture.src = `desktop/art/race/${name}.webp`;
  await picture.decode().then(() => { pictures[name] = picture; }, () => {});
}));

/* The light of each race, from a morning to a golden evening: the sky from top to horizon, what it does to the colours of the land,
   where the sun stands and how large it is, and how fast the clouds go. */
const LIGHT = [
  {sky: ['#7fb5bd', '#cfe0d2', '#fbe3c8'], land: '#fff3e6', sun: [.84, 118, 120], wind: 5},
  {sky: ['#5b9ba6', '#8dbcbb', '#e2e3c8'], land: '#ffffff', sun: [.44, 112, 116], wind: 3},
  {sky: ['#5f8ea6', '#9dbfc6', '#dfe6da'], land: '#e9f0f4', sun: [.64, 100, 96], wind: 70},
  {sky: ['#5e9cab', '#c3d2b4', '#f9dc9c'], land: '#ffeccb', sun: [.72, 92, 130], wind: 4},
  {sky: ['#b8705a', '#eb9f5c', '#fbd88c'], land: '#ffd9a6', sun: [.62, 150, 170], wind: 3},
];
/* The shirts of rider-0 to rider-5, for the dots on the course. */
const SHIRTS = ['#2f7fb5', '#f4c430', '#d63f2e', '#3f9b57', '#8156b0', '#f07d26'];

const mod = (a, b) => (a % b + b) % b, within = (n, low, high) => Math.max(low, Math.min(high, n));
const between = (list, at) => { const i = Math.min(1, Math.floor(at)); return list[i] + (list[i + 1] - list[i]) * (at - i); };
/* How far something that follows softly comes in this time. */
const soft = (seconds, fast) => 1 - Math.exp(-seconds * fast);
const place = n => ['1st', '2nd', '3rd'][n - 1] ?? n + 'th';
export function clock(seconds) {
  const tenths = Math.round(seconds * 10);
  return `${Math.floor(tenths / 600)}:${String(Math.floor(tenths / 10) % 60).padStart(2, '0')}.${tenths % 10}`;
}

/* What the poster says after a race: [title, picture, ...words]. `ridden`: how often the horse was spent and stumbled, and for how much of the way it galloped. */
export function verdict(n, race, {spent, trips, gallop}) {
  if (n === 1) return ['T\u00fcmnii ekh!', 0, 'First of ten thousand: that is what the winning horse is called when it is praised.'];
  if (n <= 5) return [['Aman kh\u00fcz\u00fc\u00fc', 'Airgiin gurav', 'Airgiin d\u00f6r\u00f6v', 'Airgiin tav'][n - 2], 1, 'Your horse is one of the airag five: the first five are honoured with airag.'];
  const advice = spent > 1 ? 'Your horse was spent too often. Let it canter before its strength is gone.'
    : trips > 2 ? 'Your horse stumbled a lot. Look ahead, and change the lane early.'
      : gallop < .38 ? 'Your horse still had strength. Gallop more, above all downhill.' : 'Gallop downhill, canter uphill, and ride close behind another horse: all that saves strength.';
  return n === 10 && !race ? ['Bayan khodood', 2, 'Rich stomach! The last two-year-old is praised too, with airag and a wish: last this year, first next year.', advice] : ['Home safe', 2, advice];
}

export function race(win) {
  const el = (tag, className, ...inside) => make(tag, {className}, ...inside);
  const canvas = make('canvas', {ariaLabel: 'Riders on the open steppe'}), ctx = canvas.getContext('2d', {alpha: false}), backdrop = make('canvas');
  canvas.role = 'img';
  const line = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), dots = Array.from({length: 10}, (_, i) => { const dot = el('i', i ? '' : 'mine'); dot.style.setProperty('--shirt', SHIRTS[i && (i - 1) % 5 + 1]); return dot; });
  const course = el('div', 'course', line, el('i', 'flag'), ...dots.slice().reverse()), call = el('b', 'call'), word = el('b', 'word');
  const steppe = el('div', 'steppe', canvas, course, call, word);
  const rank = el('span', 'rank'), name = el('span', ''), time = el('span', 'time'), halt = make('button', {className: 'halt', ariaLabel: 'Pause', title: 'Pause (P)', onpointerdown: e => { if (!e.isPrimary) pause(); }, onclick: () => pause()});
  const board = el('div', 'board', rank, name, time, halt);
  const fill = el('i', 'fill'), meter = el('div', 'meter', fill, el('i', 'mark')), mood = el('span', 'mood'), lee = el('span', 'lee', 'In the lee');
  const strength = el('div', 'strength', el('span', '', 'Strength'), mood, lee, meter);
  const lane = (way, label) => make('button', {className: `part lane ${way < 0 ? 'up' : 'down'}`, ariaLabel: label, title: label, onpointerdown: e => { if (!e.button) lanes.push(way); }, onclick: e => { if (!e.detail) lanes.push(way); }});
  const chu = make('button', {className: 'send chu', title: 'Hold to gallop (Space)'}, 'Ch\u00fc\u00fc!', el('small', '', 'hold to gallop'));
  const up = lane(-1, 'One lane up'), down = lane(1, 'One lane down'), told = make('p', {className: 'vh', role: 'status'});
  meter.role = 'meter';
  meter.ariaLabel = 'Strength';
  meter.style.setProperty('--ready', READY / 100);
  win.body.classList.add('game', 'race');
  win.body.append(steppe, board, el('div', 'panel', el('div', 'lanes', up, down), strength, chu), told);
  const show = poster(win), run = loop(win, frame);

  /* `held`: whatever holds the gallop, the key and every finger on its own. `lanes`: changes of lane that are still to be ridden. */
  const held = new Set(), lanes = [], swipes = new Map();
  let now = Math.min(best('race'), 4), state, me, seen, puffs, sights, ridden, riding = false, main, result;
  let k, sharp, wide, sky, left, level, at, age = 0, late, beat, shake, ending, worded, news, lastNews = 0, was;

  /* ---------- drawing: all in units, x from the left edge of the view, y from the top of the 420 that the land needs ---------- */
  const ground = x => height(state, x) - level;
  const matrix = (x, y, size = 1, turn = 0, flip = 1) => { const c = Math.cos(turn) * size * k, s = Math.sin(turn) * size * k; ctx.setTransform(c * flip, s * flip, -s, c, x * k, (y + sky) * k); };
  /* Frame n of a picture, its foot at x, y. */
  function put(name, n, x, y, size, turn, flip) {
    const picture = pictures[name], [w, h, many = 1, footX, footY] = ART[name];
    if (!picture || x < -w || x > wide + w) return;
    matrix(x, y, size, turn, flip);
    ctx.drawImage(picture, n * picture.width / many, 0, picture.width / many, picture.height, -footX, -footY, w, h);
  }
  /* A picture that goes on and on, far away: it only slides. Both its edges lie on whole pixels, so that no seam opens. */
  function tile(name, shift, y) {
    const picture = pictures[name], [w, h] = ART[name];
    if (!picture) return;
    for (let x = -mod(shift, w); x < wide; x += w) { const from = Math.round(x * k) / k; matrix(from, y); ctx.drawImage(picture, 0, 0, Math.round((x + w) * k) / k - from, h); }
  }
  /* A picture that lies on the ground from x to `to`, again and again if it is shorter: in strips that follow the hills. */
  function lay(name, x, to, y, high = ART[name][1], n = 0) {
    const picture = pictures[name], [w, , many = 1] = ART[name];
    if (!picture) return;
    const dense = picture.width / many / w, end = Math.min(canvas.width, Math.round((to - left) * k));
    for (let px = Math.max(0, Math.round((x - left) * k)), next; px < end; px += next) {
      const from = left + px / k, inside = mod(from - x, w);
      next = Math.min(end - px, Math.max(1, Math.round(Math.min(20, w - inside) * k)));
      const long = next / k, a = ground(from), b = ground(from + long);
      ctx.setTransform(k, (a - b) / long * k, 0, k, px, (y - a + sky) * k);
      ctx.drawImage(picture, (n * w + Math.min(inside, w - long)) * dense, 0, long * dense, picture.height, 0, 0, long, high);
    }
  }
  /* Sky and sun do not move, so they are painted once for each size and race. */
  function paintSky() {
    const {sky: colours, sun: [x, y, size]} = LIGHT[state.race], c = backdrop.getContext('2d'), {'../sun': sun, '../flames': flames, '../spray': spray} = pictures;
    backdrop.width = canvas.width;
    backdrop.height = canvas.height;
    const fade = c.createLinearGradient(0, 0, 0, (sky + 200) * k);
    colours.forEach((colour, i) => fade.addColorStop(i / 2, colour));
    c.fillStyle = fade;
    c.fillRect(0, 0, backdrop.width, backdrop.height);
    if (spray) {
      const grain = make('canvas', {width: backdrop.width, height: backdrop.height}), g = grain.getContext('2d'), thin = g.createLinearGradient(0, 0, 0, (sky + EDGE) * k);
      g.scale(k, k);
      for (let i = 0; i < wide; i += 320) for (let j = 0; j < sky + 300; j += 320) g.drawImage(spray, i, j, 320, 320);
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.globalCompositeOperation = 'source-in';
      thin.addColorStop(0, '#1f6f8580'); thin.addColorStop(1, '#1f6f8500');
      g.fillStyle = thin;
      g.fillRect(0, 0, grain.width, grain.height);
      c.drawImage(grain, 0, 0);
    }
    c.imageSmoothingQuality = 'high';
    for (const picture of [flames, sun]) if (picture) c.drawImage(picture, (x * wide - size / 2) * k, (y + sky - 34 - size / 2) * k, size * k, size * k);
    /* the foot of the hills, further down than their picture goes: one sees it where the land falls away */
    c.fillStyle = '#7c9343';
    c.fillRect(0, (sky + 280) * k, backdrop.width, backdrop.height);
  }
  function ink(fill, stroke, thick = 2.4) { ctx.fillStyle = fill; ctx.strokeStyle = stroke; ctx.lineWidth = thick; ctx.lineJoin = ctx.lineCap = 'round'; ctx.stroke(); if (fill) ctx.fill(); }

  const stands = (h, i) => [h.x + h.v * late - left, between(FEET, h.y) - ground(h.x + h.v * late), between(SIZE, h.y), -Math.atan(slope(state, h.x)) * .8, seen[i]];
  const shadow = (h, i) => { const [x, y, size, lean] = stands(h, i); put('shadow', 0, x + 4 * size, y + 1, size * (1 - .2 * seen[i].high), lean); };
  function horse(h, i) {
    const [x, y, size, lean, it] = stands(h, i), who = i && (i - 1) % 5 + 1, waits = state.time < 0;
    if (x < -200 || x > wide + 200) return;
    const fall = it.hurt ? Math.sin(it.hurt * Math.PI) : 0;
    if (h.boost > 0) put('streamer', Math.floor(mod(age * 9, 4)), x, y, size, lean);
    if (waits) {
      /* They came from the naadam and still look away from it. At the signal all of them turn round at once. */
      const turn = within((state.time + .5 - i * 7 % 5 * .04) / .34, 0, 1), way = turn < .5 ? -1 : 1, rear = reduced.matches ? 0 : Math.sin(turn * Math.PI), restless = reduced.matches ? 0 : 1 + state.time / 2.4;
      put('stand', who, x + Math.sin(age * 5 + i * 2) * 1.5 * restless, y - rear * 15 * size, size, Math.sin(age * 7 + i * 1.7) * .022 * restless - way * rear * .4, way);
    } else put('rider-' + who, it.hurt > .4 ? 16 : Math.floor(mod(it.film, 1) * 8) + (h.v > FAST ? 0 : 8), x, y + fall * 4 * size, size, lean + fall * .06);
    if (h.spent) sweat(x, y, size);
    if (!i) {
      matrix(x + 20 * size, y - 166 * size + (reduced.matches ? 0 : Math.sin(age * 4) * 2));
      ctx.beginPath();
      ctx.moveTo(-12, -12); ctx.lineTo(0, -7); ctx.lineTo(12, -12); ctx.lineTo(0, 8); ctx.closePath();
      ink('', '#fdf6e4', 8);
      ink('#2b77b0', '#17404c', 3.4);
    }
  }
  function sweat(x, y, size) {
    for (let i = 0; i < 3; i++) {
      const t = mod(age * 1.1 + i / 3, 1);
      matrix(x + (86 - i * 16 - t * 26) * size, y - (140 + i * 4 + Math.sin(t * Math.PI) * 14) * size, size * (1 - t * .4), .9);
      ctx.beginPath();
      ctx.moveTo(0, -7); ctx.quadraticCurveTo(6, 3, 0, 5); ctx.quadraticCurveTo(-6, 3, 0, -7);
      ink('#cfeaf0', '#17404c', 3);
    }
  }

  function draw() {
    if (!state || !k) return;
    const calm = reduced.matches, light = LIGHT[state.race], jolt = calm ? 0 : shake;
    left = me.x + me.v * late - at * wide + Math.sin(age * 75) * 4 * jolt;
    sky += Math.cos(age * 63) * 3 * jolt;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.drawImage(backdrop, 0, 0);
    ['../cloud-1', '../cloud-2', '../cloud-3'].forEach((name, i) => {
      const picture = pictures[name], [w, h] = ART[name], size = [.42, .34, .3][i];
      if (picture) { matrix(mod(i * 410 + 90 - (calm ? 0 : light.wind * age * (1 - i * .2) + left * .03), wide + w * size) - w * size, [2, 48, -18][i], size); ctx.drawImage(picture, 0, 0, w, h); }
    });
    tile('far', state.race * 360 + (calm ? 0 : left * .08), 214 - 230 + (calm ? 0 : level * .1));
    tile('hills', state.race * 320 + (calm ? 0 : left * .25), 100 + (calm ? 0 : level * .25));
    lay('grass', -14000, Infinity, EDGE - 14);
    for (const {kind, x, to, lanes} of state.ground) if (x < left + wide + 60 && to > left - 160) {
      /* on high ground the stream is longer, so that its end is never seen */
      if (kind === 'stream') lay(kind, x - 55, x + 205, EDGE - 12, Math.max(200, 212 + ground(x))); else lanes.forEach((i, n) => lay(kind, x, to, FEET[i] - 26 * SIZE[i], 52 * SIZE[i], n));
    }
    const foot = x => 240 - ground(x), line = state.length + NOSE;
    for (const {name, n, x, flip} of sights) put(name, name === 'crowd' && !calm ? Math.floor(age * 4) % 2 : n, x - left, foot(x), .9, 0, flip);
    put('gate', 0, line - 25 - left, 250 - ground(line), .8);
    for (const x of [250, line]) put('line', 0, x - left, EDGE - ground(x));
    state.horses.forEach(shadow);
    const back = state.horses.map((_, i) => i).sort((a, b) => Math.round(state.horses[a].y * 20) - Math.round(state.horses[b].y * 20) || b - a);
    FEET.forEach((feet, n) => {
      for (const {kind, x, lane, taken} of state.things) if (lane === n && !taken) put(kind, 0, x - left, feet + 3 - ground(x), SIZE[n]);
      for (const i of back) if (Math.round(state.horses[i].y) === n) horse(state.horses[i], i);
      for (const {kind, x, y, age} of puffs) if (Math.round(y) === n && age >= 0) put(kind, Math.floor(age * ART[kind][2]), x - left, between(FEET, y) + 2 - ground(x), between(SIZE, y));
    });
    put('gate', 1, line + 22 - left, 398 - ground(line), 1.1);
    /* The grasses in front pass faster than the ground. No two stand at the same distance and every second is turned round, so nobody sees them come again. */
    if (!calm) for (let shift = left * 1.35, n = Math.floor(shift / 1600) - 1; n * 1600 < shift + wide; n++) put('reeds', 0, n * 1600 + 650 + mod(n * 733, 290) - shift, FLOOR + 24, 1, 0, n % 2 ? -1 : 1);
    if (light.land !== '#ffffff') {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalCompositeOperation = 'multiply';
      ctx.fillStyle = light.land;
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.globalCompositeOperation = 'source-over';
    }
    sky -= Math.cos(age * 63) * 3 * jolt;
    if (worded > 0) word.style.translate = `${(me.x - left + 60) / wide * steppe.clientWidth}px ${(between(FEET, me.y) - ground(me.x) - 176 * between(SIZE, me.y) + sky) * steppe.clientWidth / wide}px`;
  }

  /* ---------- size ---------- */
  function fit() {
    const {clientWidth: w, clientHeight: h} = steppe;
    if (!w || !h) return;
    const scale = Math.min(h / HIGH, w / WIDE);
    /* The pictures have 2 pixels for a unit: a canvas that is much finer than they are only costs time. */
    sharp = devicePixelRatio;
    k = Math.min(scale * sharp, 2.6);
    canvas.width = Math.round(w / scale * k);
    canvas.height = Math.round(h / scale * k);
    wide = w / scale;
    sky = h / scale - FLOOR;
    steppe.style.setProperty('--u', scale + 'px');
    if (state) { paintSky(); draw(); hud(); }
  }

  /* ---------- a race ---------- */
  function prepare(i) {
    now = i;
    state = start(i, Math.floor(Math.random() * 2 ** 31));
    me = state.horses[0];
    seen = state.horses.map((_, i) => ({film: i * .37, high: 0, hurt: 0}));
    puffs = [];
    ridden = {spent: 0, trips: 0, gallop: 0};
    late = beat = shake = ending = worded = 0;
    word.classList.remove('on');
    was = news = undefined;
    at = .29;
    level = height(state, 0);
    /* What one rides past; at the finish the whole naadam waits, on both sides of the line. */
    sights = [{name: 'wayside', n: 4, x: 470}];
    for (let x = 1500, n = i; x < state.length - 1500; x += 1300 + mod(n * 733, 900), n++) sights.push({name: 'wayside', n: n % 5, x, flip: n % 2 ? 1 : -1});
    sights.push({name: 'crowd', n: 0, x: state.length + NOSE - 430}, {name: 'crowd', n: 0, x: state.length + NOSE + 470});
    name.textContent = RACES[i].name;
    line.setAttribute('viewBox', '0 0 100 100');
    line.setAttribute('preserveAspectRatio', 'none');
    line.innerHTML = `<path d="M0 100L${Array.from({length: 101}, (_, n) => `${n} ${70 - height(state, state.length * n / 100) * .8}`).join('L')}L100 100Z"/>`;
    fit();
  }
  function go() {
    riding = true;
    chu.focus({preventScroll: true});
    if (state.time < -1) { say('You', 2.2); news = undefined; }
    run(true);
  }
  function halted() {
    riding = false;
    held.clear();
    lanes.length = 0;
    swipes.clear();
    chu.classList.remove('on');
    run(false);
  }
  function pause() {
    if (!riding || state.over) return;
    halted();
    [main] = show('A short rest', '', [], [['Go on', go], ['Start again', () => { prepare(now); go(); }], ['Other race', choose]]);
  }
  /* Kept at the line and not with the poster: who closes the window at once has ridden all the same. */
  function arrive() {
    const n = order(state).indexOf(0) + 1, took = Math.round(me.done * 10) / 10, key = 'race-' + RACES[now].id, before = best(key);
    result = {n, took, said: `${place(n)} of 10 in ${clock(took)}. ${faster(key, took) ? 'Your best time so far!' : `Your best: ${clock(before)}.`}`};
    if (n <= 5) score('race', now + 1);
  }
  function home() {
    halted();
    const {n, took, said} = result;
    const [title, picture, ...words] = verdict(n, now, {...ridden, gallop: ridden.gallop / took}), medal = el('i', 'medal');
    medal.style.setProperty('--n', picture);
    const again = ['Ride again', () => { prepare(now); go(); }], other = ['Other race', choose], next = ['Next race', () => { prepare(now + 1); go(); }];
    [main] = show(title, medal, [said, ...words], now < 4 && best('race') > now ? n <= 5 ? [next, again, other] : [again, next, other] : [again, other]);
  }
  function choose() {
    const open = best('race'), rows = RACES.map(({id, name, what, km}, i) => {
      const time = best('race-' + id);
      return make('button', {disabled: i > open, onclick: () => pick(i)}, el('b', '', name), el('span', '', what), el('span', '', `${km} km`),
        el('span', 'record', i > open ? `First five in ${RACES[i - 1].name} opens it` : time ? `Best ${clock(time)}` : 'Not ridden yet'));
    });
    const pick = i => { rows.forEach((row, n) => row.setAttribute('aria-pressed', n === i)); prepare(i); };
    const list = el('div', 'races', ...rows);
    list.role = 'group';
    list.ariaLabel = 'Races';
    roam(list, 'button');
    [main] = show('Naadam', list, ['Hold Space or Ch\u00fc\u00fc!, and your horse gallops. That costs strength.', 'Let go, and it canters and gets its strength back.',
      'Arrows or a swipe change the lane: past holes, stones, marsh and sand, to airag and khadag.'], [['Start', go]]);
    pick(Math.min(now, open));
    const wait = main;
    wait.disabled = true;
    wait.textContent = 'Getting the horses \u2026';
    load().then(() => { wait.disabled = false; wait.textContent = 'Start'; lead(win, wait); fit(); });
  }

  /* ---------- what happens ---------- */
  function say(text, long = 1.3) {
    word.textContent = text;
    worded = long;
    word.classList.add('on');
    if (!reduced.matches) word.animate([{scale: .5, opacity: 0}, {scale: 1.12, opacity: 1, offset: .6}, {scale: 1}], {duration: 220});
    news = text;
  }
  /* What was caught jumps from the horse into the bar. */
  function jump(kind) {
    if (reduced.matches) return;
    const body = win.body.getBoundingClientRect(), from = steppe.getBoundingClientRect(), to = meter.getBoundingClientRect(), thing = el('i', 'jump ' + kind), part = from.width / wide;
    const a = [from.x - body.x + (me.x - left + 40) * part, from.y - body.y + (between(FEET, me.y) - ground(me.x) - 70 + sky) * part], b = [to.x - body.x + to.width * within(me.stamina / 100, .05, .95), to.y - body.y + to.height / 2];
    win.body.append(thing);
    thing.animate([{translate: `${a[0]}px ${a[1]}px`, scale: .8}, {translate: `${(a[0] * 2 + b[0]) / 3}px ${Math.min(a[1], b[1]) - 50}px`, scale: 1.25, offset: .4, easing: 'ease-in'}, {translate: `${b[0]}px ${b[1]}px`, scale: .45}], {duration: 560, easing: 'ease-out'}).onfinish = () => {
      thing.remove();
      meter.animate([{scale: '1 1.35'}, {scale: 1}], {duration: 200});
    };
  }
  function happens({type, kind, horse: i}) {
    const h = state.horses[i];
    if (type === 'trip') { seen[i].hurt = 1; for (const dx of [30, 70]) puffs.push({kind: 'dust', x: h.x + dx, y: h.y, age: 0}); }
    if (type === 'splash') for (const dx of [45, 80, 115]) puffs.push({kind: 'splash', x: h.x + dx, y: h.y, age: dx > 45 ? -.1 : 0});
    if (i) return;
    if (type === 'go') play('chu');
    if (type === 'splash') play('splash');
    if (type === 'trip') { play('trip'); shake = 1; ridden.trips++; say(kind === 'stone' ? 'Stones' : 'A marmot hole'); }
    if (type === 'spent') { play('tired'); ridden.spent++; say('Tired: let go'); }
    if (type === 'airag') { play('airag'); say('Airag'); jump(type); }
    if (type === 'khadag') { play('khadag'); say('Khadag'); jump(type); }
    if (type === 'finish') { arrive(); const {n} = result; play(n === 1 ? 'win' : n <= 5 ? 'home' : 'good'); say(place(n) + '!'); news = ''; ending = 2.2; }
  }
  function frame(seconds) {
    age += seconds;
    late += seconds;
    while (late >= 1 / 60) {
      late -= 1 / 60;
      step(state, {gallop: held.size > 0, lane: lanes.shift() ?? 0}, 1 / 60).forEach(happens);
      if (me.gallop) ridden.gallop += 1 / 60;
    }
    if (state.time > 0) state.horses.forEach((h, i) => {
      const it = seen[i], film = it.film + Math.max(h.v, 160) / STRIDE[+(h.v > FAST)] / between(SIZE, h.y) * seconds;
      it.hurt = Math.max(0, it.hurt - seconds / .5);
      /* In the last picture of the film all four feet are in the air; in the third the hind legs push off. */
      it.high = Math.max(0, Math.cos((film + .06) * 2 * Math.PI));
      if (!i && Math.floor(film) > Math.floor(it.film)) play(h.gallop ? 'hoof' : 'canter');
      if (Math.floor(film - .3) > Math.floor(it.film - .3)) puffs.push({kind: h.under === 'marsh' || h.under === 'stream' ? 'splash' : 'dust', x: h.x - 50, y: h.y, age: 0});
      it.film = film;
    });
    puffs = puffs.filter(puff => (puff.age += seconds / .5) < 1);
    /* A narrow view shows less of what is coming, so there the horse stays further back. */
    at += (within(.27 + (me.v - 250) / 170 * .05, .25, .33) - (wide < 700 ? .07 : 0) - at) * soft(seconds, 1.4);
    level += (height(state, me.x) * .6 + height(state, me.x + 380) * .4 - level) * soft(seconds, 3);
    shake = Math.max(0, shake - seconds / .35);
    if (worded > 0 && (worded -= seconds) <= 0) word.classList.remove('on');
    sharp === devicePixelRatio ? draw() : fit();       /* the page was zoomed, or lies on another screen now */
    if ((beat += seconds) >= .1) { beat = 0; hud(); }
    if (ending > 0 && (ending -= seconds) <= 0) home();
  }

  /* ---------- what one reads: ten times a second is enough ---------- */
  function hud() {
    const n = order(state).indexOf(0) + 1, t = state.time;
    call.textContent = t >= .7 || !riding ? '' : t >= 0 ? 'Ch\u00fc\u00fc!' : 'Giingoo'.padEnd(12, 'o').slice(0, 4 + (t + 2.4) * 3.4);
    call.classList.toggle('go', t >= 0);
    if (t < 1) rank.textContent = '10 riders';
    else if (n !== was) {
      const big = el('b', '', place(n));
      rank.replaceChildren(big, ' of 10');
      if (was && !reduced.matches) big.animate([{scale: 1.5, translate: `0 ${n < was ? 5 : -5}px`}, {scale: 1, translate: 0}], {duration: 260, easing: 'ease-out'});
      news ??= '';
      was = n;
    }
    time.textContent = clock(me.done ?? Math.max(0, t));
    fill.style.transform = `scaleX(${me.stamina / 100})`;
    meter.ariaValueNow = Math.round(me.stamina);
    strength.dataset.mood = me.boost > 0 ? 'flies' : me.spent ? 'spent' : me.stamina < READY ? 'low' : 'well';
    mood.textContent = me.boost > 0 ? 'Khiimori: its spirit rises' : me.spent ? 'Let it rest past the mark' : me.gallop && me.stamina < Math.min(READY, (state.length - me.x) / 32) ? 'Let go soon' : '';
    lee.classList.toggle('on', me.lee && t > 0);
    up.ariaDisabled = me.lane === 0;
    down.ariaDisabled = me.lane === 2;
    const {clientWidth: w, clientHeight: h} = course;
    dots.forEach((dot, i) => { const part = within(state.horses[i].x / state.length, 0, 1); dot.style.transform = `translate(${part * (w - 22) + 4}px, ${-height(state, part * state.length) * .8 / 100 * h}px)`; });
    if (news !== undefined && (news || age - lastNews > 4) && riding && t > 1) { told.textContent = `${news ? news + '. ' : ''}${place(n)} of 10.`; news = undefined; lastNews = age; }
  }

  /* ---------- what one presses ---------- */
  const hold = (key, on) => { if (riding) { on ? held.add(key) : held.delete(key); chu.classList.toggle('on', held.size > 0); } };
  chu.onpointerdown = e => { if (e.button) return; chu.setPointerCapture(e.pointerId); hold(e.pointerId, true); };
  chu.onlostpointercapture = e => hold(e.pointerId, false);
  chu.onclick = e => { if (!e.detail) hold('click', !held.has('click')); };       /* a switch or a voice can only click */
  steppe.onpointerdown = e => {
    if (e.button || !riding) return;
    const {x, width} = steppe.getBoundingClientRect();
    steppe.setPointerCapture(e.pointerId);
    swipes.set(e.pointerId, {y: e.clientY});
    if (e.clientX > x + width / 2) hold(e.pointerId, true);
  };
  steppe.onpointermove = e => {
    /* One stroke is one lane, however long it is; a finger that rests or turns back begins another. */
    const stroke = swipes.get(e.pointerId), far = e.clientY - stroke?.y, way = Math.sign(far), same = way === stroke?.way && e.timeStamp - stroke.at < 120;
    if (!same && !(Math.abs(far) > 26)) return;
    if (!same) lanes.push(way);
    Object.assign(stroke, {y: e.clientY, way, at: e.timeStamp});
  };
  steppe.onlostpointercapture = e => { swipes.delete(e.pointerId); hold(e.pointerId, false); };
  win.body.oncontextmenu = e => e.preventDefault();

  const WAYS = {ArrowUp: -1, KeyW: -1, ArrowDown: 1, KeyS: 1};
  const pressed = e => {
    const down = e.type === 'keydown', urge = e.code === 'Space' || e.key === 'Enter' && (!down || e.target === chu);
    /* While Cmd is down a Mac does not say that another key was let go. */
    if (down && (e.ctrlKey || e.metaKey || e.altKey)) return hold('key', false);
    if (down && !e.repeat && (e.code === 'KeyP' || e.key === 'Escape') && (riding || main?.textContent === 'Go on')) { riding ? pause() : main.click(); return e.preventDefault(); }
    if (!riding) return;
    if (urge) hold('key', down); else if (down && e.code in WAYS) { if (!e.repeat) lanes.push(WAYS[e.code]); } else return;
    e.preventDefault();
  };
  win.el.addEventListener('keydown', pressed);
  win.el.addEventListener('keyup', pressed);
  /* Away from the window, by whatever way: the horses wait. */
  win.el.addEventListener('blur', () => setTimeout(() => { if (!document.hasFocus() || !win.el.contains(document.activeElement)) pause(); }), true);

  const shown = win.onshow, stop = win.onclose, watch = new ResizeObserver(fit);
  win.onshow = on => { shown(on); if (!on) pause(); else if (main && !riding) lead(win, main); };
  win.onclose = () => { riding = false; stop(); watch.disconnect(); };
  watch.observe(steppe);
  choose();
}

/* Naadam Archery: what one sees, presses and feels. The picture is a canvas with a camera that stands in the field, in metres; what one
   reads or presses is HTML. Where an arrow goes is decided in rules.js, which knows nothing of all this. */
import {best, score} from '../../progress.js';
import {play, reduced} from '../../settings.js';
import {make, roam} from '../../windows.js';
import {away, gallery, lead, loop, measure, mod, paintSky, pop, poster, soft, within} from '../stage.js';
import {ARROWS, PASS, ROUNDS, SUR, WEAK, path, start, step, wind} from './rules.js';

/* The box shows at least so many units. */
const WIDE = 520, HIGH = 454;
/* Pictures: width, height, frames, where in a frame its foot is, and how many metres a unit is. */
const ART = {
  '../sun': [600, 600], '../flames': [600, 600], '../spray': [320, 320], '../cloud-1': [620, 220], '../cloud-2': [440, 220], '../cloud-3': [560, 220],
  '../race/far': [1800, 230], '../race/hills': [1600, 200], field: [1400, 300], '../race/crowd': [900, 230, 2, 450, 214, .016], '../race/shadow': [170, 30, 1, 85, 15, .004], '../race/dust': [90, 60, 4, 45, 52, .014],
  archer: [300, 360, 5, 150, 348, .0054], judge: [150, 230, 9, 75, 220, .0096], pole: [170, 260, 6, 40, 250, .0125], sur: [60, 60, 4, 30, 54, SUR.wide / 44], tuft: [90, 70, 6, 45, 62, .0065], arrow: [200, 40], shaft: [40, 40, 1, 20, 20, .007],
};
const {pictures, load} = gallery('archery', Object.keys(ART));

/* The light of each round: a clear morning, noon, a golden evening. The sun: how far across, how far above the horizon, how large. */
const LIGHT = [
  {sky: ['#7fb5bd', '#cfe0d2', '#fbe3c8'], land: '#fff3e6', sun: [.8, 104, 100]},
  {sky: ['#5b9ba6', '#8dbcbb', '#e2e3c8'], land: '#ffffff', sun: [.3, 112, 96]},
  {sky: ['#b8705a', '#eb9f5c', '#fbd88c'], land: '#ffd9a6', sun: [.72, 76, 124]},
];
/* Where the camera stands before the shot: to the right of the archer, as high as a head, behind the string. `f`: how many units a metre
   has at one metre; `under`: how much of the picture lies below the horizon. LEAN: the same when the bow is drawn, higher up, so
   that the flight stays in the picture. NEAR: so far from the row it comes to rest. */
const HOME = {x: 1, y: 1.9, z: -7, f: 1250, under: 288}, LEAN = {...HOME, y: 2.9, z: -6, f: 2100, under: 258}, NEAR = 8, UNDER = 330;
/* CSS pixels of a full pull; what still counts as no wind at all, a little, much. */
const PULL = 200, BREEZE = [2.4, 4.6];
const JUDGES = [2.45, 3.1, 3.75];

const metres = n => n < .15 ? 'Just' : n < .95 ? `${Math.round(n * 10) * 10} cm` : `${Math.round(n)} m`;
const said = {short: by => `${metres(by)} short`, over: by => `${metres(by)} too high`, left: by => `${metres(by)} too far left`, right: by => `${metres(by)} too far right`};

/* What the poster says after a round: [title, picture, ...words]. The advice comes from what went wrong most. */
export function verdict(round, points, shots) {
  const many = test => shots.filter(test).length, aside = shots.filter(({miss}) => miss !== 'short' && miss !== 'over'), mean = aside.reduce((sum, {x}) => sum + x, 0) / (aside.length || 1);
  const advice = many(s => s.tremble > .3) > 1 ? 'Your hand trembled. Aim first, then draw, and let go before it tires.'
    : many(s => s.miss === 'short') > 2 ? 'Many arrows fell short. Draw past the mark that the last arrow left on the bar.'
      : many(s => s.miss === 'over') > 2 ? 'Many arrows flew over the row. Let go a little before the mark of the last one.'
        : Math.abs(mean) > .5 ? `Your arrows went to the ${mean < 0 ? 'left' : 'right'}. Aim against the wind: the khadag shows where it blows.`
          : 'After a good shot, draw to the same mark again and change only what the wind asks for.';
  if (points < PASS) return ['A day of practice', 1, advice];
  return [ROUNDS[round].title, round === 2 ? 2 : 0, ['That is what a good archer is called.', 'The title of the best archers of a province.', 'The title of the best archers of the whole country. The judges sing uukhai for you.'][round]];
}

export function archery(win) {
  const el = (tag, className, ...inside) => make(tag, {className}, ...inside);
  const canvas = make('canvas', {ariaLabel: 'An archer before a row of surs'}), ctx = canvas.getContext('2d', {alpha: false}), backdrop = make('canvas');
  canvas.role = 'img';
  const call = el('b', 'call go'), word = el('b', 'word'), vane = el('i', 'vane'), blows = el('span', ''), air = el('div', 'air', vane, blows);
  const steppe = el('div', 'steppe', canvas, air, call, word);
  const sum = el('span', 'rank'), name = el('span', ''), count = el('span', ''), halt = make('button', {className: 'halt', ariaLabel: 'Pause', title: 'Pause (P)', onpointerdown: e => { if (!e.isPrimary) pause(); }, onclick: () => pause()});
  const board = el('div', 'board', sum, name, count, halt);
  const fill = el('i', 'fill'), mark = el('i', 'mark'), meter = el('div', 'meter', fill, mark), mood = el('span', 'mood'), power = el('div', 'strength', el('span', '', 'Power'), mood, meter);
  const turn = (way, label) => make('button', {className: `part lane ${way < 0 ? 'left' : 'right'}`, ariaLabel: label, title: `${label} (arrow keys)`,
    onpointerdown: e => { if (e.button || !shooting) return; e.currentTarget.setPointerCapture(e.pointerId); turns.set(e.pointerId, way); }, onlostpointercapture: e => turns.delete(e.pointerId), onclick: e => { if (!e.detail) nudge = way * 8; }});
  const chu = make('button', {className: 'send chu', title: 'Hold to draw, let go to shoot (Space)'}, 'Draw', el('small', '', 'hold, let go to shoot')), told = make('p', {className: 'vh', role: 'status'});
  meter.role = 'meter';
  meter.ariaLabel = 'Power';
  win.body.classList.add('game', 'archery');
  win.body.append(steppe, board, el('div', 'panel', el('div', 'lanes', turn(-1, 'Aim to the left'), turn(1, 'Aim to the right')), power, chu), told);
  const show = poster(win), run = loop(win, frame);

  /* `held`: whatever holds the string, a key or a finger on the button. `turns`: whatever turns the bow. `grip`: the pull in the picture. */
  const held = new Set(), turns = new Map(), cam = {};
  let now = Math.min(best('archery'), 2), state, tufts, puffs, shooting = false, main, result, grip, nudge = 0, cancel = false;
  let k, sharp, wide, high, horizon, age = 0, late, beat, worded, spot, sing, freshest, trail;

  /* ---------- drawing: a place in the field is x to the right, y up and z away, in metres ---------- */
  /* Where on the picture that is, in units, and how many units a metre has there. */
  const see = (x, y, z) => { const size = cam.f / (z - cam.z); return [wide / 2 + (x - cam.x) * size + cam.x * cam.f / (state.distance - cam.z) * cam.turn, horizon + (cam.y - y) * size, size]; };
  /* Frame n of a picture, its foot at x, y, z. */
  function put(name, n, x, y, z, flip = 1, swell = 1, lens = 1) {
    const picture = pictures[name], [w, h, many = 1, footX, footY, metre] = ART[name];
    if (!picture || z - cam.z < 1) return;
    let [left, top, size] = see(x, y, z);
    left = wide / 2 + (left - wide / 2) * lens;
    top = horizon + (top - horizon) * lens;
    const scale = metre * size * swell * lens;
    if (left < -w * scale || left > wide + w * scale) return;
    ctx.setTransform(scale * k * flip, 0, 0, scale * k, left * k, top * k);
    ctx.drawImage(picture, n * picture.width / many, 0, picture.width / many, picture.height, -footX, -footY, w, h);
  }
  /* What is far away: it only grows with the lens. */
  function behind(name, size, low, shift = 0) {
    const picture = pictures[name], [w, h] = ART[name], far = size * Math.sqrt(cam.f / HOME.f);
    if (!picture) return;
    ctx.setTransform(k, 0, 0, k, 0, 0);
    for (let x = mod(wide / 2 + shift * far, w * far) - w * far; x < wide; x += w * far) ctx.drawImage(picture, x, horizon + low - h * far, w * far + .5, h * far);
  }
  function sur({x, y, z, red, across, turn, down}) {
    const picture = pictures.sur, [w, h] = ART.sur, [left, top, size] = see(x, y + SUR.high / 2, z), scale = ART.sur[5] * size * k, side = picture?.width / 4;
    if (!picture) return;
    const lies = across || down && Math.cos(turn * .5) < 0, c = Math.cos(down ? turn : 0) * scale, s = Math.sin(down ? turn : 0) * scale;
    ctx.setTransform(c, s, -s, c, left * k, top * k);
    ctx.drawImage(picture, (red + 2 * lies) * side, 0, side, picture.height, -30, -34, w, h);
  }
  /* An arrow, in the air or in the grass, from its nock to its head; larger than it is, or nobody would see it. */
  function arrow({x, y, z}, way) {
    const picture = pictures.arrow, long = 1.15, [ax, ay, size] = see(x - way[0] * long, y - way[1] * long + .03, z - way[2] * long), [bx, by] = see(x, y + .03, z), thick = size * .009 * k;
    if (!picture || z - way[2] * long - cam.z < 1) return;
    const dx = (bx - ax) / 184 * k, dy = (by - ay) / 184 * k, long2 = Math.hypot(dx, dy) || 1;
    ctx.setTransform(dx, dy, -dy / long2 * thick, dx / long2 * thick, ax * k, ay * k);
    ctx.drawImage(picture, -8, -20, 200, 40);
  }
  /* The arrow in the air, seen from behind: a thin shaft that runs away to its blunt head, and the feathers. */
  function dart({x, y, z}, way, swell) {
    const at = back => see(x - way[0] * back * swell, y - way[1] * back * swell + .03, z - way[2] * back * swell), [ax, ay, size] = at(1.15), [bx, by, far] = at(0);
    if (z - way[2] * 1.15 * swell - cam.z < 1) return;
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.lineCap = 'round';
    for (const [tone, more] of [['#3a2218', 2.4], ['#f0cf8e', 0]]) { ctx.strokeStyle = tone; ctx.lineWidth = Math.max(1, size * .022 * swell) + more; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke(); }
    ctx.beginPath();
    ctx.arc(bx, by, Math.max(1.5, far * .026 * swell), 0, 7);
    ink('#ecd9ae', '#3a2218', 2);
    put('shaft', 0, x - way[0] * 1.1 * swell, y - way[1] * 1.1 * swell + .03, z - way[2] * 1.1 * swell, 1, swell);
  }
  function ink(fill, stroke, thick) { ctx.fillStyle = fill; ctx.strokeStyle = stroke; ctx.lineWidth = thick; ctx.lineJoin = ctx.lineCap = 'round'; ctx.stroke(); ctx.fill(); }
  function dots() {
    ctx.setTransform(k, 0, 0, k, 0, 0);
    path(state).forEach((point, i) => {
      if (i % 2 || point.z < 5) return;
      const [x, y, size] = see(point.x, point.y, point.z);
      ctx.beginPath();
      ctx.ellipse(x, y, within(size * .045, 1.8, 4.2), within(size * .042, 1.7, 4), i, 0, 7);
      ink('#fdf6e4', '#56230f', 2);
    });
  }
  /* Where the bow points, above the row; pale: where it pointed the last time. */
  function aims(aim, pale) {
    const [x, y] = see(Math.tan(aim) * state.distance, 1, state.distance), down = pale ? 5 : 0;
    ctx.setTransform(k, 0, 0, k, x * k, (y + down) * k);
    ctx.globalAlpha = pale ? .55 : 1;
    ctx.beginPath();
    ctx.moveTo(-9, -10); ctx.lineTo(0, -6); ctx.lineTo(9, -10); ctx.lineTo(0, 6); ctx.closePath();
    if (!pale) ink('#fdf6e4', '#fdf6e4', 7);
    ink(pale ? '#fdf6e4' : '#2b77b0', '#17404c', pale ? 1.6 : 2.6);
    ctx.globalAlpha = 1;
  }
  /* A breath of air behind the arrow, thinner the older it is. */
  function streak() {
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#fdf6e4';
    const way = trail.filter(({z}) => z > cam.z + 1.5).map(({x, y, z}) => see(x, y, z));
    way.slice(1).forEach(([x, y], i) => { ctx.globalAlpha = .75 * (i + 1) / way.length; ctx.lineWidth = .8 + 2.6 * (i + 1) / way.length; ctx.beginPath(); ctx.moveTo(way[i][0], way[i][1]); ctx.lineTo(x, y); ctx.stroke(); });
    ctx.globalAlpha = 1;
  }
  /* The zurkhai, a line on the ground in front of the row. */
  function line() {
    const z = state.distance - 1.4, far = [[-2.3, z + .05], [2.3, z], [2.3, z - .09], [-2.3, z - .05]].map(([x, z]) => see(x, 0, z));
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.beginPath();
    far.forEach(([x, y]) => ctx.lineTo(x, y));
    ctx.closePath();
    ctx.lineWidth = 1.4;
    ctx.strokeStyle = ctx.fillStyle = '#f3e8c8';
    ctx.stroke();
    ctx.fill();
  }

  function draw() {
    if (!state || !k) return;
    const calm = reduced.matches, {distance, flight, phase, shots} = state, blow = wind(state), hard = Math.hypot(blow.x, blow.z), waves = calm ? 0 : Math.floor(age * (3 + hard * .6)) % 2, light = LIGHT[state.round];
    horizon = high - cam.under;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.drawImage(backdrop, 0, (LEAN.under - cam.under) * k);
    ['../cloud-1', '../cloud-2', '../cloud-3'].forEach((name, i) => {
      const picture = pictures[name], [w, h] = ART[name], size = [.36, .3, .26][i];
      if (picture) { ctx.setTransform(k, 0, 0, k, 0, 0); ctx.drawImage(picture, mod(i * 330 + 60 + (calm ? 0 : blow.x * age * .8), wide + w * size) - w * size, horizon - [150, 118, 166][i], w * size, h * size); }
    });
    behind('../race/far', .62, 12, state.round * 300 - 200);
    behind('../race/hills', .42, 12, state.round * 260);
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.fillStyle = '#93a14c';
    ctx.fillRect(0, horizon + 4, wide, high);
    if (pictures.field) { const size = Math.max((high - horizon + 8) / 290, wide / 1400) * Math.max(1, Math.sqrt(cam.f / HOME.f)); ctx.drawImage(pictures.field, wide / 2 - 700 * size, horizon - 8 * size, 1400 * size, 300 * size); }
    line();
    /* Everything that stands or lies in the field, from the farthest to the nearest. */
    const frame = (hard < BREEZE[0] ? 0 : hard < BREEZE[1] ? 2 : 4) + waves, way = blow.x < 0 ? -1 : 1, cheers = sing > 0;
    /* The archer does not grow as the far row does: one wants to see both. */
    const front = phase === 'aim' || state.since < .4 && !calm ? Math.min(1, HOME.f * 1.1 / cam.f) : 1;
    const things = [...tufts.map(([n, x, z, way]) => [z, () => put('tuft', n, x, 0, z, way)]),
      ...[-1, 1].map(side => [distance + 16, () => put('../race/crowd', cheers && !calm ? Math.floor(age * 4) % 2 : 0, side * 15, 0, distance + 16, side)]),
      [distance + .6, () => put('pole', frame, -3, 0, distance + .6, way)], [4, () => put('pole', frame, 2.6, front < 1 ? cam.y - HOME.y : 0, 4, way, .8, front)],
      ...JUDGES.map((x, i) => [distance + .3 + i * .15, () => put('judge', i * 3 + (cheers ? calm ? 1 : 1 + Math.floor(age * 3.4 + i * .4) % 2 : 0), x, 0, distance + .3 + i * .15)]),
      ...state.surs.map(it => [it.z - it.y * .01, () => { put('../race/shadow', 0, it.x, 0, it.z, 1, .36 / (1 + it.y)); sur(it); }]),
      ...shots.filter((_, i) => i < shots.length - 1 || !flight).map(({x, z, aim}) => [z, () => arrow({x, y: 0, z}, [Math.sin(aim), 0, Math.cos(aim)])]),
      ...puffs.map(({x, z, age}) => [z - .1, () => put('../race/dust', Math.floor(age * 4), x, 0, z, 1, .7)]),
      [0, () => put('archer', phase === 'aim' ? state.power < .12 ? 0 : state.power < .55 ? 1 : 2 : state.since < .3 ? 3 : 4, -.36, cam.y - HOME.y, 0, 1, 1, front)]];
    if (flight) {
      const {vx, vy, vz} = flight, fast = Math.hypot(vx, vy, vz) || 1, ahead = flight.slides || phase === 'judge' ? 0 : late, at = {x: flight.x + vx * ahead, y: Math.max(0, flight.y + vy * ahead), z: flight.z + vz * ahead}, to = [vx / fast, vy / fast, vz / fast], swell = phase === 'fly' ? within((at.z - cam.z) / 8, 1, 1.7) : 1;
      if (phase === 'fly' && !flight.slides) things.push([0, streak]);
      things.push([at.z, () => { put('../race/shadow', 0, at.x, 0, at.z, 1, .5); phase === 'fly' && !flight.slides ? dart(at, to, swell) : arrow(at, to); }]);
    }
    things.sort((a, b) => b[0] - a[0]).forEach(([, paint]) => paint());
    if (phase === 'aim') { if (shots.length) aims(shots.at(-1).aim, true); aims(state.aim); if (state.drawn) dots(); }
    if (light.land !== '#ffffff') {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalCompositeOperation = 'multiply';
      ctx.fillStyle = light.land;
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.globalCompositeOperation = 'source-over';
    }
    if (worded > 0 && spot) { const [x, y] = see(within(spot.x, -2, 2), .7, Math.max(spot.z, cam.z + 3)), part = steppe.clientWidth / wide, half = word.offsetWidth / 2; word.style.translate = `${within(x * part, half + 8, steppe.clientWidth - half - 8) - half}px ${within(y * part - 40, 60, steppe.clientHeight - 90)}px`; }
  }

  /* ---------- the camera ---------- */
  /* Close to the row one sees some metres on each side of it, on a narrow picture too. */
  const close = () => Math.min(wide / 5.9, 122) * NEAR;
  function look(seconds) {
    const {phase, flight, distance, power, shots} = state, calm = reduced.matches, to = (goal, fast) => { for (const key in goal) cam[key] = seconds ? cam[key] + (goal[key] - cam[key]) * soft(seconds, fast) : goal[key]; };
    /* The lean is done before the draw is, so that it is still while one looks for the right moment. */
    if (phase === 'aim') return to({...power > .1 && !calm ? LEAN : HOME, turn: 1}, 6);
    const x = (shots[state.arrow]?.hits ? shots[state.arrow].x * .3 : 0) + 1, rest = {x, y: 2, z: distance - NEAR, f: close(), under: UNDER, turn: 0};
    if (calm) return Object.assign(cam, rest);
    /* One movement: it starts with the arrow and catches up, so that both come to the row together, and rolls out after that. */
    if (phase === 'fly' && flight && !flight.slides) {
      const part = within((flight.z + flight.vz * late) / distance, 0, 1), after = part ** 1.25, from = LEAN.z, lens = part * part;
      cam.z = from + (rest.z - 3 - from) * after;
      for (const key of ['x', 'y', 'under']) cam[key] = LEAN[key] * (1 - lens) + rest[key] * lens;
      cam.turn = 1 - lens;
      cam.y = Math.max(cam.y, .4 + flight.y * .85);
      /* The row grows all the way, slowly at first. */
      const size = LEAN.f / (distance - LEAN.z);
      cam.f = (size + (rest.f / (NEAR + 3) - size) * part ** 4) * (distance - cam.z);
      return;
    }
    to({...rest, z: Math.min(rest.z, (flight ?? shots.at(-1)).z + (phase === 'fly' ? 4 : 0) - NEAR + 2)}, 9);
  }

  /* ---------- size ---------- */
  function fit() {
    const size = measure(steppe, canvas, WIDE, HIGH);
    if (!size) return;
    ({k, wide, high} = size);
    sharp = devicePixelRatio;
    if (!state) return;
    const light = LIGHT[state.round], [x, up, large] = light.sun, level = high - LEAN.under;
    paintSky(backdrop, canvas, pictures, {...light, sun: [x, level - up, large]}, {k, wide, horizon: level, foot: level});
    look(0);
    draw();
    hud();
  }

  /* ---------- a round ---------- */
  function prepare(i) {
    now = i;
    state = start(i, Math.floor(Math.random() * 2 ** 31));
    puffs = [];
    trail = [];
    late = beat = worded = sing = nudge = 0;
    freshest = undefined;
    word.classList.remove('on');
    call.textContent = '';
    mark.hidden = true;
    /* Grasses stand thick beside the way to the row and thin on it. */
    let n = i * 97 + 5;
    const roll = () => (n = n * 16807 % 2147483647) / 2147483647;
    for (let j = 0; j < 5; j++) roll();
    tufts = Array.from({length: 170}, () => { const side = roll() < .5 ? -1 : 1, far = roll(); return [Math.floor(roll() * 6), side * (roll() < .07 ? roll() * 2 : 2.1 + far ** 1.2 * 17), 1 + roll() * (state.distance + 22), roll() < .5 ? -1 : 1]; })
      .filter(([, x, z]) => Math.abs(x) > 2.6 || Math.abs(z - state.distance) > 5);
    name.textContent = ROUNDS[i].name;
    fit();
  }
  function go() {
    shooting = true;
    chu.focus({preventScroll: true});
    run(true);
  }
  /* Whoever is called away lets the string down. */
  function halted() {
    shooting = false;
    held.clear();
    turns.clear();
    grip = undefined;
    chu.classList.remove('on');
    if (state.phase === 'aim') { step(state, {cancel: true}, 0); hud(); }
    run(false);
  }
  function pause() {
    if (!shooting || result) return;
    halted();
    [main] = show('A short rest', '', [], [['Go on', go], ['Start again', () => { prepare(now); go(); }], ['Other round', choose]]);
  }
  /* Kept with the last arrow and not with the poster: who closes the window at once has shot all the same. */
  function keep() {
    const {points} = state, key = 'archery-' + ROUNDS[now].id, before = best(key);
    result = `${points} of ${5 * ARROWS} points. ${score(key, points) ? 'Your best so far!' : `Your best: ${before}.`}`;
    if (points >= PASS) score('archery', now + 1);
  }
  function home() {
    halted();
    const {points, shots} = state, [title, picture, ...words] = verdict(now, points, shots), medal = el('i', 'medal'), passed = points >= PASS, line = result;
    result = undefined;
    medal.style.setProperty('--n', picture);
    play(!passed ? 'good' : now === 2 ? 'win' : 'home');
    const again = ['Shoot again', () => { prepare(now); go(); }], other = ['Other round', choose], next = ['Next round', () => { prepare(now + 1); go(); }];
    [main] = show(title, medal, [line, ...words], now < 2 && best('archery') > now ? passed ? [next, again, other] : [again, next, other] : [again, other]);
  }
  function choose() {
    const open = best('archery'), rows = ROUNDS.map(({id, name, what, air}, i) => {
      const most = best('archery-' + id);
      return make('button', {disabled: i > open, onclick: () => pick(i)}, el('b', '', name), el('span', '', what), el('span', '', air),
        el('span', 'record', i > open ? 'Not open yet' : most ? `Best ${most} of ${5 * ARROWS}` : 'Not shot yet'));
    });
    const pick = i => { rows.forEach((row, n) => row.setAttribute('aria-pressed', n === i)); prepare(i); };
    const list = el('div', 'races', ...rows);
    list.role = 'group';
    list.ariaLabel = 'Rounds';
    roam(list, 'button');
    [main] = show('Naadam archery', list, ['Pull back anywhere in the picture and let go. The further, the stronger; to the left, and it flies to the right.',
      'Or hold Space to draw, and aim with the arrow keys.', `Red is worth 5, and less towards the ends. ${PASS} points open the next round.`], [['Start', go]]);
    pick(Math.min(now, open));
    const wait = main;
    wait.disabled = true;
    wait.textContent = 'Setting up the row \u2026';
    load().then(() => { wait.disabled = false; wait.textContent = 'Start'; lead(win, wait); fit(); });
  }

  /* ---------- what happens ---------- */
  function say(text, at, long = 1.6) {
    spot = at;
    worded = long;
    pop(word, text);
  }
  function happens(event) {
    const {type, x, z, points, miss, by} = event;
    if (type === 'draw') play('bend');
    if (type === 'loose') { play('loose'); mark.hidden = false; meter.style.setProperty('--ready', event.power); }
    if (type === 'land') { play('grass'); puffs.push({x, z, age: 0}); }
    if (type === 'hit') {
      play('strike');
      puffs.push({x, z, age: 0});
      sing = 2.2;
      say(points === 5 ? 'Red! 5 points' : points === 1 ? 'The neck: 1 point' : `${points} points`, {x, z}, 2.3);
    }
    if (type === 'miss') say(said[miss](by), {x, z});
    if (type === 'hit' || type === 'miss') {
      told.textContent = `${type === 'hit' ? `Uukhai! ${points} ${points === 1 ? 'point' : 'points'}` : said[miss](by)}. ${state.points} so far.`;
      if (state.shots.length === ARROWS) keep();
    }
    if (type === 'over') home();
  }
  function hands() {
    const way = nudge ? Math.sign(nudge) : Math.sign([...turns.values()].reduce((a, b) => a + b, 0)), input = {aim: way, pull: null, draw: held.size > 0, cancel};
    if (grip) {
      const {dx, dy} = grip, power = within(dy / grip.long, 0, 1);
      Object.assign(input, {pull: {x: within(dx / grip.long, -1, 1), power}, draw: power > .03 || state.drawn});
      /* A finger that comes and goes between two pictures has pulled all the same. */
      if (grip.gone) { if (power < WEAK && state.phase === 'aim' && !cancel) say('Pull back further', {x: 0, z: state.distance}, 1.2); grip = undefined; }
    }
    nudge -= Math.sign(nudge);
    cancel = false;
    return input;
  }
  function frame(seconds) {
    age += seconds;
    late += seconds;
    while (late >= 1 / 60 && shooting) {
      const {arrow} = state;
      late -= 1 / 60;
      step(state, hands(), 1 / 60).forEach(happens);
      trail = state.phase === 'fly' ? [...trail.slice(-9), {...state.flight}] : [];
      if (state.arrow !== arrow) { look(0); worded = 0; word.classList.remove('on'); }
    }
    if (!shooting) return;
    puffs = puffs.filter(puff => (puff.age += seconds / .5) < 1);
    if (worded > 0 && (worded -= seconds) <= 0) word.classList.remove('on');
    if (sing > 0) {
      const before = sing;
      sing -= seconds;
      if (before > 1.95 && sing <= 1.95) { play('uukhai'); pop(call, 'Uukhai!'); }
      if (sing <= 0) call.textContent = '';
    }
    look(seconds);
    sharp === devicePixelRatio ? draw() : fit();       /* the page was zoomed, or lies on another screen now */
    fill.style.transform = `scaleX(${state.power})`;
    if ((beat += seconds) >= .1) { beat = 0; hud(); }
  }

  /* ---------- what one reads: ten times a second is enough ---------- */
  function hud() {
    const {x, z} = wind(state), hard = Math.hypot(x, z);
    if (freshest !== state.points) {
      const big = el('b', '', state.points);
      sum.replaceChildren(big, ` of ${5 * ARROWS}`);
      if (freshest !== undefined && !reduced.matches) big.animate([{scale: 1.6}, {scale: 1}], {duration: 260, easing: 'ease-out'});
      freshest = state.points;
    }
    count.textContent = `Arrow ${state.arrow + 1} of ${ARROWS}`;
    blows.textContent = `${hard.toFixed(1)} m/s`;
    vane.style.rotate = `${Math.atan2(-z, x)}rad`;
    meter.ariaValueNow = Math.round(state.power * 100);
    power.dataset.mood = state.tremble ? 'spent' : 'well';
    fill.style.transform = `scaleX(${state.power})`;
    mood.textContent = state.tremble ? 'Your hand trembles' : '';
  }

  /* ---------- what one presses ---------- */
  const hold = (key, on) => { if (shooting) { on ? held.add(key) : held.delete(key); chu.classList.toggle('on', held.size > 0); } };
  chu.onpointerdown = e => { if (e.button) return; chu.setPointerCapture(e.pointerId); hold(e.pointerId, true); };
  chu.onpointercancel = () => { cancel = true; };
  chu.onlostpointercapture = e => hold(e.pointerId, false);
  chu.onclick = e => { if (!e.detail) hold('click', !held.has('click')); };       /* a switch or a voice can only click */
  steppe.onpointerdown = e => {
    if (e.button || !shooting || grip) return;
    steppe.setPointerCapture(e.pointerId);
    grip = {id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, dy: 0, long: within(win.body.clientHeight * .42, 130, PULL)};
  };
  steppe.onpointermove = e => { if (e.pointerId === grip?.id && !grip.gone) Object.assign(grip, {dx: e.clientX - grip.x, dy: e.clientY - grip.y}); };
  steppe.onpointercancel = e => { if (e.pointerId === grip?.id) { grip = undefined; cancel = true; } };
  steppe.onlostpointercapture = e => { if (e.pointerId === grip?.id) grip.gone = true; };
  win.body.oncontextmenu = e => e.preventDefault();

  const WAYS = {ArrowLeft: -1, KeyA: -1, ArrowRight: 1, KeyD: 1};
  const pressed = e => {
    const down = e.type === 'keydown', draws = e.code === 'Space' || e.key === 'Enter' && (!down || e.target === chu);
    /* While Cmd is down a Mac does not say that another key was let go. */
    if (down && (e.ctrlKey || e.metaKey || e.altKey)) { if (held.has('key')) cancel = true; turns.clear(); return hold('key', false); }
    if (down && !e.repeat && (e.code === 'KeyP' || e.key === 'Escape') && (shooting || main?.textContent === 'Go on')) {
      if (!shooting) main.click(); else if (e.key === 'Escape' && state.drawn) { cancel = true; grip = undefined; } else pause();
      return e.preventDefault();
    }
    if (!shooting) return;
    if (draws) hold('key', down); else if (e.code in WAYS) down ? turns.set(e.code, WAYS[e.code]) : turns.delete(e.code); else return;
    e.preventDefault();
  };
  win.el.addEventListener('keydown', pressed);
  win.el.addEventListener('keyup', pressed);
  away(win, pause);

  const shown = win.onshow, stop = win.onclose, watch = new ResizeObserver(fit);
  win.onshow = on => { shown(on); if (!on) pause(); else if (main && !shooting) lead(win, main); };
  win.onclose = () => { shooting = false; stop(); watch.disconnect(); };
  watch.observe(steppe);
  choose();
}

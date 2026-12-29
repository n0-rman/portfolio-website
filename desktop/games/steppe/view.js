/* Steppe Explorer: what one sees, presses and reads. The land is a canvas with a camera above the rider; everything one reads or presses is
   HTML. What can be done is decided in rules.js, which knows nothing of all this. */
import {best, discover, forget, found, score} from '../../progress.js';
import {play, reduced} from '../../settings.js';
import {make, roam} from '../../windows.js';
import {away, gallery, lead, loop, measure, mod, pop, poster, within} from '../stage.js';
import {BONES, FORDS, LAND, RIVER, SPOTS, STAND, THINGS} from './land.js';
import {ANIMAL_IDS, BONE_IDS, IDS, PLACE_IDS, SECRET_IDS, act, animals, bones, fresh, goal, near, places, rides, start, step, water, where} from './rules.js';
import {ANIMALS, DANGER, PLACES} from './world.js';

/* The box shows at least so many units. */
const WIDE = 460, HIGH = 420, KEPT = 'steppe:', TILE = [(LAND.right - LAND.left) / LAND.across, (LAND.low - LAND.top) / LAND.down], MANY = PLACE_IDS.length;
const {pictures, load} = gallery('steppe', ['things', 'chart']);
/* The ground is too large to be kept whole: only the tiles around the rider are. */
const tiles = new Map();
function tile(i, j) {
  const n = j * LAND.across + i;
  if (!tiles.has(n)) {
    const picture = new Image(), entry = {i, j, picture, ready: false};
    tiles.set(n, entry);
    picture.src = `desktop/art/steppe/ground-${n}.webp`;
    entry.wait = picture.decode().then(() => { entry.ready = true; }, () => {});
  }
  return tiles.get(n);
}
/* The tiles that this piece of the land shows, first and last across and down, `more` of them to every side. */
const seenBy = ({x, y}, wide, high, more = 0) => [within(Math.floor((x - LAND.left) / TILE[0]) - more, 0, LAND.across - 1), within(Math.floor((x + wide - LAND.left) / TILE[0]) + more, 0, LAND.across - 1), within(Math.floor((y - LAND.top) / TILE[1]) - more, 0, LAND.down - 1), within(Math.floor((y + high - LAND.top) / TILE[1]) + more, 0, LAND.down - 1)];
/* What moves: how many pictures, how many of them a second. What grazes now and then lifts its head. */
const LIVE = {fire: [4, 8], khiimori: [4, 6], singer: [2, 2.2], biyelgee: [4, 2.6], tovshuur: [2, 5], felt: [2, 1.4], muqam: [2, 3], atlas: [4, 2.6], grapple: [2, 1.6], bokh: [4, 4], milking: [2, 2.4], crane: [2, .5], saker: [2, .35], hunter: [2, .4]}, GRAZES = new Set(['takhi', 'deer', 'khulan', 'khavtgai', 'saiga', 'doe', 'bear']);
/* Who is painted here and not with the land, because they move or change. */
const PEOPLE = {grandma: 'grandma', herder: 'herder', girl: 'girl', musician: 'musician-0', cameleer: 'cameleer', hunter: 'hunter', reindeer: 'taiga', stallion: 'stallion', leopard: 'leopard'};
/* How high above a foot the sign of news hangs. */
const HEAD = {grandma: 96, ovoo: 130, spring: 110, rocks: 75, deer: 118, man: 86, takhi: 66, eggs: 42, dunes: 104, stallion: 88, leopard: 40, bin: 48, sign: 76, girl: 64, tuva: 92, oirat: 92, buryat: 96, kyrgyz: 92, uyghur: 100, inner: 78, mazaalai: 58, khavtgai: 96, khulan: 84, saiga: 74, argali: 78, khuder: 48, crane: 72, saker: 68};
const WAYS = {ArrowLeft: [-1, 0], KeyA: [-1, 0], ArrowRight: [1, 0], KeyD: [1, 0], ArrowUp: [0, -1], KeyW: [0, -1], ArrowDown: [0, 1], KeyS: [0, 1]};
const DEEP = {foot: 'Too deep to walk through. A horse would carry you across.', horse: 'Too deep here. Cross where the light stones lie.'};

export function steppe(win) {
  const el = (tag, className, ...inside) => make(tag, {className}, ...inside);
  const canvas = make('canvas', {ariaLabel: 'The steppe from above'}), ctx = canvas.getContext('2d', {alpha: false});
  canvas.role = 'img';
  const word = el('b', 'word'), aim = el('p', 'aim'), does = make('button', {className: 'send does', hidden: true, title: 'Space', onclick: () => meet()});
  const land = make('div', {className: 'steppe', tabIndex: 0, role: 'application', ariaLabel: 'The land. Arrow keys walk, Space talks or looks, M opens the map.'}, canvas, word, aim, does);
  const seen = el('span', ''), shagai = el('span', ''), herd = el('span', ''), chart = make('button', {className: 'small', textContent: 'Map', title: 'Map and notes (M)', onclick: () => rest()});
  const who = el('h3', ''), says = el('div', 'says'), more = make('button', {className: 'send', textContent: 'Next', onclick: () => next()}), talk = make('div', {className: 'talk', role: 'group', hidden: true}, who, says, more), told = make('p', {className: 'vh', role: 'status'});
  win.body.classList.add('game', 'wander');
  const board = el('div', 'board', seen, herd, shagai, chart), chat = on => { talk.hidden = !on; land.inert = board.inert = on; };
  win.body.append(land, board, talk, told);
  const show = poster(win), run = loop(win, frame);

  /* `held`: the keys that are down. `finger`: where a pointer is, in CSS pixels. `target`: where one walks to by oneself, and whom to meet there. */
  const held = new Set();
  let state, walking = false, main, lines, after, finger, target, k, scale, wide, high, sharp, age = 0, late = 0, camera, worded = 0, close, waves, news = [], aside, lift = 0;

  /* ---------- drawing ---------- */
  const on = (name, x, y) => { const [, , w, h, left, top] = THINGS[name]; return x + left < camera.x + wide && x + left + w / 2 > camera.x && y + top < camera.y + high && y + top + h / 2 > camera.y; };
  function put(name, x, y, flip) {
    const sheet = pictures.things;
    if (!sheet || !on(name, x, y) && !flip) return;
    const [sx, sy, w, h, left, top] = THINGS[name], way = flip ? -1 : 1;
    ctx.setTransform(k * way, 0, 0, k, (x - camera.x) * k, (y - camera.y) * k);
    ctx.drawImage(sheet, sx, sy, w, h, left, top, w / 2, h / 2);
  }
  function hero() {
    const {way, gone, going, flip, x, y} = state, on = rides(state), frame = going ? Math.floor(gone / (on ? 16.8 : 7)) % 8 : 0;
    if (on) return put(way === 'side' && !going ? 'ride-stand' : `ride-${way}-${frame}`, x, y, way === 'side' && flip);
    put(way === 'side' && !going ? 'walk-side-2' : `walk-${way}-${frame}`, x, y, way === 'side' && flip);
  }
  /* A small blue drop above whoever has something new. */
  function sign(x, y) {
    const bob = reduced.matches ? 0 : Math.sin(age * 3) * 2;
    ctx.setTransform(k, 0, 0, k, (x - camera.x) * k, (y - camera.y + bob) * k);
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.moveTo(-8, -11); ctx.lineTo(0, -7); ctx.lineTo(8, -11); ctx.lineTo(0, 4); ctx.closePath();
    for (const [tone, thick] of [['#fdf6e4', 7], ['#17404c', 2.8]]) { ctx.strokeStyle = tone; ctx.lineWidth = thick; ctx.stroke(); }
    ctx.fillStyle = '#2b77b0';
    ctx.fill();
  }
  /* Ten people hold hands and go round the fire with the sun. */
  function yokhor(add) {
    const [x, y] = SPOTS.buryat;
    if (Math.abs(x - state.x) > wide || Math.abs(y - state.y) > high) return;
    const turn = reduced.matches ? 0 : age * .3, beat = reduced.matches ? 0 : Math.floor(age * 3) % 2;
    for (let i = 0; i < 10; i++) {
      const a = turn + i * Math.PI / 5;
      add(`yokhor-${i % 2 ? 'woman' : 'man'}-${Math.sin(a) > 0 ? 'back' : 'front'}-${beat}`, x + 100 * Math.cos(a), y + 46 * Math.sin(a));
    }
  }
  /* Light lines that run down the river. */
  function river() {
    waves ??= [-.55, 0, .5].map((side, n) => {
      const path = new Path2D();
      RIVER.forEach(([x, y, half], i) => { const [ax, ay] = RIVER[Math.max(0, i - 1)], [bx, by] = RIVER[Math.min(RIVER.length - 1, i + 1)], long = Math.hypot(bx - ax, by - ay); if (i > 3 && x > -250) path.lineTo(x - (by - ay) / long * half * side, y + (bx - ax) / long * half * side); });
      return [path, [[14, 70, 22, 96], [20, 88, 10, 64], [12, 80, 24, 110]][n]];
    });
    ctx.setTransform(k, 0, 0, k, -camera.x * k, -camera.y * k);
    ctx.strokeStyle = '#e4f0e2b3';
    ctx.lineWidth = 2;
    ctx.lineCap = 'round';
    waves.forEach(([path, dash], n) => { ctx.setLineDash(dash); ctx.lineDashOffset = -(reduced.matches ? 0 : age * (17 + n * 4)); ctx.stroke(path); });
    ctx.setLineDash([]);
  }

  /* It snows beyond the mountains, and less and less on the ways that lead out of there. */
  function snow() {
    const thick = within(Math.min((180 - state.y) / 260, (state.y + 920) / 160, (state.x + 200) / 240), 0, 1);
    if (!thick) return;
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.fillStyle = '#fff';
    ctx.beginPath();
    for (let i = 0; i < 90 * thick; i++) {
      const near = 1 + i % 3 * .5, fall = reduced.matches ? 0 : age * 26 * near, x = mod(i * 97.3 + Math.sin(age * .8 + i) * 9 - camera.x * near * .8 - fall * .4, wide + 20) - 10, y = mod(i * 61.7 + fall - camera.y * near * .8, high + 20) - 10;
      ctx.moveTo(x + 2 * near, y);
      ctx.arc(x, y, 1.3 * near, 0, 7);
    }
    ctx.fill();
  }

  function draw() {
    if (!state || !k) return;
    const calm = reduced.matches, {x, y} = state, beat = calm ? 0 : Math.floor(age * 8) % 8, slow = calm ? 0 : Math.floor(age / 2.6);
    camera = {x: within(x - wide / 2, LAND.left, Math.max(LAND.left, LAND.right - wide)), y: within(y - 30 - high / 2, LAND.top, Math.max(LAND.top, LAND.low - high)) + lift};
    const [i0, i1, j0, j1] = seenBy(camera, wide, high), [a0, a1, b0, b1] = seenBy(camera, wide, high, 1);
    for (let i = a0; i <= a1; i++) for (let j = b0; j <= b1; j++) {
      const {picture, ready} = tile(i, j);
      if (i < i0 || i > i1 || j < j0 || j > j1) continue;
      /* Whole pixels, or a seam shows between two pictures. */
      const [left, right] = [i, i + 1].map(n => Math.round((LAND.left + n * TILE[0] - camera.x) * k)), [top, low] = [j, j + 1].map(n => Math.round((LAND.top + n * TILE[1] - camera.y) * k));
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      if (ready) ctx.drawImage(picture, left, top, right - left, low - top);
      else if (pictures.chart) { const {width, height} = pictures.chart, [w, h] = [width / LAND.across, height / LAND.down]; ctx.drawImage(pictures.chart, i * w, j * h, w, h, left, top, right - left, low - top); }
      else { ctx.fillStyle = '#7fb04f'; ctx.fillRect(left, top, right - left, low - top); }
    }
    for (const [n, {i, j}] of tiles) if (i < a0 - 1 || i > a1 + 1 || j < b0 - 1 || j > b1 + 1) tiles.delete(n);
    river();
    const things = [], add = (name, x, y, flip) => things.push([y, () => put(name, x, y, flip), name, x]);
    for (const [name, a, b] of STAND) {
      const [many, fast] = LIVE[name] ?? [], now = many ? `${name}-${calm ? 0 : mod(Math.floor(age * fast + a / 90), many)}` : GRAZES.has(name) && (slow + Math.round(a / 40)) % 3 ? name + '-graze' : name;
      if (on(now, a, b)) add(now, a, b);
    }
    yokhor(add);
    if (on('ovoo', ...SPOTS.ovoo)) things.push([SPOTS.ovoo[1] + .1, () => put('khadag-' + beat, ...SPOTS.ovoo)]);
    for (const id in PEOPLE) {
      const [a, b] = where(state, id), plays = id === 'musician' && state.seen.has('khuur') && !calm && Math.floor(age * 2.4) % 2;
      add(plays ? 'musician-1' : id === 'stallion' && slow % 3 ? 'stallion-graze' : id === 'hunter' ? `hunter-${calm ? 0 : Math.floor(age * LIVE.hunter[1]) % 2}` : PEOPLE[id], a, b);
    }
    /* The calf stands apart until the song has helped. */
    const [fed, thirsty] = [[30, 12], [90, 66]];
    add('calf', ...(state.seen.has('camels') ? fed : thirsty).map((off, i) => SPOTS.camels[i] + off));
    if (!rides(state)) add('bay', SPOTS.herder[0] - 135, SPOTS.herder[1] + 74);
    BONES.forEach(([a, b], i) => { if (!state.seen.has('bone-' + i)) add('bone-' + i % 4, a, b - (calm ? 0 : Math.max(0, Math.sin(age * 4 + i)) * 3)); });
    state.kids.forEach((kid, i) => kid.home ? add('kid', 735 + i * 32, 1140 + i % 2 * 12, i === 1) : add(kid.going && Math.floor(age * 7) % 2 || !kid.with && !calm && Math.floor(age * 2 + i) % 4 === 0 ? 'kid-hop' : 'kid', kid.x, kid.y, kid.flip));
    things.push([y, hero]);
    things.sort((a, b) => a[0] - b[0]).forEach(([foot, paint, name, a]) => {
      /* What hides the rider lets them shine through. */
      if (name && foot > y) { const [, , w, h, left, top] = THINGS[name]; if (h > 90 && a + left < x + 8 && a + left + w / 2 > x - 8 && foot + top < y - 22) ctx.globalAlpha = .5; }
      paint();
      ctx.globalAlpha = 1;
    });
    if (water(x, y)) {
      ctx.setTransform(k, 0, 0, k, (x - camera.x) * k, (y - camera.y) * k);
      ctx.strokeStyle = '#fdf6e4';
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.ellipse(0, -3, 30 + (state.going && !calm ? Math.sin(age * 14) * 4 : 0), 8, 0, 0, 7);
      ctx.stroke();
    }
    snow();
    for (const id of news) { const [a, b] = where(state, id); if (Math.abs(a - x) < wide && Math.abs(b - y) < high) sign(a, b - (HEAD[id] ?? 88)); }
  }

  /* ---------- size ---------- */
  function fit() {
    const size = measure(land, canvas, WIDE, HIGH);
    if (!size) return;
    ({k, scale, wide, high} = size);
    sharp = devicePixelRatio;
    draw();
  }

  /* ---------- what one reads ---------- */
  const text = (box, words) => { if (box.textContent !== words) box.textContent = words; };
  function hud() {
    news = Object.keys({...PEOPLE, ...HEAD}).filter(id => id in SPOTS && fresh(state, id) && !SECRET_IDS.includes(id));
    text(seen, `Places ${places(state)} of ${MANY}`);
    text(herd, `Animals ${animals(state)} of ${ANIMAL_IDS.length}`);
    text(shagai, `Bones ${bones(state)} of 12`);
    text(aim, goal(state));
    close = near(state);
    does.hidden = !close || !walking;
    if (close) text(does, close.word);
    does.ariaLabel = close ? `${close.word}: ${close.name}` : '';
  }
  function say(line, long = 3) {
    worded = long;
    told.textContent = line;
    pop(word, line);
  }
  const keep = ids => { ids?.forEach(id => discover(KEPT + id)); score('steppe', places(state)); };

  /* ---------- talking ---------- */
  function open(name, words, then) {
    halted();
    lines = [...words];
    after = then;
    who.textContent = name;
    talk.ariaLabel = name;
    chat(true);
    next();
  }
  /* What is known about an animal: how rare it is, and where it lives. */
  const card = ({status, note, home, where, many, threat}) => [
    el('span', 'rare', ...DANGER.map((word, i) => make('i', {className: i <= status ? 'on' : ''})), make('b', {textContent: DANGER[status]})), make('span', {className: 'note', textContent: note}),
    ...Object.entries({'Lives in': home, Where: where, 'How many': many, Danger: threat}).map(([what, text]) => el('span', 'fact-row', make('b', {textContent: what + ' '}), text))];
  function next() {
    if (!lines) return;
    if (lines.length) {
      const line = lines.shift();
      says.replaceChildren(...line.note ? card(line) : [line]);
      told.textContent = `${who.textContent}: ${says.textContent}`;
      more.textContent = lines.length ? 'Next' : 'Close';
      /* A long card must not lie on what it is about. */
      lift = Math.max(0, talk.offsetHeight / scale + 50 - high / 2);
      draw();
      return lead(win, more);
    }
    const then = after;
    lines = after = undefined;
    lift = 0;
    chat(false);
    go();
    then?.();
  }
  function meet() {
    if (!walking) return;
    const what = act(state);
    if (!what) return;
    const {id, name, words, place, secret, tea, animal, beside} = what;
    keep(what.news);
    hud();
    if (tea) return drink(tea);
    const song = place === 'khuur' || place === 'camels';
    play(song ? 'home' : place || secret || what.news.length ? 'good' : 'pick');
    open(animal?.name ?? name, animal ? [...words, animal] : words, place && id !== 'ovoo' ? () => say(`${PLACES[place].name}: ${places(state)} of ${MANY} places`) : secret ? () => say(`A secret! ${SECRET_IDS.filter(id => state.seen.has(id)).length} of 3`) : what.news.length && animal ? () => say(`Rare animals: ${animals(state)} of ${ANIMAL_IDS.length}`) : undefined);
    aside = beside && {at: beside, to: where(state, id)[0]};
  }
  function drink(which) {
    const all = which === 'feast';
    halted();
    play(all ? 'win' : 'home');
    const medal = el('i', 'medal'), many = places(state);
    medal.style.setProperty('--n', +all);
    [main] = show(all ? 'You know the land' : 'Tea with grandma', medal, all
      ? [`\u201cAll ${MANY} places! Now you can tell me something new.\u201d`, `You found ${SECRET_IDS.filter(id => state.seen.has(id)).length} of 3 secrets, ${bones(state)} of 12 bones and ${animals(state)} of ${ANIMAL_IDS.length} rare animals.`]
      : [`\u201c${many} places! Sit down, drink, and tell me everything.\u201d`, 'Grandma pours the milk tea. There is still more to find: you may ride out again.'], [['Ride on', go], ['Map', () => rest()]]);
  }

  /* ---------- the map with its notes ---------- */
  function rest(beasts = false) {
    if (!state || lines) return;
    halted();
    play('cloth');
    const dot = (className, [x, y]) => { const spot = el('i', className); spot.style.left = (x - LAND.left) / (LAND.right - LAND.left) * 100 + '%'; spot.style.top = (y - LAND.top) / (LAND.low - LAND.top) * 100 + '%'; return spot; };
    const ids = beasts ? ANIMAL_IDS : PLACE_IDS;
    const map = make('div', {className: 'region', role: 'img', ariaLabel: 'Map of the land'}, ...ids.filter(id => state.seen.has(id)).map(id => dot('pin', SPOTS[id === 'eagle' ? 'hunter' : id === 'khuur' ? 'musician' : id])), ...rides(state) ? FORDS.map(at => dot('shoal', at)) : [], dot('me', [state.x, state.y]));
    const note = make('p', {className: 'fact', role: 'status'}), rows = ids.map(id => {
      const {area, name, hint, words, status, where, many} = (beasts ? ANIMALS : PLACES)[id], known = state.seen.has(id);
      return make('button', {className: known ? 'known' : '', textContent: known ? name : `? ${area}`, onclick: () => pick(id, !known ? hint : beasts ? `${DANGER[status]}. ${where}. How many: ${many}.` : words.join(' '))});
    });
    const pick = (id, words) => { rows.forEach((row, i) => row.setAttribute('aria-pressed', ids[i] === id)); note.textContent = words; };
    const list = make('div', {className: 'notes', role: 'group', ariaLabel: beasts ? 'Rare animals' : 'Places'}, ...rows);
    roam(list, 'button');
    note.textContent = `Choose ${beasts ? 'an animal' : 'a place'} to read about it, or for a hint where to look.`;
    [main] = show(beasts ? 'Rare animals' : 'The land', el('div', 'atlas', map, note, list), [], [['Go on', go], [beasts ? 'Places' : 'Animals', () => rest(!beasts)], ['Start again', again]]);
  }
  function again() {
    [main] = show('Start again?', '', ['Everything you have found here will be forgotten: places, animals, bones, secrets and the horse.'], [['Keep it', go], ['Forget it all', () => { forget(KEPT); state = start(); hud(); go(); }]]);
  }

  /* ---------- the way ---------- */
  function go() {
    walking = true;
    hud();
    land.focus({preventScroll: true});
    run(true);
  }
  function halted() {
    walking = false;
    held.clear();
    finger = target = aside = undefined;
    state.going = false;
    does.hidden = true;
    worded = 0;
    word.classList.remove('on');
    draw();
  }
  function pause() { if (walking) rest(); }
  /* The place under a pointer. */
  const under = ({x, y}) => [camera.x + x / scale, camera.y + y / scale];
  function hands() {
    const [x, y] = [...held].reduce(([a, b], code) => [a + WAYS[code][0], b + WAYS[code][1]], [0, 0]);
    if (x || y) { target = undefined; return {x, y}; }
    if (finger?.leads) { const [a, b] = under(finger), dx = a - state.x, dy = b - state.y; return Math.hypot(dx, dy) > 14 ? {x: dx, y: dy} : {}; }
    return target ? {goal: target.at} : {};
  }
  function happens(event) {
    const {type} = event;
    keep(event.news);
    if (type === 'bone') { play('pick'); say(event.many === BONE_IDS.length ? 'All twelve bones!' : `An ankle bone: ${event.many} of 12`); }
    if (type === 'kid') { play('goat'); say(event.left ? 'A lost kid! It follows you.' : 'The last kid! Lead it home.'); }
    if (type === 'home') { play('goat'); say(`Home again: ${event.many} of 3 kids`); }
    if (type === 'round') { play('pick'); say(`${event.rounds} of 3 times round`); }
    if (type === 'deep') say(DEEP[rides(state) ? 'horse' : 'foot']);
    if (type === 'ford') play('splash');
    if (type === 'place') { play('good'); open(event.name, event.words, () => say(`${event.name}: ${places(state)} of ${MANY} places`)); }
    if (type === 'there') { const {id} = target ?? {}; target = undefined; if (id && near(state)?.id === id) meet(); }
    if (event.news || type === 'kid') hud();
  }
  function frame(seconds) {
    age += seconds;
    late += seconds;
    if (finger && !finger.leads && age - finger.since > .22) finger.leads = true;
    while (late >= 1 / 60) {
      late -= 1 / 60;
      if (walking) for (const event of step(state, hands(), 1 / 60)) happens(event);
      /* Who comes near enough on the way to somebody stops there. */
      if (walking && target?.id && near(state)?.id === target.id) { target = undefined; meet(); }
    }
    /* While one talks one steps to the side and turns round. */
    if (aside && step(state, {goal: aside.at}, seconds).some(({type}) => type === 'there')) { Object.assign(state, {way: 'side', flip: aside.to > state.x, going: false}); aside = undefined; }
    if (worded > 0 && (worded -= seconds) <= 0) word.classList.remove('on');
    if (walking) hud();
    sharp === devicePixelRatio ? draw() : fit();       /* the page was zoomed, or lies on another screen now */
  }

  /* ---------- what one presses ---------- */
  const spot = e => { const {left, top} = land.getBoundingClientRect(); return {x: e.clientX - left, y: e.clientY - top}; };
  land.onpointerdown = e => {
    if (e.button || !walking || finger || e.target === does) return;
    land.setPointerCapture(e.pointerId);
    finger = {id: e.pointerId, since: age, ...spot(e)};
    finger.from = {...finger};
    target = undefined;
  };
  land.onpointermove = e => {
    if (e.pointerId !== finger?.id) return;
    Object.assign(finger, spot(e));
    if (Math.hypot(finger.x - finger.from.x, finger.y - finger.from.y) > 12) finger.leads = true;
  };
  land.onpointercancel = e => { if (e.pointerId === finger?.id) finger = undefined; };
  /* A tap walks there by itself, and talks to whoever was tapped. */
  land.onlostpointercapture = e => {
    if (e.pointerId !== finger?.id) return;
    const at = under(finger), leads = finger.leads;
    finger = undefined;
    if (!walking || leads) return;
    let id, least = 46;
    for (const name of Object.keys({...PEOPLE, ...HEAD})) { const [x, y] = where(state, name), far = Math.hypot(at[0] - x, (at[1] - y + (HEAD[name] ?? 80) * .4) * .8); if (far < least) { least = far; id = name; } }
    if (id && near(state)?.id === id) return meet();
    target = {at: id ? where(state, id) : at, id};
  };
  win.body.oncontextmenu = e => e.preventDefault();

  const pressed = e => {
    const down = e.type === 'keydown';
    if (!down) return void held.delete(e.code);
    /* While Cmd is down a Mac does not say that another key was let go. */
    if (e.ctrlKey || e.metaKey || e.altKey) return held.clear();
    if (!e.repeat && ['KeyM', 'KeyP', 'Escape'].includes(e.code)) {
      if (walking) rest(); else if (lines && e.code === 'Escape') { lines = []; next(); } else if (main?.isConnected && !main.closest('[hidden]')) main.click(); else return;
      return e.preventDefault();
    }
    if (lines && e.repeat && [' ', 'Enter'].includes(e.key)) return e.preventDefault();
    if (!walking) return;
    if (e.code in WAYS) held.add(e.code);
    else if (e.code === 'KeyE' || [' ', 'Enter'].includes(e.key) && e.target === land) { if (!e.repeat) meet(); } else return;
    e.preventDefault();
  };
  win.el.addEventListener('keydown', pressed);
  win.el.addEventListener('keyup', pressed);
  away(win, pause);

  const shown = win.onshow, stop = win.onclose, watch = new ResizeObserver(fit);
  win.onshow = on => { shown(on); if (!on) pause(); else if (main && !walking) lead(win, main); };
  win.onclose = () => { walking = false; stop(); watch.disconnect(); };
  watch.observe(land);

  state = start(IDS.filter(id => found(KEPT + id)));
  hud();
  const known = best('steppe') > 0 || state.seen.has('hello');
  [main] = show('Steppe Explorer', el('i', 'scenery'), ['Walk with the arrow keys, or hold a finger or the mouse where you want to go. Press Space, or tap, to talk and to look.', 'Eighteen places and ten rare animals wait for you, and a few things that nobody will tell you about.'], [[known ? 'Go on' : 'Start', go]]);
  const wait = main, label = wait.textContent;
  wait.disabled = true;
  wait.textContent = 'Unfolding the map \u2026';
  /* The land around the rider comes first. */
  const [i0, i1, j0, j1] = seenBy({x: state.x - WIDE / 2, y: state.y - HIGH / 2}, WIDE, HIGH), first = [];
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) first.push(tile(i, j).wait);
  Promise.all([load(), ...first]).then(() => { wait.disabled = false; wait.textContent = label; lead(win, wait); fit(); });
}

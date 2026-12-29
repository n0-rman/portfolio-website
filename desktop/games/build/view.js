/* Build a Ger: what one sees, drags and presses. The ger is drawn on a canvas from the parts that tools/build.py painted; the heap below it
   is HTML. What holds and what does not is decided in rules.js, which knows nothing of all this. */
import {best, faster, score} from '../../progress.js';
import {play, reduced, taps} from '../../settings.js';
import {make, roam} from '../../windows.js';
import {gallery, lead, loop, measure, mod, paintSky, pop, poster, soft, within} from '../stage.js';
import {GER, PARTS} from './parts.js';
import {FILLS, KINDS, LEVELS, back, build, covers, done, early, full, joints, left, loose, places, start, tilt} from './rules.js';

/* The box shows at least so many units. */
const WIDE = 500, HIGH = 404;
/* Pictures: width, height, frames, where in a frame its foot is. */
const ART = {
  '../sun': [600, 600], '../flames': [600, 600], '../spray': [320, 320], '../cloud-1': [620, 220], '../cloud-3': [560, 220], '../race/far': [1800, 230], '../race/hills': [1600, 200], '../archery/field': [1400, 300],
  hold: [120, 150, 11, 80, 140], '../camp/pull': [190, 156, 8, 110, 146], '../camp/cart': [210, 110, 1, 105, 102], '../camp/herd': [270, 90, 1, 135, 84], '../race/dust': [90, 60, 4, 45, 52], parts: [950, 0],
};
const {pictures, load} = gallery('build', Object.keys(ART));
/* The light of each ger: morning, noon, afternoon, evening. The sun: how far across, how far above the horizon, how large. */
const LIGHT = [
  {sky: ['#7fb5bd', '#cfe0d2', '#fbe3c8'], land: '#fff3e6', sun: [.16, 96, 92]},
  {sky: ['#5b9ba6', '#8dbcbb', '#e2e3c8'], land: '#ffffff', sun: [.84, 118, 92]},
  {sky: ['#6a9c9c', '#c9cfa8', '#f6d79a'], land: '#ffeccb', sun: [.88, 92, 104]},
  {sky: ['#b8705a', '#eb9f5c', '#fbd88c'], land: '#ffd9a6', sun: [.12, 72, 116]},
];
/* Something true about each size; from the article on the ger in the Mongolian Wikipedia. */
const FACTS = ['A ger is named after the number of its walls.', 'A ger with four walls has 60 roof poles, and four of them lie over the door.',
  'Most herders live in a ger with five or six walls.', 'The light that falls through the crown tells herders what time of day it is.'];
const SINGLE = Object.keys(KINDS).filter(kind => !(kind in FILLS)), ORDER = Object.keys(KINDS);
/* Which frame of tiles.webp a piece is made of, and what stands at its ends. */
const TILE = {walls: 0, poles: 1, felt: 2, hammer: 3, horns: 4, wave: 5, door: 6, red: 7, blue: 8, gold: 9};
/* The door is narrower than the other parts. Where part n begins, in degrees clockwise from the middle of the door. */
const edge = n => n ? GER.door + (n - 1) * GER.step : -GER.door, RAD = Math.PI / 180, FAR = [6, 5, 7, 4, 8], NEAR = [3, 9, 2, 10, 1, 11];
/* The ornament counts from the door to both sides. How far to the right of the door the middle of a piece of it is. */
const front = n => n > 6 ? 12 - n : -n, rim = half => Math.sign(half) * GER.side * Math.sin(GER.eave[Math.floor(Math.abs(half))] * RAD);
const aside = (at, long) => { const all = covers(at, long).map(front); return (rim(Math.min(...all) - .5) + rim(Math.max(...all) + .5)) / 2; };

export function construct(win) {
  const el = (tag, className, ...inside) => make(tag, {className}, ...inside);
  const canvas = make('canvas', {ariaLabel: 'The place where the ger is built'}), ctx = canvas.getContext('2d', {alpha: false}), backdrop = make('canvas');
  canvas.role = 'img';
  const word = el('b', 'word'), dot = el('i', 'dot'), level = make('div', {className: 'level', hidden: true}, dot), steppe = el('div', 'steppe', canvas, level, word);
  const name = el('b', ''), count = el('span', ''), undo = make('button', {className: 'small', textContent: 'Take back', title: 'Take the last piece back (Backspace)', onclick: () => takeBack()}), menu = make('button', {className: 'small', textContent: 'Menu', onclick: () => pause()});
  const board = el('div', 'board', name, count, undo, menu), rule = el('p', 'rule'), pieces = el('div', 'pieces'), heap = el('div', 'heap'), other = make('button', {className: 'small other', textContent: 'The heap', onclick: () => { open(); heap.querySelector('button:enabled')?.focus({preventScroll: true}); }}), panel = el('div', 'panel', rule, other, pieces, heap), told = make('p', {className: 'vh', role: 'status'});
  pieces.role = heap.role = 'group';
  pieces.ariaLabel = 'Pieces';
  heap.ariaLabel = 'The heap';
  win.body.classList.add('game', 'builder');
  win.body.append(steppe, board, panel, told);
  roam(heap, 'button');
  roam(pieces, 'button');
  const show = poster(win), run = loop(win, frame);

  /* `hand`: the piece one holds, `at`: where it would lie, `drag`: the finger or the mouse that carries it, else it is moved with keys or by pressing the place. */
  let now = Math.min(best('build'), LEVELS.length - 1), state, kind, hand, ghost, main, building = false, k, wide, high, sharp, scale, horizon, foot, age = 0, worded = 0, fresh, fallen, lean = {x: 0, y: 0}, ending = 0, end, puffs = [], smoke = 0;

  /* ---------- drawing ---------- */
  function put(name, n, x, y, size = 1, flip = 1) {
    const picture = pictures[name], [w, h, many = 1, footX, footY] = ART[name];
    if (!picture) return;
    ctx.setTransform(size * k * flip, 0, 0, size * k, x * k, y * k);
    ctx.drawImage(picture, n * picture.width / many, 0, picture.width / many, picture.height, -footX, -footY, w, h);
  }
  /* A part of the ger where it belongs; dx, dy: so far away from there, turn: in radians round its middle. */
  function own(name, dx = 0, dy = 0, turn = 0) {
    const [x, y, w, h, left, top] = PARTS[name], c = Math.cos(turn) * k, s = Math.sin(turn) * k;
    if (!pictures.parts) return;
    ctx.setTransform(c, s, -s, c, (wide / 2 + left + w / 4 + dx) * k, (foot + top + h / 4 + dy) * k);
    ctx.drawImage(pictures.parts, x, y, w, h, -w / 4, -h / 4, w / 2, h / 2);
  }
  const spot = (angle, high, far = GER.side) => [-far * Math.sin(angle * RAD), far * GER.flat * Math.cos(angle * RAD) - high];
  function behind(name, size, low, shift) {
    const picture = pictures[name], [w, h] = ART[name];
    if (!picture) return;
    ctx.setTransform(k, 0, 0, k, 0, 0);
    for (let x = mod(wide / 2 + shift * size, w * size) - w * size; x < wide; x += w * size) ctx.drawImage(picture, x, horizon + low - h * size, w * size + .5, h * size);
  }
  /* What stands, and with it the piece in the hand and the one that falls: each as [parts, how it is drawn]. */
  function set() {
    const stand = Object.fromEntries(ORDER.map(kind => [kind, []]));
    for (const piece of state.set) {
      const part = piece.id === fresh?.id ? 1 - (1 - fresh.age) ** 3 : 1;
      stand[piece.kind].push({...piece, alpha: Math.min(1, part * 2), dy: (part - 1) * 46});
    }
    if (hand && hand.at !== undefined) stand[hand.kind].push({...hand, alpha: .62, dy: reduced.matches ? -3 : -4 + 2 * Math.sin(age * 5)});
    if (fallen) stand[fallen.kind].push({...fallen, alpha: Math.min(1, 2 - 2 * fallen.age), dx: Math.sin(fallen.age * 40) * 5 * (1 - fallen.age), dy: Math.max(0, fallen.age - .4) * 60});
    return stand;
  }
  const drawn = ({alpha = 1, dx = 0, dy = 0}, name) => { ctx.globalAlpha = Math.max(0, alpha); own(name, dx, dy); ctx.globalAlpha = 1; };
  function each(list, order, name) { for (const n of order) for (const piece of list) if (covers(piece.at, piece.long).includes(n)) drawn(piece, name(n, piece)); }
  function ribbons(walls, far) {
    for (const piece of walls) for (const [tone, n, way] of [[piece.left, piece.at, 1], [piece.right, piece.at + piece.long, -1]]) {
      const angle = edge(n) + way * 3.4, [x, y] = spot(angle, GER.wall - 10), [, , , , , top] = PARTS[tone];
      if (tone !== 'door' && (angle > 100 && angle < 260) === far) drawn({...piece, dx: (piece.dx ?? 0) + x, dy: (piece.dy ?? 0) + y - top - 10}, tone);
    }
  }
  function ger() {
    const stand = set(), {door, walls, girth, crown, poles, felt, roof, canvas: cover, ropes, flap, band} = stand, ties = joints(state, 'felt'), solid = list => list.some(({alpha}) => alpha === 1);
    const seams = far => ties.filter(n => (edge(n) > 97 && edge(n) < 263) === far).forEach(n => own(`seam-${n}`));
    own('floor');
    if (!solid(roof)) {
      each(felt, FAR, n => `felt-${n}`);
      seams(true);
      each(walls, FAR, n => `walls-${n}`);
      ribbons(walls, true);
      girth.forEach(piece => drawn(piece, 'girth-far'));
      each(poles, [...FAR, 3, 9], n => `poles-${n}`);
      crown.forEach(piece => drawn(piece, 'posts'));
      each(poles, [2, 10, 1, 11, 0], n => `poles-${n}`);
    }
    const hub = () => crown.forEach(piece => { ctx.globalAlpha = piece.alpha; own('crown', lean.x * 1.6, (piece.dy ?? 0) + Math.abs(lean.x) * .5 + lean.y * .9, lean.x * .035); ctx.globalAlpha = 1; });
    if (!solid(roof)) hub();
    if (!solid(cover)) {
      each(walls, NEAR, n => `walls-${n}`);
      ribbons(walls, false);
      girth.forEach(piece => drawn(piece, 'girth'));
      each(felt, NEAR, n => `felt-${n}`);
      seams(false);
      roof.forEach(piece => drawn(piece, 'roof'));
    }
    cover.forEach(piece => drawn(piece, 'canvas'));
    if (roof.length) hub();
    ropes.forEach(piece => drawn(piece, 'ropes'));
    door.forEach(piece => drawn(piece, 'door'));
    each(band, [3, 9, 2, 10, 1, 11, 0], (n, {pattern}) => `${pattern}-${front(n)}`);
    flap.forEach(piece => drawn(piece, 'flap'));
  }
  /* Two who help. One has ready what comes next; the other pulls a rope tight as soon as it lies, until the next piece stands. */
  function help(beat) {
    const next = ORDER.findIndex(kind => !full(state, kind)), rope = {girth: GER.wall - 14, ropes: 66}[state.set.at(-1)?.kind], x = Math.min(292, wide / 2 - 26);
    if (next >= 0 && (hand?.kind !== ORDER[next] || hand.long)) put('hold', next, wide / 2 - x, foot + (x < 292 ? 112 : 84) - (beat % 4 > 1), 1, -1);
    if (rope) put('../camp/pull', beat, wide / 2 + x, foot + spot(Math.asin((x - 86) / GER.side) / RAD, rope)[1] + 87, .95);
  }
  function draw() {
    if (!state || !k) return;
    const calm = reduced.matches, light = LIGHT[state.level], beat = calm ? 0 : Math.floor(age * 4) % 8;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.drawImage(backdrop, 0, 0);
    ['../cloud-1', '../cloud-3'].forEach((name, i) => {
      const picture = pictures[name], [w, h] = ART[name], size = [.34, .28][i];
      if (picture) { ctx.setTransform(k, 0, 0, k, 0, 0); ctx.drawImage(picture, mod(i * 390 + 40 + (calm ? 0 : age * 5), wide + w * size) - w * size, horizon - [128, 96][i], w * size, h * size); }
    });
    behind('../race/far', .55, 10, state.level * 300 - 120);
    behind('../race/hills', .4, 10, state.level * 260);
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.fillStyle = '#93a14c';
    ctx.fillRect(0, horizon + 2, wide, high);
    if (pictures['../archery/field']) { const size = Math.max((high - horizon + 8) / 290, wide / 1000); ctx.drawImage(pictures['../archery/field'], 700 - wide / 2 / size, 0, wide / size, 300, 0, horizon - 8, wide, 300 * size); }
    put('../camp/herd', 0, wide / 2 - 236, horizon + 34, .5);
    put('../camp/cart', 0, wide / 2 + 252, horizon + 66, .78, -1);
    ger();
    if (!ending) help(beat);
    for (const {x, y, age: old, size} of puffs) { ctx.globalAlpha = 1 - old * .6; put('../race/dust', Math.min(3, Math.floor(old * 4)), wide / 2 + x, foot + y, size); }
    ctx.globalAlpha = 1;
    if (light.land !== '#ffffff') {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalCompositeOperation = 'multiply';
      ctx.fillStyle = light.land;
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.globalCompositeOperation = 'source-over';
    }
  }
  function fit() {
    const size = measure(steppe, canvas, WIDE, HIGH);
    if (!size) return;
    ({k, wide, high, scale} = size);
    sharp = devicePixelRatio;
    foot = high - 122;
    horizon = foot - 126;
    if (!state) return;
    const light = LIGHT[state.level], [x, up, large] = light.sun;
    paintSky(backdrop, canvas, pictures, {...light, sun: [x, horizon - up, large]}, {k, wide, horizon, foot: horizon});
    draw();
  }

  /* ---------- the heap and the pieces ---------- */
  function card(piece) {
    const {kind, long, id} = piece, body = el('span', 'lath');
    if (kind in FILLS) {
      body.style.setProperty('--n', TILE[piece.pattern ?? kind]);
      body.append(...Array.from({length: long}, () => el('i', '')));
      for (const [end, side] of [[piece.left, 'left'], [piece.right, 'right']]) if (end) { const tie = el('i', `end ${side}`); tie.style.setProperty('--n', TILE[end]); body.append(tie); }
    } else { body.className = 'ware'; body.style.setProperty('--n', ORDER.indexOf(kind)); }
    const size = long ? `, ${long} ${long === 1 ? 'part' : 'parts'} long` : '', look = piece.pattern ? `, ${{hammer: 'hammers', horns: 'horns', wave: 'waves'}[piece.pattern]}` : piece.left ? `, left ${piece.left === 'door' ? 'plain' : piece.left}, right ${piece.right === 'door' ? 'plain' : piece.right}` : '';
    const button = make('button', {className: 'piece', ariaLabel: KINDS[kind].name + size + look, onclick: e => { if (!e.detail) hand?.id === id ? place() : choose(piece); }}, body);
    button.dataset.id = id;
    grab(button, () => piece);
    return button;
  }
  /* The heap lies in the right order for the first ger only. */
  const lying = () => state.level ? ORDER.map((kind, i) => [Math.sin((i + 1) * 91.7 * (state.level + 2)) * 1e4 % 1, kind]).sort(([a], [b]) => a - b).map(([, kind]) => kind) : ORDER;
  function lay() {
    heap.replaceChildren(...lying().map(kind => {
      const thing = el('i', 'ware'), button = make('button', {className: 'pile', disabled: full(state, kind), onclick: e => { if (!e.detail || kind in FILLS) open(kind, !e.detail); }}, thing, KINDS[kind].name);
      thing.style.setProperty('--n', ORDER.indexOf(kind));
      button.dataset.kind = kind;
      if (SINGLE.includes(kind)) grab(button, () => { open(kind); return left(state).find(piece => piece.kind === kind); });
      return button;
    }));
    open(kind && !full(state, kind) ? kind : undefined);
  }
  function open(what, keys = false) {
    if (hand && hand.kind !== what) drop();
    kind = what;
    /* A phone has room for the heap or for the pieces of one kind. */
    panel.classList.toggle('sorting', Boolean(kind));
    for (const button of heap.children) button.setAttribute('aria-pressed', button.dataset.kind === kind);
    pieces.replaceChildren(...kind ? left(state).filter(piece => piece.kind === kind).map(card) : []);
    rule.textContent = kind ? `${KINDS[kind].name}: ${KINDS[kind].rule}` : done(state) ? 'The smoke rises. Somebody has made tea.' : state.set.length ? 'What comes next?' : 'What comes first? Carry it to the floor.';
    if (keys) pieces.firstChild?.focus({preventScroll: true});
    hud();
  }
  function hud() {
    name.textContent = LEVELS[state.level].name;
    count.textContent = `${state.moves} ${state.moves === 1 ? 'move' : 'moves'}`;
    undo.disabled = !loose(state) || done(state);
    level.hidden = !full(state, 'crown') || full(state, 'poles');
  }

  /* ---------- the hand ---------- */
  function say(text, at = [wide / 2, foot - 226]) {
    told.textContent = text;
    worded = 2.6;
    pop(word, text);
    const [x, y] = at.map(n => n * scale), half = word.offsetWidth / 2;
    word.style.translate = `${within(x - half, 6, Math.max(6, steppe.clientWidth - 2 * half - 6))}px ${within(y, 8, steppe.clientHeight - word.offsetHeight - 8)}px`;
  }
  /* The place that is nearest to a point of the picture, as a direction from the middle of the ger. */
  function nearest(piece, clientX, clientY) {
    const box = canvas.getBoundingClientRect(), x = (clientX - box.x) / scale - wide / 2, y = (clientY - box.y) / scale - foot, free = places(state, piece);
    if (!(piece.kind in FILLS)) return 0;
    if (piece.kind === 'band') {
      const off = at => Math.abs(aside(at, piece.long) - x);
      return free.sort((a, b) => off(a) - off(b))[0];
    }
    const angle = mod(Math.atan2(-x, (y + (piece.kind === 'poles' ? 150 : 52)) / GER.flat) / RAD + GER.door, 360), across = 2 * GER.door;
    const from = (angle < across ? angle / across : 1 + (angle - across) / GER.step) - piece.long / 2, off = at => Math.abs(mod(at - from + 6, 12) - 6);
    return free.sort((a, b) => off(a) - off(b))[0];
  }
  function hold(piece, at, drag) {
    hand = {...piece, at, drag};
    for (const button of pieces.children) button.setAttribute('aria-pressed', button.dataset.id === piece.id);
    steppe.classList.add('open');
  }
  function drop() {
    hand = undefined;
    ghost?.remove();
    ghost = undefined;
    steppe.classList.remove('open');
    for (const button of pieces.children) button.setAttribute('aria-pressed', false);
  }
  /* Takes a piece without carrying it: it shows where it could lie, and waits. */
  function choose(piece) {
    if (hand?.id === piece.id) return drop();
    const [at] = places(state, piece);
    if (at === undefined) return say('There is no room for it. Take a piece back.');
    hold(piece, at);
    whereabouts();
  }
  function whereabouts() {
    if (!(hand.kind in FILLS)) { told.textContent = `${KINDS[hand.kind].name}: press Enter to build it in.`; return; }
    const free = places(state, hand);
    told.textContent = `Place ${free.indexOf(hand.at) + 1} of ${free.length}: parts ${covers(hand.at, hand.long).map(n => n || 'door').join(', ')}, clockwise from the door.`;
  }
  /* A finger or the mouse on a piece: moved it carries the piece along, not moved it chooses it. */
  function grab(button, what) {
    button.onpointerdown = e => {
      if (e.button || !building || hand?.drag !== undefined || button.disabled) return;
      const piece = what(), from = [e.clientX, e.clientY], id = e.pointerId;
      if (!piece) return;
      /* The button may be laid anew while one drags: the picture keeps the finger. */
      steppe.setPointerCapture(id);
      let moved = false;
      const at = e => { const box = steppe.getBoundingClientRect(); return e.clientX > box.left && e.clientX < box.right && e.clientY > box.top && e.clientY < box.bottom + 6; };
      const move = e => {
        if (e.pointerId !== id) return;
        if (!moved && Math.hypot(e.clientX - from[0], e.clientY - from[1]) < 6) return;
        if (!moved) { moved = true; hold(piece, undefined, id); play('pick'); ghost = card(piece).firstChild; ghost.classList.add('carried'); win.body.append(ghost); }
        if (!hand) return;
        const box = win.body.getBoundingClientRect(), over = at(e);
        ghost.style.translate = `${e.clientX - box.x - ghost.offsetWidth / 2}px ${e.clientY - box.y - ghost.offsetHeight / 2 - (e.pointerType === 'touch' ? 34 : 0)}px`;
        ghost.classList.toggle('over', over);
        hand.at = over ? nearest(piece, e.clientX, e.clientY) : undefined;
      };
      const end = e => {
        if (e.pointerId !== id) return;
        for (const [type, act] of Object.entries(acts)) steppe.removeEventListener(type, act);
        if (!building) return;
        if (!moved) return e.type === 'pointerup' && choose(piece);
        if (!hand) return;
        const over = e.type === 'pointerup' && at(e);
        if (over && hand.at !== undefined) place();
        else { if (over) say('There is no room for it. Take a piece back.'); drop(); }
      };
      const acts = {pointermove: move, pointerup: end, pointercancel: end, lostpointercapture: end};
      for (const [type, act] of Object.entries(acts)) steppe.addEventListener(type, act);
      e.stopPropagation();
    };
  }
  /* Whoever has chosen a piece presses the place where it belongs. */
  steppe.onpointerdown = e => {
    if (e.button || !e.isPrimary || !hand || hand.drag !== undefined) return;
    hand.at = nearest(hand, e.clientX, e.clientY);
    place();
  };
  steppe.onpointermove = e => { if (hand && hand.drag === undefined && e.pointerType === 'mouse') hand.at = nearest(hand, e.clientX, e.clientY); };

  /* ---------- building ---------- */
  function middle({kind, at, long}) {
    if (kind === 'band') return spot(-Math.asin(aside(at, long) / GER.side) / RAD, GER.wall);
    if (!(kind in FILLS)) return [0, -60];
    return spot((edge(at) + edge(at) + long * GER.step) / 2, kind === 'poles' ? GER.wall + 30 : 40);
  }
  function place() {
    const piece = hand, wrong = build(state, piece.id, piece.at), [x, y] = middle(piece), mine = win.body.contains(document.activeElement);
    drop();
    if (wrong) {
      fallen = {...piece, age: 0};
      if (piece.kind === 'poles' && !early(state, 'poles')) { const {x, y} = tilt(state, [piece]); lean = {x: x * 2.4, y: y * 2.4}; }
      play('topple');
      if (early(state, piece.kind)) kind = undefined;
      say(wrong, [wide / 2 + x, foot + y - 70]);
    } else {
      fresh = {id: piece.id, age: reduced.matches ? 1 : 0};
      const wood = ['door', 'walls', 'crown', 'poles'].includes(piece.kind);
      play(wood ? 'knock' : 'cloth');
      told.textContent = `${KINDS[piece.kind].name}: it holds. ${state.moves} moves.`;
      word.classList.remove('on');
      if (['door', 'walls', 'crown'].includes(piece.kind)) puffs.push({x, y: y + 44, age: 0, size: .8});
      if (piece.kind in FILLS && full(state, piece.kind)) say({walls: 'The ring is closed', poles: 'The frame stands', felt: 'Now the walls are warm', band: 'The ger stands'}[piece.kind]);
      if (full(state, piece.kind)) kind = undefined;
    }
    lay();
    if (done(state)) return finish();
    if (mine) (kind ? pieces.querySelector(`[data-id=${piece.id}]`) ?? pieces.firstChild : heap.querySelector('button:enabled'))?.focus({preventScroll: true});
  }
  function takeBack() {
    if (!building || !loose(state)) return;
    drop();
    ({kind} = back(state));
    play('pick');
    lay();
    told.textContent = `Taken back. ${KINDS[kind].name}.`;
    pieces.firstChild?.focus({preventScroll: true});
  }
  /* Kept with the last piece and not with the poster: who closes the window at once has built it all the same. */
  function finish() {
    building = false;
    const {moves, level: n} = state, {id, few} = LEVELS[n], better = faster('build-' + id, moves);
    score('build', n + 1);
    ending = 2.6;
    play('home');
    board.inert = true;
    const line = moves === few ? `${moves} moves: not one too many!` : `${moves} moves. ${better ? 'Your best so far!' : `Your best: ${best('build-' + id)}.`} It can be done in ${few}.`;
    end = [moves === few ? 'A master of the ger' : 'The ger stands', moves === few ? 1 : 0, line, FACTS[n]];
  }
  function home() {
    const [title, picture, ...words] = end, medal = el('i', 'medal'), again = ['Build it again', () => { prepare(now); go(); }], other = ['Other ger', pick];
    medal.style.setProperty('--n', picture);
    run(false);
    if (now === LEVELS.length - 1) play('win');
    [main] = show(title, medal, words, now < LEVELS.length - 1 ? [['Next ger', () => { prepare(now + 1); go(); }], again, other] : [again, other]);
  }
  function prepare(n) {
    now = n;
    state = start(n);
    kind = fresh = fallen = undefined;
    ending = 0;
    puffs = [];
    lean = {x: 0, y: 0};
    word.classList.remove('on');
    drop();
    lay();
    fit();
  }
  function go() {
    building = true;
    run(true);
    lead(win, heap.querySelector('button:enabled') ?? menu);
  }
  function pause() {
    if (!building) return;
    building = false;
    drop();
    run(false);
    [main] = show('A short rest', '', [], [['Go on', go], ['Start again', () => { prepare(now); go(); }], ['Other ger', pick]]);
  }
  function pick() {
    const open = best('build'), rows = LEVELS.map(({id, name, what, few}, i) => {
      const least = best('build-' + id);
      return make('button', {disabled: i > open, onclick: () => take(i)}, el('b', '', name), el('span', '', what), el('span', 'record', i > open ? 'Not open yet' : least ? `Best ${least}, fewest ${few}` : 'Not built yet'));
    });
    const take = i => { rows.forEach((row, n) => row.setAttribute('aria-pressed', n === i)); prepare(i); };
    const list = el('div', 'races', ...rows);
    list.role = 'group';
    list.ariaLabel = 'Gers';
    roam(list, 'button');
    [main] = show('Build a Ger', list, ['Carry each part from the heap to its place. What comes too early, or does not fit, does not hold.', ...taps.matches ? [] : ['With keys: Enter takes a piece, the arrows move it, Enter builds it in.']], [['Start', go]]);
    take(Math.min(now, open));
    const wait = main;
    wait.disabled = true;
    wait.textContent = 'Unloading the cart \u2026';
    load().then(() => { wait.disabled = false; wait.textContent = 'Start'; lead(win, wait); fit(); });
  }

  function frame(seconds) {
    age += seconds;
    if (fresh && (fresh.age += seconds / .32) >= 1) fresh = undefined;
    if (fallen && (fallen.age += seconds / .7) >= 1) fallen = undefined;
    if (worded > 0 && (worded -= seconds) <= 0) word.classList.remove('on');
    const goal = tilt(state), much = soft(seconds, 5), lim = LEVELS[state.level].lean;
    for (const way of ['x', 'y']) lean[way] += ((full(state, 'poles') ? 0 : goal[way]) - lean[way]) * much;
    const far = Math.hypot(lean.x, lean.y), out = Math.min(1, 1.5 * lim / (far || 1));
    dot.style.translate = `${lean.x * out / lim * 24}px ${lean.y * out / lim * 24}px`;
    puffs = puffs.filter(puff => { puff.y -= (puff.rise ?? 0) * seconds; puff.x += (puff.rise ?? 0) * seconds * .4; return (puff.age += seconds / (puff.rise ? 1.8 : .5)) < 1; });
    if (ending > 0) {
      if (!reduced.matches && (smoke += seconds) > .35) { smoke = 0; puffs.push({x: 22, y: -GER.top - 44, age: 0, size: .5, rise: 26}); }
      if ((ending -= seconds) <= 0) return home();
    }
    sharp === devicePixelRatio ? draw() : fit();       /* the page was zoomed, or lies on another screen now */
  }

  win.el.addEventListener('keydown', e => {
    if (!building || e.ctrlKey || e.metaKey || e.altKey) return;
    const way = {ArrowLeft: 1, ArrowUp: 1, ArrowRight: -1, ArrowDown: -1}[e.key];
    if (e.key === 'Escape' && !e.repeat) hand ? drop() : pause();
    else if (e.key === 'Backspace') takeBack();
    else if (way && hand && hand.drag === undefined) {
      const free = places(state, hand);
      hand.at = free[mod(free.indexOf(hand.at) + way * (hand.kind === 'band' ? -1 : 1), free.length)];
      whereabouts();
    } else return;
    e.preventDefault();
    e.stopPropagation();
  }, true);
  win.body.oncontextmenu = e => e.preventDefault();

  const shown = win.onshow, stop = win.onclose, watch = new ResizeObserver(fit);
  win.onshow = on => { shown(on); if (on && main && !building && !ending) lead(win, main); };
  win.onclose = () => { stop(); watch.disconnect(); };
  watch.observe(steppe);
  pick();
}

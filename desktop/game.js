/* Grandma's Aaruul: grandma says which aaruul she wants, and it has to be right before the goat has carried it from the sack at the
   door to the hoimor. Twelve orders fill her up, three wrong ones end the game. The pictures come from tools/ger.py. */
import {best, score as record} from './progress.js';
import {play, reduced} from './settings.js';
import {make} from './windows.js';

const ORDERS = 12, LIVES = 3;
/* What gets harder: more pieces in one order, and less time for each. */
const pieces = n => n < 4 ? 1 : n < 9 ? 2 : 3;
const ride = n => (6 + 5.5 * pieces(n)) * .95 ** n;

/* In the order of the picture sheets. */
const PARTS = {
  Shape: ['Round', 'Pill', 'Huruud'],
  Flavour: ['Aarts', 'Blueberry', 'Sea buckthorn'],
  Pattern: ['Hammers', 'Sprig', 'Blossom', 'Whirl'],
};
const NAMES = Object.keys(PARTS), any = list => list[Math.floor(Math.random() * list.length)];
const key = piece => NAMES.map(part => piece[part]).join(), whole = piece => NAMES.every(part => piece[part]);

/* One cell of a sheet as a background. */
const cell = (x, y, columns, rows) => `${columns > 1 ? x / (columns - 1) * 100 : 0}% ${rows > 1 ? y / (rows - 1) * 100 : 0}%`;
function draw(el, piece) {
  const at = part => Math.max(0, PARTS[part].indexOf(piece[part]));
  el.style.backgroundPosition = cell(piece.Pattern ? at('Pattern') + 1 : 0, at('Shape') * 3 + at('Flavour'), 5, 9);
  el.classList.toggle('raw', !piece.Shape || !piece.Flavour);
  return el;
}

export function game(win) {
  const el = (tag, className, ...inside) => make(tag, {className}, ...inside);
  const count = el('b', ''), score = el('b', ''), lives = el('span', 'lives');
  const wanted = el('ul', 'wanted'), speech = make('p', {role: 'status'}), bubble = el('div', 'bubble', wanted, speech);
  const rack = el('div', 'rack'), goat = el('div', 'goat', el('i', 'coat'), rack, el('i', 'coat lip')), plate = el('div', 'plate');
  const stage = el('div', 'stage', el('i', 'mood happy'), el('i', 'mood sad'), plate, goat, el('div', 'board', el('span', '', 'Order ', count), el('span', '', 'Score ', score), lives));
  const picture = {
    Shape: name => draw(el('i', 'aaruul'), {Shape: name, Flavour: 'Aarts'}),
    Flavour: name => { const bowl = el('i', 'bowl'); bowl.style.backgroundPosition = cell(PARTS.Flavour.indexOf(name), 0, 3, 1); return bowl; },
    Pattern: name => draw(el('i', 'aaruul'), {Shape: 'Round', Flavour: 'Aarts', Pattern: name}),
  };
  const options = NAMES.map(part => PARTS[part].map(name => make('button', {className: 'part', onclick: () => pick(part, name)}, picture[part](name), el('span', '', name))));
  const send = make('button', {className: 'send', textContent: 'Go!', onclick() { rush = true; play('goat'); paint(); }});
  const curtain = el('div', 'curtain');
  win.body.classList.add('game');
  win.body.append(stage, bubble, el('div', 'panel', ...NAMES.map((part, i) => { const row = el('div', 'choices', el('h3', '', part), ...options[i]); row.role = 'group'; row.ariaLabel = part; return row; }), send), curtain);

  let points, done, wrong, order, made, current, at, left, rush, state = 'closed', shown = true, last, frame, timer;

  function pick(part, name) {
    if (state !== 'riding' || rush) return;
    made[current][part] = name;
    play('pick');
    if (whole(made[current])) { const open = made.findIndex(piece => !whole(piece)); if (open >= 0) current = open; }
    paint();
  }
  function paint() {
    const busy = rack.contains(document.activeElement);
    rack.replaceChildren(...made.map((piece, i) => {
      const button = draw(make('button', {className: 'aaruul', ariaLabel: `Aaruul ${i + 1} of ${made.length}: ${NAMES.map(part => piece[part]).filter(Boolean).join(', ') || 'empty'}`, onclick() { if (!rush) { current = i; paint(); } }}), piece);
      button.classList.toggle('empty', !NAMES.some(part => piece[part]));
      button.setAttribute('aria-pressed', i === current && made.length > 1);
      return button;
    }));
    if (busy) rack.children[current].focus();
    rack.dataset.many = made.length;
    NAMES.forEach((part, i) => options[i].forEach((b, j) => b.setAttribute('aria-pressed', made[current][part] === PARTS[part][j])));
    send.disabled = rush || state !== 'riding' || !made.every(whole);
  }
  function board() {
    score.textContent = points;
    lives.replaceChildren(...Array.from({length: LIVES}, (_, i) => el('i', i < LIVES - wrong ? '' : 'lost')));
    lives.role = 'img';
    lives.ariaLabel = `${wrong} of ${LIVES} mistakes`;
  }
  const feel = mood => { stage.dataset.mood = mood; };

  function next() {
    const old = order?.map(key).join();
    do order = Array.from({length: pieces(done)}, () => Object.fromEntries(NAMES.map(part => [part, any(PARTS[part])]))); while (order.map(key).join() === old);
    made = order.map(() => ({}));
    current = at = 0; left = 1; rush = false; state = 'riding';
    wanted.replaceChildren(...order.map(piece => el('li', '', draw(el('i', 'aaruul'), piece), ...NAMES.map(part => el('span', '', piece[part])))));
    wanted.dataset.many = order.length;
    count.textContent = `${done + 1} of ${ORDERS}`;
    speech.textContent = '';
    plate.replaceChildren();
    feel('calm');
    board();
    paint();
    move();
    run();
  }
  /* From beside the sack to the table; the legs go with the ground. */
  function move() {
    const way = stage.clientWidth * .35, step = reduced.matches ? 0 : Math.floor(at * way / stage.clientWidth * 72) % 8;
    goat.style.transform = `translateX(${at * way}px)`;
    goat.style.setProperty('--step', cell(step % 4, step >> 2, 4, 2));
  }
  function tick(ms) {
    const passed = Math.min(.1, (ms - (last ?? ms)) / 1000);
    last = ms;
    if (!rush) left = 1 - at;
    at = Math.min(1, at + passed / (rush ? 1.1 : ride(done)));
    move();
    if (at < 1) frame = requestAnimationFrame(tick); else judge();
  }
  const run = () => { cancelAnimationFrame(frame); last = undefined; if (state === 'riding' && shown) frame = requestAnimationFrame(tick); };
  function judge() {
    state = 'judged';
    const i = order.findIndex((piece, i) => key(piece) !== key(made[i])), part = i >= 0 && NAMES.find(part => made[i][part] !== order[i][part]);
    if (part) {
      wrong++;
      speech.textContent = `I asked for ${order[i][part].toLowerCase()}, not ${made[i][part]?.toLowerCase() ?? 'a plain one'}.`;
    } else {
      points += 100 * order.length + Math.round(100 * left);
      speech.textContent = any(['Thank you, little goat!', 'Just how I like it.', 'Grandpa, come and taste!']);
      plate.append(...made.map(piece => draw(el('i', 'aaruul'), piece)));
      rack.replaceChildren();
    }
    feel(part ? 'sad' : 'happy');
    play(part ? 'bad' : 'good');
    done++;
    board();
    send.disabled = true;
    timer = setTimeout(() => wrong === LIVES ? end(false) : done === ORDERS ? end(true) : next(), part ? 2400 : 1500);
  }
  function screen(title, words, label) {
    curtain.hidden = false;
    const go = make('button', {className: 'send', textContent: label, onclick() { curtain.hidden = true; points = done = wrong = 0; order = null; next(); }});
    curtain.replaceChildren(el('div', 'poster', el('h3', '', title), el('div', 'taste', ...[0, 1, 2].map(i => draw(el('i', 'aaruul'), {Shape: PARTS.Shape[i], Flavour: PARTS.Flavour[i], Pattern: PARTS.Pattern[i + 1]}))), ...words.map(w => el('p', '', w)), go));
    if (state !== 'closed') go.focus();
  }
  function end(won) {
    state = won ? 'won' : 'lost';
    const said = record('aaruul', points) ? `Score: ${points}. Your best so far!` : `Score: ${points}. Your best: ${best('aaruul')}.`;
    won ? screen('Everybody is full', [`${done - wrong} of ${ORDERS} orders were right.`, said], 'Play again')
      : screen('The goat needs a rest', [`Three wrong orders. ${done - wrong} were right.`, said], 'Play again');
  }
  win.onshow = on => { if (on !== shown) { shown = on; run(); } };
  win.onclose = () => { cancelAnimationFrame(frame); clearTimeout(timer); };
  points = done = wrong = 0;
  count.textContent = `1 of ${ORDERS}`;
  board();
  feel('calm');
  screen('Grandma\u2019s Aaruul', ['Grandma says which aaruul she wants. Press the shape, stir in the flavour and stamp the pattern before the goat reaches her.', `${ORDERS} orders fill her up. Three mistakes end the game.`], 'Start');
}

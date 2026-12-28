/* Layer Shift: an order comes in, a cake rides the belt, and it has to match before it reaches the box.
   Fifteen cakes end the shift, three wrong ones end the job. */
import {play} from './settings.js';
import {make} from './windows.js';

const ORDERS = 15, LIVES = 3;
/* The only thing that gets harder: seconds a cake needs to the box, for order 0, 1, 2 ... */
const ride = n => 5 + 11 * .88 ** n;

const PARTS = {
  Shape: {Round: 'M16 0a34 14 0 1 0 68 0a34 14 0 1 0-68 0z', Square: 'M50-17L90 0 50 17 10 0z', Heart: 'M50 16C18 4 8-4 17-11c9-8 26-4 33 4 7-8 24-12 33-4 9 7-1 15-33 27z'},
  Batter: {Vanilla: ['#f3cf80', '#cf9f48'], Cocoa: ['#83492a', '#58301a'], Pistachio: ['#b3cb74', '#839c45']},
  Filling: {Cream: ['#fff8e6', '#e6d9b8'], Berry: ['#d23f62', '#9c2743'], Lemon: ['#ffe65c', '#dcb91d']},
  Icing: {Sugar: ['#ffffff', '#cfd8ea'], Rose: ['#f8adc3', '#db7f9b'], Mint: ['#a8e6cf', '#6fbc9f']},
  Topping: {
    Cherry: '<path fill="none" stroke="#4a7a2a" stroke-width="2" d="M50-10q2-12 12-14"/><circle cx="50" cy="-6" r="8" fill="#c81f3a"/><circle cx="47" cy="-9" r="2.4" fill="#ffc3cc"/>',
    Candle: '<path fill="#3f78e0" d="M47-20h6v20h-6z"/><path fill="#cfe0ff" d="M47-16l6-3v3l-6 3zM47-8l6-3v3l-6 3z"/><path fill="#ff9d2e" d="M50-34q7 8 0 13q-7-5 0-13z"/><path fill="#fff1a8" d="M50-28q3 4 0 6q-3-2 0-6z"/>',
    Stars: [[34, -1], [50, -7], [66, -1], [50, 5]].map(([x, y], i) => `<path fill="${['#ffc928', '#e2574a', '#3f78e0', '#ffc928'][i]}" stroke="#0004" stroke-width=".6" d="M${x} ${y - 6}l2 4 4 .4-3 3 1 4-4-2-4 2 1-4-3-3 4-.4z"/>`).join(''),
  },
};
const NAMES = Object.keys(PARTS), any = list => list[Math.floor(Math.random() * list.length)];

/* The shape is stacked in thin slices, one colour per layer, so every part shows as soon as it is picked. */
function drawing(cake) {
  const outline = PARTS.Shape[cake.Shape ?? 'Round'], slices = [];
  let y = 0;
  for (const [part, high] of [['Batter', 10], ['Filling', 4], ['Batter', 10], ['Icing', 5]]) {
    if (!cake[part]) continue;
    const [light, dark] = PARTS[part][cake[part]];
    for (let i = 0; i < high; i++, y++) slices.push(`<path fill="${i === high - 1 ? light : dark}" d="${outline}" transform="translate(0 ${-y})"/>`);
    slices.push(`<path fill="none" stroke="#fff" stroke-opacity=".5" d="${outline}" transform="translate(0 ${1 - y})"/>`);
  }
  const base = y ? '' : `<path fill="${cake.Shape ? '#fff' : 'none'}" stroke="#7b89a8" stroke-dasharray="4 3" d="${outline}"/>`;
  return `<svg viewBox="0 0 100 92" aria-hidden="true"><ellipse cx="50" cy="70" rx="47" ry="18" fill="#8b9ab8"/><ellipse cx="50" cy="68" rx="47" ry="18" fill="#eef3fb"/>
    <g transform="translate(0 66)">${base}${slices.join('')}${cake.Topping ? `<g transform="translate(0 ${-y})">${PARTS.Topping[cake.Topping]}</g>` : ''}</g></svg>`;
}

/* Mitt, who checks the boxes: an oven glove with a cap. */
const mitt = mood => `<svg viewBox="0 0 80 96" aria-hidden="true"><path fill="#b5361f" d="M14 40q0-24 24-24t24 24v14q14-10 16 2t-16 22v14H14z"/><path fill="#e2573a" d="M17 40q0-21 21-21t21 21v20q14-12 16-3t-16 19v13H17z"/>
  <path fill="#ffe9c9" d="M14 78h48v16H14z"/><path stroke="#e2b37a" stroke-width="2" d="M14 84h48M14 89h48"/><path fill="#24407f" d="M14 22q2-18 24-18t24 18z"/><path fill="#16294f" d="M10 21h58v5H10z"/><path fill="#ffd34d" d="M33 9h10v9H33z"/>
  <circle cx="29" cy="40" r="5" fill="#fff"/><circle cx="47" cy="40" r="5" fill="#fff"/><circle cx="30" cy="41" r="2.4"/><circle cx="46" cy="41" r="2.4"/>
  <path fill="none" stroke="#5c1408" stroke-width="3" stroke-linecap="round" d="${{good: 'M28 54q10 10 20 0', bad: 'M28 60q10-10 20 0', calm: 'M30 56h16'}[mood]}"/></svg>`;
const CARTON = '<svg viewBox="0 0 110 110" aria-hidden="true"><path fill="#a9743b" d="M8 40h94v64H8z"/><path fill="#c98f51" d="M8 40h94v10H8z"/><path fill="#e0b078" d="M8 40L0 22h94l8 18z"/><path fill="#7d5226" d="M14 28h76l5 12H15z"/><path fill="#fff" d="M35 62h40v24H35z"/><path fill="#e2573a" d="M55 81l-9-9q0-6 5-5l4 3 4-3q5-1 5 5z"/></svg>';

export function game(win) {
  const el = (tag, className, ...inside) => make(tag, {className}, ...inside);
  const score = el('b', ''), count = el('b', ''), lives = el('span', 'lives'), clerk = el('div', 'mitt'), speech = make('p', {className: 'speech', role: 'status'});
  const picture = el('div', 'wanted'), wanted = el('ul', ''), belt = el('div', 'belt'), cake = el('div', 'cake'), carton = el('div', 'carton');
  carton.innerHTML = CARTON;
  const options = NAMES.map(part => Object.keys(PARTS[part]).map(name => make('button', {className: 'btn part', textContent: name, onclick: () => pick(part, name)})));
  const boxIt = make('button', {className: 'btn send', textContent: 'Box it', onclick() { rush = true; boxIt.disabled = true; }});
  const curtain = el('div', 'curtain');
  win.body.classList.add('game');
  win.body.append(
    el('div', 'board', el('span', '', 'Score ', score), el('span', '', 'Order ', count), lives),
    el('div', 'office', el('div', 'ticket', picture, el('div', '', el('h3', '', 'Order'), wanted)), el('div', 'clerk', speech, clerk)),
    el('div', 'hall', belt, cake, carton),
    el('div', 'parts', ...NAMES.map((part, i) => { const row = el('div', 'choices', el('span', '', part), ...options[i]); row.role = 'group'; row.ariaLabel = part; return row; }), boxIt), curtain);

  let points, done, wrong, order, made, at, left, rush, state = 'closed', shown = true, last, frame, timer;
  const say = (mood, words) => { clerk.innerHTML = mitt(mood); speech.textContent = words; };
  function pick(part, name) {
    if (state !== 'riding' || rush) return;
    made[part] = name;
    play('pick');
    paint();
  }
  function paint() {
    cake.innerHTML = drawing(made);
    NAMES.forEach((part, i) => options[i].forEach(b => b.setAttribute('aria-pressed', made[part] === b.textContent)));
    boxIt.disabled = rush || NAMES.some(part => !made[part]);
  }
  function board() {
    score.textContent = points;
    count.textContent = Math.min(done + 1, ORDERS) + ' of ' + ORDERS;
    lives.textContent = 'Wrong cakes ';
    lives.append(...Array.from({length: LIVES}, (_, i) => el('i', i < wrong ? 'lost' : '')));
    lives.ariaLabel = `${wrong} of ${LIVES} wrong cakes`;
  }
  function next() {
    const old = order && NAMES.map(part => order[part]).join();
    do order = Object.fromEntries(NAMES.map(part => [part, any(Object.keys(PARTS[part]))])); while (NAMES.map(part => order[part]).join() === old);
    made = {}; at = 0; left = 1; rush = false; state = 'riding'; last = undefined;
    picture.innerHTML = drawing(order);
    wanted.replaceChildren(...NAMES.map(part => el('li', '', order[part])));
    say('calm', done ? 'Next one, please.' : 'Match the order before the cake reaches the box.');
    board();
    paint();
    move();
    run();
  }
  function move() {
    const way = belt.clientWidth - cake.clientWidth * .8;
    cake.style.transform = `translateX(${at * way}px)`;
    belt.style.backgroundPositionX = at * way + 'px';
  }
  function step(ms) {
    const passed = Math.min(.1, (ms - (last ?? ms)) / 1000);
    last = ms;
    if (!rush) left = 1 - at;
    at += passed / (rush ? .9 : ride(done));
    move();
    if (at < 1) frame = requestAnimationFrame(step); else judge();
  }
  const run = () => { cancelAnimationFrame(frame); last = undefined; if (state === 'riding' && shown) frame = requestAnimationFrame(step); };
  function judge() {
    state = 'judged';
    const off = NAMES.find(part => made[part] !== order[part]);
    if (off) { wrong++; say('bad', `${off}: ${order[off]} was ordered, not ${made[off]?.toLowerCase() ?? 'nothing'}.`); }
    else { points += 100 + Math.round(100 * left); say('good', 'Perfect. Off it goes.'); }
    play(off ? 'bad' : 'good');
    done++;
    board();
    boxIt.disabled = true;
    timer = setTimeout(() => wrong === LIVES ? end(false) : done === ORDERS ? end(true) : next(), off ? 1900 : 1000);
  }
  function screen(title, words, label) {
    curtain.hidden = false;
    const face = el('div', 'mitt'), go = make('button', {className: 'btn', textContent: label, onclick() { curtain.hidden = true; points = done = wrong = 0; order = null; next(); }});
    face.innerHTML = mitt(state === 'lost' ? 'bad' : 'good');
    curtain.replaceChildren(el('div', 'poster', face, el('h3', '', title), ...words.map(w => el('p', '', w)), go));
    if (state !== 'closed') go.focus();
  }
  function end(won) {
    state = won ? 'won' : 'lost';
    won ? screen('Shift done', [`All ${ORDERS} orders are out, ${wrong ? `${done - wrong} of them right` : 'every one of them right'}.`, `Score: ${points}`], 'Play again')
      : screen('You are fired', [`Three wrong cakes. ${done - wrong} went out right.`, `Score: ${points}`], 'Play again');
  }
  win.onshow = on => { if (on !== shown) { shown = on; run(); } };
  win.onclose = () => { cancelAnimationFrame(frame); clearTimeout(timer); };
  points = done = wrong = 0;
  board();
  say('calm', '');
  screen('Layer Shift', ['An order comes in. Pick shape, batter, filling, icing and topping before the cake reaches the box.', `${ORDERS} cakes end the shift. Three wrong ones end it early.`], 'Start the shift');
}

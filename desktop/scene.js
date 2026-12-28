/* What lives on the wallpaper: the camp by the river, its people, the camels, and everything the wind moves. The pictures come from
   tools/paint.py and tools/camp.py; desktop.css says where each one stands and how it moves. */
import {reduced, settings} from './settings.js';
import {make} from './windows.js';

const picture = (name, className = '') => Object.assign(new Image(), {src: `desktop/art/${name}.webp`, alt: '', className});
/* A strip of eight frames behind a window as wide as one. */
const film = (name, className) => make('i', {className: `film ${className}`}, picture(name));
const act = (name, ...who) => make('div', {className: `act ${name}`}, ...who);
const ger = make('i', {className: 'ger'}, ...[0, 1, 2, 3].map(stage => { const i = make('i', {}, picture('camp/ger')); i.style.setProperty('--stage', stage); return i; }));
const around = () => [picture('camp/herd', 'herd'), picture('camp/cart', 'cart'), picture('camp/posts', 'posts')];
const swaying = () => [film('khadag', 'khadag'), ...[1, 2, 3].map(n => picture(`lily-${n}`, `lily lily-${n}`))];

/* A breath of wind somewhere in the sky: it comes in along a wave, winds itself up in a spiral and is gone. Then the next one, elsewhere. */
const any = (from, to) => from + Math.random() * (to - from);
const PASTEL = ['#f3b3c3', '#c8b4e6', '#b2dfc6', '#fbe0a0', '#a9d8f0', '#f7c9a8', '#fffaf0'];
function line(wide, high, turns, shift) {
  const points = [], wave = any(5, 11), run = 130;
  for (let i = 0; i < 24; i++) points.push([run * i / 24, high + shift + wave * Math.sin(i / 4) * (1 - i / 24) ** 2]);
  for (let a = 0; a <= turns; a += 1 / 24) {
    const up = a / turns, r = wide * (1 - up) ** .7, turn = a * 2 * Math.PI;
    points.push([run + r * Math.sin(turn), high + shift * (1 - up) - high * up ** 1.2 - r * .4 * (1 - Math.cos(turn))]);
  }
  return `M${points.map(p => p.map(n => n.toFixed(1)).join(' ')).join('L')}`;
}
function wind(late = any(0, 5)) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), first = Math.floor(any(0, PASTEL.length));
  const wide = any(28, 40), high = any(95, 130), turns = any(3, 4.4), strands = Math.random() < .5 ? 2 : 3;
  svg.setAttribute('class', 'wind');
  svg.setAttribute('viewBox', '0 0 180 140');
  svg.style.cssText = `width:${any(120, 200)}px;left:${any(2, 86)}%;top:${any(3, 34)}%;--t:${any(5, 8)}s`;
  if (Math.random() < .4) svg.style.transform = 'scaleX(-1)';
  svg.innerHTML = Array.from({length: strands}, (_, n) => {
    const d = line(wide * (1 - n * .22), high, turns, n * 8 - 8);
    return [[46, 1.4], [35, 2.7], [20, 4]].map(([long, thick]) => `<path pathLength="100" d="${d}" style="--c:${PASTEL[(first + n) % PASTEL.length]};--long:${long};--wide:${thick};--late:${late + n * .18}s"/>`).join('');
  }).join('');
  svg.lastElementChild.onanimationend = () => svg.replaceWith(wind());
  return svg;
}
document.querySelector('#scene').append(...[0, 1.5, 3, 4.5, 6, 7.5].map(wind));

/* The men put up the ger once. After that the day goes round. [seconds, what comes next] */
const DAY = {build: [25, 'wash'], wash: [20, 'go'], go: [20, 'back'], back: [20, 'play'], play: [20, 'wash']};
const acts = [
  act('build', film('camp/lift', 'lift'), film('camp/pull', 'pull'), film('camp/carry', 'carry')),
  act('wash', film('camp/line', 'line'), film('camp/hang', 'hang'), film('camp/scrub', 'scrub')),
  act('go', film('camp/milk-1', 'walk'), film('camp/milk-2', 'walk second')),
  act('back', film('camp/full-1', 'walk'), film('camp/full-2', 'walk second')),
  act('play', film('camp/ride', 'ride'), film('camp/toys', 'toys')),
];
let timer;
function show(name) {
  clearTimeout(timer);
  acts.forEach(el => el.classList.toggle('on', el.classList.contains(name)));
  ger.classList.toggle('rising', name === 'build');
  if (name && !reduced.matches) timer = setTimeout(show, DAY[name][0] * 1000, DAY[name][1]);
}

document.querySelector('.day .sheet').append(make('div', {className: 'plain'}, film('camp/gallop', 'gallop')), ...around(), picture('camel-2', 'camel-2'), ger, picture('camel', 'camel'), ...acts, ...swaying());
const snore = who => [0, 1, 2].map(k => { const z = picture('z', `z ${who}`); z.style.setProperty('--k', k); return z; });
document.querySelector('.night .sheet').append(...around(), picture('camel-2-asleep', 'camel-2 asleep'), film('camp/ger', 'ger done'), picture('camp/lamp', 'lamp'),
  picture('camel-asleep', 'camel asleep'), ...swaying(), ...snore('near'), ...snore('far'));

/* At night everybody sleeps, and the ger that stood there at night is not built again in the morning. */
show(settings.dark ? '' : reduced.matches ? 'wash' : 'build');
document.addEventListener('theme', () => show(settings.dark ? '' : 'wash'));

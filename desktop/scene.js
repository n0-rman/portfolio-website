/* What lives on the wallpaper: the camp by the river, its people, the camels, and everything the wind moves. The pictures come from
   tools/paint.py and tools/camp.py; desktop.css says where each one stands and how it moves. */
import {reduced, settings} from './settings.js';
import {make} from './windows.js';

const picture = (name, className = '') => Object.assign(new Image(), {src: `desktop/art/${name}.webp`, alt: '', className});
/* A strip of eight frames behind a window as wide as one. */
const film = (name, className) => make('i', {className: `film ${className}`}, picture(name));
const act = (name, ...who) => make('div', {className: `act ${name}`}, ...who);
const ger = make('i', {className: 'ger'}, ...[0, 1, 2, 3].map(stage => { const i = make('i', {}, picture('camp/ger')); i.style.setProperty('--stage', stage); return i; }));
const around = herd => [picture(`camp/${herd}`, 'herd'), picture('camp/cart', 'cart'), picture('camp/posts', 'posts')];
const swaying = () => [film('khadag', 'khadag'), ...[1, 2, 3].map(n => picture(`lily-${n}`, `lily lily-${n}`))];

/* A breath of wind somewhere in the sky: a pale streak that runs along a wave, lifts at its end in a small curl and is gone. Then the next
   one, elsewhere. They all go the same way; now and then the wind turns, and then it turns for all of them, and for the khadag. */
const any = (from, to) => from + Math.random() * (to - from);
function line(wave, shift) {
  const points = [];
  for (let i = 0; i <= 30; i++) points.push([5 * i, 70 + shift - wave * Math.sin(i / 30 * 2.1 * Math.PI)]);
  const [x, y] = points.at(-1);
  for (let a = .5; a <= 8.5; a += .25) {
    const r = 17 * (1 - a / 11);
    points.push([x + r * Math.sin(a), y - 1.6 * a - r * (1 - Math.cos(a))]);
  }
  return `M${points.map(p => p.map(n => n.toFixed(1)).join(' ')).join('L')}`;
}
function wind(late = any(0, 5)) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), wave = any(7, 13);
  svg.setAttribute('class', 'wind');
  svg.setAttribute('viewBox', '0 0 180 110');
  svg.style.cssText = `width:${any(110, 210)}px;left:${any(2, 86)}%;top:${any(3, 34)}%;--t:${any(5, 8)}s`;
  /* the streak, and a scrap of it that runs ahead or behind */
  svg.innerHTML = [[0, 1, 0], [any(-22, -14), .4, any(-.5, .7)]].map(([shift, size, after]) => [[40, 2.6], [31, 5], [18, 7]]
    .map(([long, thick]) => `<path pathLength="100" d="${line(wave, shift)}" style="--long:${long * size};--wide:${thick * (.5 + size / 2)};--late:${late + .6 + after}s"/>`).join('')).join('');
  svg.lastElementChild.onanimationend = () => {
    if (++blown < GUST) return svg.replaceWith(wind());
    svg.remove();                                            /* no new one until the last of the old ones is gone */
    if (scene.querySelector('.wind')) return;
    scene.classList.toggle('west');
    rise();
  };
  return svg;
}
const scene = document.querySelector('#scene'), GUST = 24;
let blown;
function rise() { blown = 0; scene.append(...[0, 1.5, 3, 4.5, 6, 7.5].map(wind)); }
rise();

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

document.querySelector('.day .sheet').append(make('div', {className: 'plain'}, film('camp/gallop', 'gallop')), make('div', {className: 'plain wade'}, film('camp/splash', 'gallop')), ...around('herd'), picture('camel-2', 'camel-2'), ger, picture('camel', 'camel'), ...acts, ...swaying());
const snore = who => [0, 1, 2].map(k => { const z = picture('z', `z ${who}`); z.style.setProperty('--k', k); return z; });
document.querySelector('.night .sheet').append(...around('herd-asleep'), picture('camel-2-asleep', 'camel-2 asleep'), film('camp/ger', 'ger done'), picture('camp/lamp', 'lamp'),
  picture('camel-asleep', 'camel asleep'), ...swaying(), ...snore('near'), ...snore('far'), ...snore('cows'));

/* At night everybody sleeps, and the ger that stood there at night is not built again in the morning. */
show(settings.dark ? '' : reduced.matches ? 'wash' : 'build');
document.addEventListener('theme', () => show(settings.dark ? '' : 'wash'));

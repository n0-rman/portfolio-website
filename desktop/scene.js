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

document.querySelector('.day .sheet').append(...around(), picture('camel-2', 'camel-2'), ger, picture('camel', 'camel'), ...acts, ...swaying());
const snore = who => [0, 1, 2].map(k => { const z = picture('z', `z ${who}`); z.style.setProperty('--k', k); return z; });
document.querySelector('.night .sheet').append(...around(), picture('camel-2-asleep', 'camel-2 asleep'), film('camp/ger', 'ger done'), picture('camp/lamp', 'lamp'),
  picture('camel-asleep', 'camel asleep'), ...swaying(), ...snore('near'), ...snore('far'));

/* At night everybody sleeps, and the ger that stood there at night is not built again in the morning. */
show(settings.dark ? '' : reduced.matches ? 'wash' : 'build');
document.addEventListener('theme', () => show(settings.dark ? '' : 'wash'));

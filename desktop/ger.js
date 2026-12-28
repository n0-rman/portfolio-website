/* My Ger: a room to look around in. One stands at the door; what can be touched is a button with a picture of its own (tools/room.py),
   and opens a sheet of paper in front of the room. Four things are hidden: they do something, but nothing says so. */
import {launch} from './apps.js';
import {hour} from './clock.js';
import {details, follow, say} from './details.js';
import {discover, found} from './progress.js';
import {bow, play} from './settings.js';
import {make, roam} from './windows.js';

const p = (...words) => make('p', {}, ...words);
const lines = field => (details[field] ?? '').split('\n').map(line => line.trim()).filter(Boolean);
const part = (title, ...inside) => make('section', {}, make('h3', {textContent: title}), ...inside);

/* ---------- the crown: photos ---------- */
const PHOTO = /^([0-9a-f]{12}\.jpg)\s*(.*)$/;
function photos() {
  const shots = lines('photos').map(line => line.match(PHOTO)).filter(Boolean);
  return [p('The crown is the only window of a ger. Light comes in through it, and where the light falls tells the hour.'),
    shots.length ? make('div', {className: 'photos'}, ...shots.map(([, file, words]) => make('figure', {},
      make('a', {href: 'desktop/photos/' + file, target: '_blank', rel: 'noopener'}, Object.assign(new Image(), {src: 'desktop/photos/' + file, alt: words || 'Photo of Mongolia', loading: 'lazy'})),
      make('figcaption', {textContent: words})))) : p(say('photos', 'Photos of Mongolia'))];
}

/* ---------- the map: from Mongolia to Germany, a flag for every stop ---------- */
const WAY = 'M604 236L556 208 508 218 460 244 412 230 364 200 316 208 270 236 222 250';
function way() {
  const stops = lines('journey'), chart = make('div', {className: 'chart'});
  chart.innerHTML = `<img src="desktop/art/ger/way.webp" alt="A painted map: gers under coloured mountains on the right, timbered houses in a forest on the left, and a way between them" width="776" height="340">
    <svg viewBox="0 0 776 340" aria-hidden="true"><path d="${WAY}"/><text x="700" y="307">Mongolia</text><text x="150" y="312">Germany</text></svg>`;
  const svg = chart.lastElementChild, path = svg.firstElementChild, many = Math.max(stops.length, 2);
  for (let i = 0; i < many; i++) {
    const {x, y} = path.getPointAtLength(path.getTotalLength() * i / (many - 1)), flag = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    flag.setAttribute('transform', `translate(${x} ${y})`);
    flag.innerHTML = `<path d="M0 0V-34"/><path class="cloth" d="M0-34L24-26 0-17Z"/>${stops.length ? `<text x="8" y="-22">${i + 1}</text>` : ''}`;
    svg.append(flag);
  }
  return [chart, stops.length ? make('ol', {}, ...stops.map(stop => make('li', {textContent: stop}))) : p(say('journey', 'The way from Mongolia to Germany: places and years'))];
}

/* ---------- the bookshelf ---------- */
const INTERESTS = ['Mathematics', 'Economics', 'Programming / Development', 'AI'];
function books() {
  const own = lines('shelf'), spine = title => make('li', {}, make('span', {textContent: title}));
  return [make('ul', {className: 'books'}, ...[...INTERESTS, ...own].map(spine)),
    ...own.length ? [] : [p(say('shelf', 'Books and topics: mathematics, economics and what else you read'))],
    part('Education', p(say('education', 'School, place, from - to, exam')))];
}

/* ---------- the morin khuur: played with the pointer or the keyboard ---------- */
const NOTES = {A: 220, B: 246.9, D: 293.7, E: 329.6, 'F\u266f': 370, 'A\u2032': 440, 'B\u2032': 493.9, 'D\u2032': 587.3};
let stroke;
const lift = () => { stroke?.lift(); stroke = null; document.querySelectorAll('.strings .on').forEach(el => el.classList.remove('on')); };
function touch(key) {
  if (!key || key.classList.contains('on')) return;
  key.parentElement.querySelector('.on')?.classList.remove('on');
  key.classList.add('on');
  stroke ? stroke.to(NOTES[key.textContent]) : stroke = bow(NOTES[key.textContent]);
}
function music() {
  const strings = make('div', {className: 'strings', role: 'group', ariaLabel: 'The strings'}, ...Object.keys(NOTES).map(note => make('button', {textContent: note})));
  const under = e => document.elementFromPoint(e.clientX, e.clientY)?.closest('.strings button');
  strings.onpointerdown = e => { if (e.button) return; strings.setPointerCapture(e.pointerId); touch(under(e)); };
  strings.onpointermove = e => { if (stroke) touch(under(e)); };
  strings.onlostpointercapture = strings.onkeyup = lift;
  strings.onkeydown = e => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); touch(e.target); } };
  strings.addEventListener('focusout', lift);
  roam(strings, 'button');
  return [p('Morin khuur, the horse-head fiddle: two strings of horsehair, and a bow with horsehair too. Press a string and slide along it. You hear it even while the sounds of the desktop are off.'),
    strings, p(say('music', 'The music you play or listen to, and what else belongs to it'))];
}

/* ---------- what is hidden: each says what happened ---------- */
let strokes = 0;
const SIDES = ['horse', 'camel', 'sheep', 'goat'];
/* The four bones as they fell. Four different sides are the best throw there is. */
export function reading(sides) {
  if (new Set(sides).size === 4) return 'Horse, camel, sheep and goat, all four: d\u00f6rv\u00f6n berkh, the best throw there is!';
  const words = sides.map(side => SIDES[side]).join(', ');
  return `${words[0].toUpperCase()}${words.slice(1)}. Four different sides would bring luck.`;
}
/* Plays a class for a while; pressed again, it starts again. */
function act(el, name, ms) {
  el.classList.remove(name);
  void el.offsetWidth;
  el.classList.add(name);
  clearTimeout(el.timer);
  el.timer = setTimeout(() => el.classList.remove(name), ms);
}
const HIDDEN = {
  stove(el) { act(el, 'on', 9000); play('pick'); return 'Another piece of wood, and the suutei tsai boils: tea with milk and a pinch of salt.'; },
  airag(el) { act(el, 'on', 2100); play('pick'); return `Whoever comes in gives the airag a stir. Yours so far: ${++strokes}.`; },
  kid(el) { act(el, 'on', 3600); play('goat'); return 'Mee! Kids that are born in the cold of early spring sleep by the stove.'; },
  bones(el) {
    const sides = Array.from({length: 4}, () => Math.floor(Math.random() * 4));
    [...el.children].forEach((bone, i) => { bone.style.setProperty('--frame', sides[i]); bone.style.setProperty('--turn', Math.round(Math.random() * 80 - 40) + 'deg'); });
    act(el, 'on', 700);
    play('pick');
    return reading(sides);
  },
};

/* id: [name, what is said about it when one looks at it, sheet or act] */
const THINGS = {
  crown: ['Crown', 'photos of Mongolia', photos], airag: ['Leather bag', 'airag, mare\u2019s milk'], fiddle: ['Morin khuur', 'music, and a bow to try it', music],
  map: ['Map', 'the way from Mongolia to Germany', way], shelf: ['Bookshelf', 'school, books and interests', books], stove: ['Stove', 'the fire has burnt low'],
  kid: ['Kid goat', 'fast asleep'], table: ['Laptop', 'projects and technical work'], bones: ['Shagai', 'four ankle bones of a sheep'],
};

export function ger(win) {
  const WELCOME = 'Welcome, come in. Look around and touch what you like.';
  const said = make('p', {role: 'status', textContent: WELCOME}), count = make('p'), stage = make('div', {className: 'den'}), room = make('div', {className: 'room'}, stage), sheet = make('section', {className: 'paper read', hidden: true});
  const secrets = Object.keys(HIDDEN), tell = () => { count.textContent = `Hidden things found: ${secrets.filter(found).length} of ${secrets.length}`; };
  let open;

  const things = Object.entries(THINGS).map(([id, [name, about]]) => {
    const el = make('button', {className: `thing ${id}`, ariaLabel: id in HIDDEN ? name : `${name}: ${about}`}, ...Array.from({length: id === 'bones' ? 4 : 1}, () => make('i')));
    if (!(id in HIDDEN)) el.append(make('span', {textContent: name}));
    el.onpointerenter = el.onfocus = () => { said.textContent = `${name}: ${about}.`; };
    el.onclick = () => {
      if (id in HIDDEN) { said.textContent = HIDDEN[id](el); discover(id); tell(); } else if (id === 'table') launch('projects'); else show(id);
    };
    return el;
  });
  stage.append(make('i', {className: 'above'}, make('i', {className: 'clouds'})), make('i', {className: 'inside'}), ...things, make('i', {className: 'beam'}), make('i', {className: 'dusk'}), make('i', {className: 'wing'}), make('i', {className: 'wing right'}));

  function fill() {
    const [name, , draw] = THINGS[open];
    sheet.replaceChildren(make('header', {}, make('h3', {textContent: name}), make('button', {className: 'btn', textContent: 'Back to the room', onclick: hide})), ...draw());
  }
  function show(id) {
    open = id;
    sheet.ariaLabel = THINGS[id][0];
    fill();
    sheet.hidden = false;
    room.inert = true;
    sheet.scrollTop = 0;
    sheet.querySelector('.btn').focus({preventScroll: true});
  }
  function hide() {
    lift();
    sheet.hidden = true;
    room.inert = false;
    things[Object.keys(THINGS).indexOf(open)].focus({preventScroll: true});
    open = null;
  }
  sheet.role = 'dialog';
  sheet.onkeydown = e => { if (e.key === 'Escape') hide(); };

  /* The light of the crown wanders over the floor from west, on the left, to east. What is near moves a little more than what is far. */
  const light = () => stage.style.setProperty('--hour', Math.min(1, Math.max(-1, (hour() - 13) / 7)));
  room.onpointermove = e => { const r = room.getBoundingClientRect(); stage.style.setProperty('--look', ((e.clientX - r.x) / r.width * 2 - 1).toFixed(2)); };
  const turning = setInterval(light, 60000);
  document.addEventListener('clock', light);
  win.onshow = on => { if (!on) lift(); };

  roam(stage, '.thing');
  win.body.classList.add('myger');
  win.body.append(room, sheet, make('div', {className: 'status'}, said, count));
  room.scrollLeft = (room.scrollWidth - room.clientWidth) / 2;
  light();
  tell();
  follow(win, () => { if (open) fill(); });
  const forget = win.onclose;
  win.onclose = () => { forget(); lift(); clearInterval(turning); document.removeEventListener('clock', light); };
}

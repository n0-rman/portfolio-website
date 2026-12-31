/* The one list of programs. The desktop, the explorer and the start menu all read it, so they cannot drift apart. */
import {icon} from './art.js';
import {dateAndTime} from './clock.js';
import {detailsForm, follow, say} from './details.js';
import {game} from './game.js';
import {best} from './progress.js';
import {projects, tool} from './projects.js';
import {phone, play, settings, taps} from './settings.js';
import {make, openWindow, roam} from './windows.js';

export const APPS = {
  computer: {name: 'Computer', icon: 'computer', w: 640, h: 420, build: explorer},
  ger: {name: 'My Ger', icon: 'ger', w: 996, h: 672, build: win => { import('./ger.js').then(({ger}) => { if (win.el.isConnected) ger(win); }); }},
  projects: {name: 'Projects', icon: 'projects', w: 620, h: 480, build: projects},
  games: {name: 'Games', icon: 'games', w: 480, build: games},
  cv: {name: 'CV_Altanbagana.pdf', icon: 'pdf', open: download},
  bin: {name: 'Recycle Bin', icon: 'bin', w: 420, h: 300, build: recycleBin},
  settings: {name: 'Settings', icon: 'settings', w: 500, build: control},
  impressum: {name: 'Impressum', title: 'Impressum.txt - Notepad', icon: 'legal', w: 520, h: 380, build: win => notepad(win, impressum)},
  privacy: {name: 'Datenschutz', title: 'Datenschutz.txt - Notepad', icon: 'privacy', w: 620, h: 560, build: win => notepad(win, privacy)},
  clock: {name: 'Date and Time', icon: 'clock', w: 440, build: dateAndTime},       /* behind the clock in the tray */
  details: {name: 'My details', icon: 'about', w: 460, h: 620, build: detailsForm},   /* only with EDIT_DETAILS=1, see server.py */
  /* behind Projects and Games */
  fx: {name: 'FX Forecaster / Backtester', icon: 'fx', w: 1180, h: 780, build: tool},
  aaruul: {name: 'Grandma\u2019s Aaruul', icon: 'aaruul', w: 786, build: game},
  race: {name: 'Naadam Horse Race', icon: 'race', w: 786, h: 588, build: win => { import('./games/race/view.js').then(({race}) => { if (win.el.isConnected) race(win); }); }},
  archery: {name: 'Naadam Archery', icon: 'archery', w: 786, h: 588, build: win => { import('./games/archery/view.js').then(({archery}) => { if (win.el.isConnected) archery(win); }); }},
  build: {name: 'Build a Ger', icon: 'build', w: 786, h: 612, build: win => { import('./games/build/view.js').then(({construct}) => { if (win.el.isConnected) construct(win); }); }},
  /* open from the start, at the top right; it has no icon and no menu entry because it is never gone */
  steppe: {name: 'Steppe Explorer', icon: 'steppe', w: 786, h: 588, build: win => { import('./games/steppe/view.js').then(({steppe}) => { if (win.el.isConnected) steppe(win); }); }},
  khuur: {name: 'Morin Khuur', icon: 'khuur', w: 786, h: 588, build: win => { import('./games/khuur/view.js').then(({khuur}) => { if (win.el.isConnected) khuur(win); }); }},
  about: {name: 'About Me', icon: 'about', w: 290, x: (W, w) => W - w - 24, y: () => 22, pinned: true, quiet: true, build: aboutMe},
};
/* What lies on the desktop, in this order. */
export const DESKTOP = ['computer', 'ger', 'projects', 'games', 'cv', 'bin'];

export function launch(id) {
  const app = APPS[id];
  return app.open ? app.open({id, ...app}) : openWindow({id, ...app});
}

/* An icon with its name: a mouse opens it with a double click, a finger with a tap, the keyboard with Enter. */
function item(name, picture, open) {
  const el = make('button', {className: 'item'}, icon(picture, 40), make('span', {}, ...name.split(/(?<=_)|(?=\.)/).flatMap(part => [part, make('wbr')])));
  const direct = e => !e.detail || e.pointerType === 'touch' || taps.matches || phone.matches;
  el.onclick = e => {
    document.querySelectorAll('.item.on').forEach(other => other.classList.remove('on'));
    el.classList.add('on');
    if (direct(e)) open();
  };
  el.ondblclick = e => { if (!direct(e)) open(); };
  return el;
}
export const program = id => item(APPS[id].name, APPS[id].icon, () => launch(id));

const list = (cls, els) => make('ul', {className: cls}, ...els.map(el => make('li', {}, el)));

/* ---------- explorer ---------- */
const PATH = ['C:', 'user', 'altanbagana', 'desktop'];
function explorer(win) {
  const up = make('button', {className: 'btn', textContent: 'Up', onclick: () => show(depth - 1)});
  const address = make('output', {className: 'address', ariaLabel: 'Address'}), status = make('p', {className: 'status', role: 'status'});
  const files = make('div', {className: 'files'});
  let depth;
  function show(to) {
    depth = to;
    const inside = depth === PATH.length - 1 ? DESKTOP.filter(id => id !== win.id).map(program) : [item(PATH[depth + 1], 'folder', () => show(depth + 1))];
    address.textContent = PATH.slice(0, depth + 1).join('\\') + '\\';
    files.replaceChildren(list('items', inside));
    status.textContent = inside.length + (inside.length === 1 ? ' object' : ' objects');
    up.disabled = !depth;
  }
  roam(files, '.item');
  win.body.append(make('div', {className: 'tools'}, up, make('span', {textContent: 'Address'}), address), files, status);
  show(PATH.length - 1);
}

/* ---------- about me, and every way to reach me ---------- */
const CONTACT = [
  ['gmail', 'Gmail', 'mailto:baganappap@gmail.com'], ['instagram', 'Instagram', 'https://www.instagram.com/altabishee/'],
  ['github', 'GitHub', 'https://github.com/n0-rman'], ['linkedin', 'LinkedIn', 'https://www.linkedin.com/in/altanbagana-batmunkh-42a560449/'],
];
function aboutMe(win) {
  win.body.classList.add('about');
  win.body.append(
    Object.assign(new Image(430, 573), {src: 'me.webp', alt: 'Altanbagana in a long black coat in front of an old town hall', draggable: false}),
    make('p', {textContent:
      'Hello welcome and here is my portfolio, I am Altanbagana and I am interested in Economics, Programming / Development and AI. I am 18 and I would love to work with you!'}),
    list('contact', CONTACT.map(([logo, name, href]) => make('a', {href, title: href.replace(/^mailto:|^https:\/\/(www\.)?/, ''), ...href.startsWith('http') && {target: '_blank', rel: 'noopener noreferrer'}}, icon(logo, 20), name))));
}

/* ---------- games: what each is, how it is played, and how far this visitor got ---------- */
const GAMES = [
  ['race', 'Five races over the open steppe, against nine riders. Save your horse\u2019s strength, and mind the marmot holes.', () => best('race') ? `Among the first five in ${best('race')} of 5 races` : best('race-daaga') && 'Not yet among the first five'],
  ['archery', 'Eight arrows for a row of little leather balls, from 40, 60 and 75 metres. Mind the wind.', () => best('archery') ? `${best('archery')} of 3 rounds passed` : best('archery-near') && 'No round passed yet'],
  ['build', 'Door, walls, crown, poles, felt: put a ger together so that it holds. Four sizes, from three walls to six.', () => best('build') && `${best('build')} of 4 gers built`],
  ['steppe', 'Walk and ride through the land from the taiga to the Gobi. Find its places, its people, and what somebody hid.', () => best('steppe') && `${best('steppe')} of 18 places seen`],
  ['khuur', 'Four songs on two strings, from a walk to a gallop. Play well, and the animals come to listen.', () => best('khuur') ? `${best('khuur')} of 4 songs played well` : best('khuur-walk') && 'No song played well yet'],
  ['aaruul', 'Grandma says which aaruul she wants. Shape, flavour and pattern have to be right before the goat reaches her.', () => best('aaruul') && 'Your best score: ' + best('aaruul')],
];
function games(win) {
  const rows = make('ul', {className: 'games'});
  win.body.classList.add('files');
  win.body.append(rows);
  const draw = () => rows.replaceChildren(...GAMES.map(([id, what, reached]) => make('li', {}, icon(APPS[id].icon, 48),
    make('div', {}, make('h3', {textContent: APPS[id].name}), make('p', {textContent: what}),
      make('p', {className: 'note', textContent: `Mouse, finger or keyboard. ${reached() || 'Not played yet'}.`})),
    make('button', {className: 'btn', textContent: 'Play', ariaLabel: `Play ${APPS[id].name}`, onclick: () => launch(id)}))));
  draw();
  document.addEventListener('progress', draw);
  win.onclose = () => document.removeEventListener('progress', draw);
}

/* ---------- settings ---------- */
function control(win) {
  const choice = (name, label, on, act, ...picture) => make('label', {className: 'choice'}, ...picture, Object.assign(make('input', {type: 'radio', name, checked: on}), {onchange: act}), label);
  const box = (title, ...inside) => make('fieldset', {}, make('legend', {textContent: title}), ...inside);
  const monitor = cls => make('i', {className: 'monitor ' + cls});
  win.body.classList.add('control');
  win.body.append(
    box('Appearance', ...[['light', 'Light', 'noon'], ['dark', 'Dark', 'midnight'], ['clock', 'By the clock', 'noon turning']].map(([look, label, picture]) =>
      choice('theme', label, settings.look === look, () => { settings.look = look; }, monitor(picture)))),
    box('Sound', choice('sound', 'Off', !settings.sound, () => settings.setSound(false)), choice('sound', 'On', settings.sound, () => { settings.setSound(true); play('welcome'); })),
    make('div', {className: 'buttons'}, make('button', {className: 'btn', textContent: 'OK', onclick: () => win.close()})));
}

/* ---------- the CV ---------- */
function download(app) {
  const a = make('a', {href: 'desktop/' + app.name, download: app.name});
  document.body.append(a);
  a.click();
  a.remove();
}

/* ---------- the recycle bin ---------- */
function recycleBin(win) {
  win.body.classList.add('bin');
  win.body.append(make('p', {textContent: 'Full of scrapped ideas.'}));
}

/* ---------- impressum and privacy: two text files. The owner fills in the [brackets] under My details ---------- */
const address = () => [['street', 'Street and house number'], ['town', 'Postcode and town'], ['country', 'Country']].map(part => say(...part));
const between = (parts, gap) => parts.flatMap((part, i) => i ? [gap, part] : [part]);
const impressum = () => [['Impressum', ...between([say('name', 'Your full name'), ...address(), say('email', 'Email address')], '\n')]];
const privacy = () => [
  ['Datenschutz / Privacy', 'Last updated: 28 December 2026.\nResponsible for this website: ', ...between([say('name', 'your full name'), ...address(), say('email', 'email address')], ', '), '.'],
  ['The pages', 'This website sets no cookies, shows no advertising and does not track or count visitors. Scripts and pictures come from the website itself, so opening it contacts no other company.'],
  ['The forecaster and backtester', 'They run on the computer that started them and answer only that computer. Price files you choose are read by your browser and handed to the program on the same computer. Your price files, strategies, settings and results are stored there, in the folder \u201cruns\u201d, until you delete them. None of this is sent to me or to anyone else.\n\nPaper trading is a simulation. It has no connection to a broker and cannot place an order.'],
  ['What your browser remembers', 'Until you close the tab, your browser remembers in its session storage that you accepted the terms of the forecaster (entry \u201cfx_tos\u201d), and which price file and which backtest you had open, so that both are there again after a reload (entries \u201cfx_data\u201d and \u201cfx_run\u201d).\n\nWhat you choose in Settings stays in its local storage until you delete it: light, dark or by the clock (entry \u201cxp_theme\u201d) and sound on or off (entry \u201cxp_sound\u201d). The same goes for what you set in Date and Time (entry \u201cxp_clock\u201d) and for your best scores in the games and what you found in My Ger (entry \u201cxp_progress\u201d).\n\nThis is needed for functions you asked for (Section 25(2) no. 2 TDDDG).'],
  ['Automatic time zone', 'The clock follows your own computer. If you switch on \u201cSet automatically from my internet address\u201d in Date and Time, your browser asks get.geojs.io, run by GeoJS, for the time zone of your IP address, at once and each time you open this desktop again. That company then sees your IP address and may be outside the EU. This happens only with your consent (Art. 6(1)(a) GDPR), which you withdraw by switching it off.'],
  ['Email', 'If you write to me, I use your address and your message only to answer you, and delete them when they are no longer needed (Art. 6(1)(b) and (f) GDPR).'],
  ['Links to other websites', 'Links lead to websites with their own privacy rules. They learn about your visit only when you click.'],
  ['Your rights', 'You can ask which personal data I hold about you, and ask me to correct, delete, restrict or hand it over. You can object to its use, and you can complain to a data protection authority, for example the one where you live.'],
];
function notepad(win, text) {
  win.body.classList.add('notepad');
  win.body.tabIndex = 0;
  follow(win, () => win.body.replaceChildren(...text().flatMap(([title, ...words]) => [make('h3', {textContent: title}), make('p', {}, ...words)])));
}

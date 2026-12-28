/* The one list of programs. The desktop, the explorer and the start menu all read it, so they cannot drift apart. */
import {cursors, icon} from './art.js';
import {dateAndTime} from './clock.js';
import {detailsForm, follow, say} from './details.js';
import {game} from './game.js';
import {phone, play, settings, taps} from './settings.js';
import {make, message, openWindow} from './windows.js';

export const APPS = {
  computer: {name: 'Computer', icon: 'computer', w: 640, h: 420, build: explorer},
  fx: {name: 'FX Forecaster / Backtester', icon: 'fx', w: 580, h: 460, build: project},
  cv: {name: 'CV_Altanbagana.pdf', icon: 'pdf', open: download},
  bin: {name: 'Recycle Bin', icon: 'bin', w: 420, h: 300, build: recycleBin},
  settings: {name: 'Settings', icon: 'settings', w: 400, build: control},
  impressum: {name: 'Impressum', title: 'Impressum.txt - Notepad', icon: 'legal', w: 520, h: 380, build: win => notepad(win, impressum)},
  privacy: {name: 'Datenschutz', title: 'Datenschutz.txt - Notepad', icon: 'privacy', w: 620, h: 560, build: win => notepad(win, privacy)},
  clock: {name: 'Date and Time', icon: 'clock', w: 440, build: dateAndTime},       /* behind the clock in the tray */
  details: {name: 'My details', icon: 'about', w: 460, h: 620, build: detailsForm},   /* only on the owner's computer */
  /* only under All Programs, Games */
  game: {name: 'Grandma\u2019s Aaruul', icon: 'aaruul', w: 786, build: game},
  /* open from the start, at the top right; it has no icon and no menu entry because it is never gone */
  about: {name: 'About Me', icon: 'about', w: 290, x: (W, w) => W - w - 24, y: () => 22, pinned: true, quiet: true, build: aboutMe},
};
/* What lies on the desktop, in this order. */
export const DESKTOP = ['computer', 'fx', 'cv', 'bin'];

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
    Object.assign(new Image(600, 800), {src: 'me.webp', alt: 'Pink lilies', draggable: false}),
    make('p', {textContent:
      'Hello welcome and here is my portfolio, I am Altanbagana and I am interested in Economics, Programming / Development and AI. I am 18 and I would love to work with you!'}),
    list('contact', CONTACT.map(([logo, name, href]) => make('a', {href, title: href.replace(/^mailto:|^https:\/\/(www\.)?/, ''), ...href.startsWith('http') && {target: '_blank', rel: 'noopener noreferrer'}}, icon(logo, 20), name))));
}

/* ---------- the FX project: the blue pane with the way into the tool, and beside it what it is ---------- */
const group = (title, ...inside) => make('section', {className: 'group'}, make('h3', {textContent: title}), make('div', {}, ...inside));
function project(win) {
  const part = (title, ...inside) => make('section', {}, make('h3', {textContent: title}), ...inside), text = t => make('p', {textContent: t});
  const shot = (file, label) => make('figure', {}, make('a', {href: 'desktop/' + file, target: '_blank', rel: 'noopener'},
    Object.assign(new Image(1200, 750), {src: 'desktop/' + file, alt: label, loading: 'lazy'})), make('figcaption', {textContent: label}));
  const did = make('p');
  const page = make('div', {className: 'split'},
    make('aside', {className: 'pane'}, group('Open', make('button', {className: 'btn go', textContent: 'Start', onclick: start})),
      group('Stack', list('', ['Python, with a local server', 'Kronos model, run with PyTorch', 'Backtester with a SQLite research log', 'Plain HTML, CSS and JavaScript, charts with Lightweight Charts'].map(text)))),
    make('article', {className: 'read'},
      make('header', {}, icon(APPS.fx.icon, 48), make('div', {}, make('h3', {textContent: APPS.fx.name}), text('Finance, AI'))),
      part('What it is', text('Upload price history, confirm the columns, then get a range forecast in 30-minute steps.')),
      part('What I did', did),
      part('Screenshots', shot('forecaster.webp', 'Forecaster, on invented prices'), shot('backtester.webp', 'Backtester, on invented prices'))));
  win.body.append(page);
  follow(win, () => did.replaceChildren(say('project', 'Placeholder: what you built yourself, in your own words')));
}

/* ---------- the two FX tools: forecast.html as it is, in the project's window. They need the Python server ---------- */
function unreachable() {
  const {name} = APPS.fx;
  message({id: 'unreachable', title: name, text: [name + ' cannot reach its server.',
    'The tool calculates in a program on the owner\u2019s computer, and that program does not answer. Nothing can be run until it does.',
    'On that computer, start it in the project folder with ".venv/bin/python server.py".'],
    buttons: [['Try again', start], ['Cancel']]});
}
/* Only the cursors reach into the tool, and its terms lose a second way out: Decline does the same. The chart sets its own cross. */
const CURSORS_INSIDE = cursors + `@media(hover:hover) and (pointer:fine){html{cursor:var(--arrow)}
  :is(a,button,select,summary,label,.drop,tr[tabindex]){cursor:var(--hand)!important}:is(input:not([type=checkbox]),textarea){cursor:var(--beam)!important}
  :disabled{cursor:var(--no)!important}.desk-busy *{cursor:var(--working)!important}}
  [data-view=terms] .back{display:none}`;
/* Start, and Try again: the latter may find the window closed, or the tool already in it. */
async function start() {
  document.body.classList.add('waiting');
  const there = await fetch('api/setup').then(r => r.ok && r.json()).catch(() => null);
  document.body.classList.remove('waiting');
  if (!there) return unreachable();
  const win = launch('fx');
  if (!win.body.querySelector('iframe')) frame(win);
}
function frame(win) {
  const el = make('iframe', {src: 'forecast.html#/forecaster', title: APPS.fx.name}), page = win.body.firstChild;
  const small = win.size(1180, 780);
  const back = () => {
    win.size(...small);
    win.el.classList.remove('starting');
    win.body.classList.remove('fills');
    win.body.replaceChildren(page);
    win.focus();
  };
  win.el.classList.add('starting');
  win.body.classList.add('fills');
  win.body.replaceChildren(el);
  el.onload = () => {
    const inside = el.contentWindow, doc = el.contentDocument, ask = inside.fetch;
    let lost = false;
    doc.head.append(make('style', {textContent: CURSORS_INSIDE}));
    win.el.classList.remove('starting');
    doc.addEventListener('pointerdown', () => win.focus());
    doc.addEventListener('click', e => {               /* its links back to the old pages belong to the desktop now */
      const to = e.target.closest('a')?.getAttribute('href') ?? '';
      if (to !== './' && !to.startsWith('legal.html')) return;
      e.preventDefault();
      to === './' ? back() : launch(to.endsWith('privacy') ? 'privacy' : 'impressum');
    }, true);
    inside.fetch = (...what) => {
      const forecast = String(what[0]).endsWith('/forecast');
      if (forecast) doc.body.classList.add('desk-busy');
      return ask(...what).then(reply => { lost = false; return reply; }, e => {
        if (el.isConnected && e.name !== 'AbortError' && !lost) { lost = true; unreachable(); }     /* not a request that Back cut off */
        throw e;
      }).finally(() => { if (forecast) doc.body.classList.remove('desk-busy'); });
    };
  };
}

/* ---------- settings ---------- */
function control(win) {
  const choice = (name, label, on, act, ...picture) => make('label', {className: 'choice'}, ...picture, Object.assign(make('input', {type: 'radio', name, checked: on}), {onchange: act}), label);
  const box = (title, ...inside) => make('fieldset', {}, make('legend', {textContent: title}), ...inside);
  const monitor = cls => make('i', {className: 'monitor ' + cls});
  win.body.classList.add('control');
  win.body.append(
    box('Appearance', choice('theme', 'Light', !settings.dark, () => { settings.dark = false; }, monitor('noon')), choice('theme', 'Dark', settings.dark, () => { settings.dark = true; }, monitor('midnight'))),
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
  ['What your browser remembers', 'Until you close the tab, your browser remembers in its session storage that you accepted the terms of the forecaster (entry \u201cfx_tos\u201d), and which price file and which backtest you had open, so that both are there again after a reload (entries \u201cfx_data\u201d and \u201cfx_run\u201d).\n\nWhat you choose in Settings stays in its local storage until you delete it: light or dark (entry \u201cxp_theme\u201d) and sound on or off (entry \u201cxp_sound\u201d). The same goes for what you set in Date and Time (entry \u201cxp_clock\u201d).\n\nThis is needed for functions you asked for (Section 25(2) no. 2 TDDDG).'],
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

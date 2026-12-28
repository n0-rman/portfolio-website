/* The one list of programs. The desktop, the explorer and the start menu all read it, so they cannot drift apart. */
import {cursors, icon} from './art.js';
import {game} from './game.js';
import {note, phone, play, reduced, settings, taps} from './settings.js';
import {drag, make, message, openWindow} from './windows.js';

export const APPS = {
  computer: {name: 'Computer', icon: 'computer', w: 640, h: 420, build: explorer},
  about: {name: 'About me', icon: 'about', open: showAbout},
  project: {name: 'FX Forecaster', icon: 'project', w: 640, h: 500, x: (W, w) => Math.max(100, W - 290 - w), y: () => 96, build: project},
  forecaster: {name: 'Forecaster', icon: 'forecaster', w: 1180, h: 780, open: tool},
  backtester: {name: 'Backtester', icon: 'backtester', w: 1180, h: 780, open: tool},
  cv: {name: 'CV_Altanbagana.pdf', icon: 'pdf', open: download},
  mail: {name: 'Contact', icon: 'mail', w: 600, h: 430, build: mail},
  interests: {name: 'Interests', icon: 'media', w: 420, h: 430, build: player},
  settings: {name: 'Settings', icon: 'settings', w: 400, build: control},
  impressum: {name: 'Impressum', title: 'Impressum.txt - Notepad', icon: 'legal', w: 520, h: 380, build: win => notepad(win, IMPRESSUM)},
  privacy: {name: 'Datenschutz', title: 'Datenschutz.txt - Notepad', icon: 'privacy', w: 620, h: 560, build: win => notepad(win, PRIVACY)},
  /* only under All Programs, Games */
  game: {name: 'Layer Shift', icon: 'cake', w: 600, h: 508, build: game},
};
/* What lies on the desktop, in this order. */
export const DESKTOP = ['computer', 'about', 'project', 'forecaster', 'backtester', 'cv', 'mail', 'interests'];

export function launch(id) {
  const app = APPS[id];
  return app.open ? app.open({id, ...app}) : openWindow({id, ...app});
}

/* An icon with its name: a mouse opens it with a double click, a finger with a tap, the keyboard with Enter. */
function item(name, picture, open) {
  const el = make('button', {className: 'item'}, icon(picture, 32), make('span', {}, ...name.split(/(?<=_)|(?=\.)/).flatMap(part => [part, make('wbr')])));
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
/* A box of the blue pane that Luna puts at the left of a folder. */
const group = (title, ...inside) => make('section', {className: 'group'}, make('h3', {textContent: title}), make('div', {}, ...inside));
const jump = (name, picture, act) => make('button', {className: 'jump', onclick: act}, icon(picture, 16), name);
const jumpTo = id => jump(APPS[id].name, APPS[id].icon, () => launch(id));

/* ---------- explorer ---------- */
const PATH = ['C:', 'user', 'altanbagana', 'desktop'];
function explorer(win) {
  const up = make('button', {className: 'btn', textContent: 'Up', onclick: () => show(depth - 1)});
  const address = make('output', {className: 'address', ariaLabel: 'Address'}), status = make('p', {className: 'status', role: 'status'});
  const files = make('div', {className: 'files'});
  const tree = PATH.map((name, i) => { const b = jump(name, i ? 'folder' : 'drive', () => show(i)); b.style.paddingLeft = i * 12 + 'px'; return b; });
  let depth;
  function show(to) {
    depth = to;
    const inside = depth === PATH.length - 1 ? DESKTOP.map(program) : [item(PATH[depth + 1], 'folder', () => show(depth + 1))];
    address.textContent = PATH.slice(0, depth + 1).join('\\') + '\\';
    files.replaceChildren(list('items', inside));
    status.textContent = inside.length + (inside.length === 1 ? ' object' : ' objects');
    up.disabled = !depth;
    tree.forEach((b, i) => { b.ariaCurrent = i === depth ? 'true' : null; });
  }
  win.body.classList.add('split');
  win.body.append(make('div', {className: 'tools'}, up, make('span', {textContent: 'Address'}), address),
    make('aside', {className: 'pane'}, group('Folders', list('', tree))), files, status);
  show(PATH.length - 1);
}

/* ---------- about me: a gadget on the desktop itself ---------- */
const about = document.querySelector('#about');
about.append(
  make('button', {className: 'cap close', ariaLabel: 'Close', title: 'Close', onclick() { play('close'); about.hidden = true; }}),
  Object.assign(new Image(600, 800), {src: 'me.webp', alt: 'Pink lilies', draggable: false}),
  make('div', {}, make('h2', {id: 'about-name', textContent: 'About Me'}), make('p', {textContent:
    'Hello welcome and here is my portfolio, I am Altanbagana and I am interested in Economics, Programming / Development and AI. I am 18 and I would love to work with you!'})));
about.tabIndex = -1;
about.onpointerdown = e => { if (!e.target.closest('button') && !phone.matches) drag(e, about, {w: innerWidth, h: document.querySelector('#desktop').clientHeight}); };
export function showAbout() {
  about.hidden = false;
  about.focus({preventScroll: true});
}

/* ---------- a project: what it is, what I did, stack, links, pictures ---------- */
function project(win) {
  const part = (title, ...inside) => make('section', {}, make('h3', {textContent: title}), ...inside), text = t => make('p', {textContent: t});
  const shot = (file, label) => make('figure', {}, make('a', {href: 'desktop/' + file, target: '_blank', rel: 'noopener'},
    Object.assign(new Image(1200, 750), {src: 'desktop/' + file, alt: label, loading: 'lazy'})), make('figcaption', {textContent: label}));
  win.body.classList.add('split', 'project');
  win.body.append(
    make('aside', {className: 'pane'}, group('Open', ...['forecaster', 'backtester'].map(jumpTo)), group('Other places', ...['mail', 'about'].map(jumpTo))),
    make('article', {className: 'read'},
      make('header', {}, icon('project', 48), make('div', {}, make('h3', {textContent: 'FX Forecaster'}), text('Finance, AI'))),
      part('What it is', text('Upload price history, confirm the columns, then get a range forecast in 30-minute steps.')),
      part('What I did', text('[Placeholder: what you built yourself, in your own words]')),
      part('Stack', list('dots', ['Python server on my own computer', 'Kronos model, run with PyTorch', 'Backtester with a SQLite research log', 'Plain HTML, CSS and JavaScript, charts with Lightweight Charts'].map(text))),
      part('Links', make('p', {}, ...['forecaster', 'backtester'].map(id => make('button', {className: 'btn', onclick: () => launch(id)}, icon(APPS[id].icon, 16), 'Open the ' + APPS[id].name)))),
      part('Screenshots', shot('forecaster.webp', 'Forecaster, on invented prices'), shot('backtester.webp', 'Backtester, on invented prices'))));
}

/* ---------- the two FX tools: forecast.html as it is, in a window. They need the Python server ---------- */
function unreachable(app) {
  message({id: 'unreachable', title: app.name, text: [app.name + ' cannot reach its server.',
    'The tool calculates in a program on the owner\u2019s computer, and that program does not answer. Nothing can be run until it does.',
    'On that computer, start it in the project folder with ".venv/bin/python server.py".'],
    buttons: [['Try again', () => launch(app.id)], ['Cancel']]});
}
/* Only the cursors reach into the tools. The chart sets its own cross. */
const CURSORS_INSIDE = cursors + `@media(hover:hover) and (pointer:fine){html{cursor:var(--arrow)}
  :is(a,button,select,summary,label,.drop,tr[tabindex]){cursor:var(--hand)!important}:is(input:not([type=checkbox]),textarea){cursor:var(--beam)!important}
  :disabled{cursor:var(--no)!important}.desk-busy *{cursor:var(--working)!important}}`;
async function tool(app) {
  document.body.classList.add('waiting');
  const there = await fetch('api/setup').then(r => r.ok && r.json()).catch(() => null);
  document.body.classList.remove('waiting');
  there ? openWindow({...app, build: win => frame(win, app)}) : unreachable(app);
}
function frame(win, app) {
  const el = make('iframe', {src: 'forecast.html#/' + app.id, title: app.name});
  win.el.classList.add('starting');
  win.body.classList.add('fills');
  win.body.append(el);
  el.onload = () => {
    const inside = el.contentWindow, page = el.contentDocument, ask = inside.fetch;
    let lost = false;
    page.head.append(make('style', {textContent: CURSORS_INSIDE}));
    win.el.classList.remove('starting');
    page.addEventListener('pointerdown', () => win.focus());
    page.addEventListener('click', e => {               /* its links back to the old pages belong to the desktop now */
      const to = e.target.closest('a')?.getAttribute('href') ?? '';
      if (to !== './' && !to.startsWith('legal.html')) return;
      e.preventDefault();
      to === './' ? win.close() : launch(to.endsWith('privacy') ? 'privacy' : 'impressum');
    }, true);
    inside.fetch = (...what) => {
      const forecast = String(what[0]).endsWith('/forecast');
      if (forecast) page.body.classList.add('desk-busy');
      return ask(...what).then(reply => { lost = false; return reply; }, e => {
        if (e.name !== 'AbortError' && !lost) { lost = true; unreachable(app); }
        throw e;
      }).finally(() => { if (forecast) page.body.classList.remove('desk-busy'); });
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
    box('Sound', choice('sound', 'Off', !settings.sound, () => settings.setSound(false)), choice('sound', 'On', settings.sound, () => { settings.setSound(true); play('good'); })),
    make('div', {className: 'buttons'}, make('button', {className: 'btn', textContent: 'OK', onclick: () => win.close()})));
  const follow = () => { win.body.querySelectorAll('[name=sound]').forEach((r, i) => { r.checked = !!i === settings.sound; }); };
  addEventListener('settings', follow);
  win.onclose = () => removeEventListener('settings', follow);
}

/* ---------- the CV ---------- */
function download(app) {
  const a = make('a', {href: 'desktop/' + app.name, download: app.name});
  document.body.append(a);
  a.click();
  a.remove();
}

/* ---------- contact: a mail program that hands the message to the visitor's own ---------- */
const EMAIL = 'baganappap@gmail.com', INSTAGRAM = 'instagram.com/altabishee';
function mail(win) {
  const row = (label, field) => make('label', {className: 'row'}, make('span', {textContent: label}), field);
  const subject = make('input', {name: 'subject', autocomplete: 'off'}), words = make('textarea', {name: 'message', ariaLabel: 'Message'}), said = make('p', {className: 'status', role: 'status', textContent: 'Send opens the message in your own mail program.'});
  const send = () => { location.href = `mailto:${EMAIL}?subject=${encodeURIComponent(subject.value)}&body=${encodeURIComponent(words.value)}`; };
  const copy = () => navigator.clipboard.writeText(EMAIL).then(() => { said.textContent = 'Address copied.'; }, () => { said.textContent = 'The address could not be copied. It is ' + EMAIL + '.'; });
  win.body.classList.add('split', 'mail');
  win.body.append(
    make('div', {className: 'tools'}, make('button', {className: 'btn', onclick: send}, icon('mail', 16), 'Send'), make('button', {className: 'btn', textContent: 'Copy address', onclick: copy})),
    make('aside', {className: 'pane'}, group('Contact', make('a', {className: 'jump', href: 'mailto:' + EMAIL, textContent: EMAIL}),
      make('a', {className: 'jump', href: 'https://www.' + INSTAGRAM + '/', target: '_blank', rel: 'noopener noreferrer', textContent: INSTAGRAM}))),
    make('form', {onsubmit: e => { e.preventDefault(); send(); }}, row('To:', make('input', {value: EMAIL, readOnly: true})), row('Subject:', subject), words), said);
}

/* ---------- interests: a media player, one track each ---------- */
const TRACKS = [
  {name: 'Economics', tune: [262, 330, 392, 494, 440, 392, 330, 294], paint(pen, w, h, t) {      /* prices going by */
    const y = i => h * (.5 + .2 * Math.sin(i / 5) + .1 * Math.sin(i / 1.7) + .05 * Math.sin(i * 2.3));
    for (let i = Math.floor(t * 5), x; (x = (i - t * 5) * 14) < w; i++) {
      const a = y(i), b = y(i + 1);
      pen.fillStyle = b < a ? '#8fe07a' : '#ff8a5c';
      pen.fillRect(x + 4, Math.min(a, b) - 6, 1, Math.abs(a - b) + 12);
      pen.fillRect(x, Math.min(a, b), 9, Math.abs(a - b) + 2);
    }
  }},
  {name: 'Programming / Development', tune: [220, 440, 330, 440, 247, 494, 330, 494], paint(pen, w, h, t) {      /* code being typed */
    const typed = t * 26, colours = ['#ffd34d', '#7fb0ff', '#8fe07a', '#d8e4ff'];
    for (let row = 0, used = 0; row < 40; row++) {
      const words = 2 + row * 7 % 4, y = 14 + row * 13 - Math.max(0, typed / 22 * 13 - h + 60);
      let x = 14 + [0, 1, 2, 2, 1, 2, 3, 1][row % 8] * 18;
      for (let i = 0; i < words; i++) {
        const long = 3 + (row * 5 + i * 11) % 8, seen = Math.min(long, Math.max(0, typed % 700 - used));
        pen.fillStyle = colours[(row + i * 3) % 4];
        pen.fillRect(x, y, seen * 7, 5);
        used += long; x += long * 7 + 8;
      }
    }
  }},
  {name: 'AI', tune: [196, 294, 392, 587, 523, 392, 294, 247], paint(pen, w, h, t) {      /* a small network, thinking */
    const layers = [4, 6, 6, 3], at = (l, i) => [w * (.16 + l * .227), h * (i + 1) / (layers[l] + 1)];
    layers.forEach((n, l) => { for (let i = 0; i < n; i++) {
      const [x, y] = at(l, i), glow = .5 + .5 * Math.sin(t * 2.4 - l * 1.1 + i * 1.9);
      for (let j = 0; j < (layers[l + 1] ?? 0); j++) {
        const [u, v] = at(l + 1, j);
        pen.strokeStyle = `rgb(127 176 255 / ${.08 + .5 * Math.max(0, Math.sin(t * 2.4 - l * 1.1 + i * 1.9 + j)) ** 4})`;
        pen.beginPath(); pen.moveTo(x, y); pen.lineTo(u, v); pen.stroke();
      }
      pen.fillStyle = `rgb(255 211 77 / ${.3 + .7 * glow})`;
      pen.fillRect(x - 5, y - 5, 10, 10);
    } });
  }},
];
function player(win) {
  const canvas = make('canvas', {width: 720, height: 400}), pen = canvas.getContext('2d'), now = make('p', {className: 'now', role: 'status'});
  const button = (name, label, act) => make('button', {className: 'round ' + name, ariaLabel: label, title: label, onclick: act});
  const playButton = button('play', 'Play', () => set(track, !on));
  const rows = TRACKS.map((t, i) => make('button', {className: 'track', textContent: t.name, onclick: () => set(i, true)}));
  let track = 0, on = false, time = 6, last, beat = 0, frameId;
  const paint = () => { pen.setTransform(1, 0, 0, 1, 0, 0); pen.fillStyle = '#050d24'; pen.fillRect(0, 0, 720, 400); pen.scale(2, 2); TRACKS[track].paint(pen, 360, 200, time); };
  const step = ms => {
    time += Math.min(.1, (ms - (last ?? ms)) / 1000);
    last = ms;
    if (time * 4 > beat) { beat = Math.floor(time * 4) + 1; note(TRACKS[track].tune[beat % 8], 0, .32, .04); }
    paint();
    frameId = requestAnimationFrame(step);
  };
  function set(to, playing) {
    if (to !== track) time = beat = 0;
    track = (to + TRACKS.length) % TRACKS.length;
    on = playing;
    last = undefined;
    cancelAnimationFrame(frameId);
    if (on) frameId = requestAnimationFrame(step); else { if (time < 6) time = 6; paint(); }
    playButton.classList.toggle('on', on);
    playButton.ariaLabel = playButton.title = on ? 'Pause' : 'Play';
    now.textContent = TRACKS[track].name;
    rows.forEach((r, i) => { r.ariaCurrent = i === track ? 'true' : null; });
  }
  win.body.classList.add('player');
  win.body.append(canvas, make('div', {className: 'deck'}, button('back', 'Previous', () => set(track - 1, on)), playButton, button('next', 'Next', () => set(track + 1, on)), now), list('tracks', rows));
  set(0, !reduced.matches);
  let was;
  win.onshow = shown => { if (!shown) { was = on; set(track, false); } else if (was) { was = false; set(track, true); } };
  win.onclose = () => cancelAnimationFrame(frameId);
}

/* ---------- impressum and privacy: two text files. [Brackets] are for the owner to fill in ---------- */
const IMPRESSUM = [['Impressum', '[Your full name]\n[Street and house number]\n[Postcode and town]\n[Country]\n[Email address]']];
const PRIVACY = [
  ['Datenschutz / Privacy', 'Last updated: 28 December 2026.\nResponsible for this website: [your full name], [address], [email address].'],
  ['The pages', 'This website sets no cookies, shows no advertising and does not track or count visitors. Scripts and pictures come from the website itself, so opening it contacts no other company.'],
  ['The forecaster and backtester', 'They run on the computer that started them and answer only that computer. Price files you choose are read by your browser and handed to the program on the same computer. Your price files, strategies, settings and results are stored there, in the folder \u201cruns\u201d, until you delete them. None of this is sent to me or to anyone else.\n\nPaper trading is a simulation. It has no connection to a broker and cannot place an order.'],
  ['What your browser remembers', 'Until you close the tab, your browser remembers in its session storage that you accepted the terms of the forecaster (entry \u201cfx_tos\u201d), and which price file and which backtest you had open, so that both are there again after a reload (entries \u201cfx_data\u201d and \u201cfx_run\u201d).\n\nWhat you choose in Settings stays in its local storage until you delete it: light or dark (entry \u201cxp_theme\u201d) and sound on or off (entry \u201cxp_sound\u201d).\n\nThis is needed for functions you asked for (Section 25(2) no. 2 TDDDG).'],
  ['Email', 'If you write to me, I use your address and your message only to answer you, and delete them when they are no longer needed (Art. 6(1)(b) and (f) GDPR).'],
  ['Links to other websites', 'Links lead to websites with their own privacy rules. They learn about your visit only when you click.'],
  ['Your rights', 'You can ask which personal data I hold about you, and ask me to correct, delete, restrict or hand it over. You can object to its use, and you can complain to a data protection authority, for example the one where you live.'],
];
function notepad(win, parts) {
  win.body.classList.add('notepad');
  win.body.tabIndex = 0;
  win.body.append(...parts.flatMap(([title, text]) => [make('h3', {textContent: title}), make('p', {textContent: text})]));
}

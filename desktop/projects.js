/* Projects: the blue pane with the list and the way in, and beside it what the chosen one is. The FX tool opens in a window of its own. */
import {launch} from './apps.js';
import {cursors, icon} from './art.js';
import {follow, say} from './details.js';
import {make, message, roam} from './windows.js';

const FX = 'FX Forecaster / Backtester';
/* `did` is the owner's own text, from My details. */
const PROJECTS = [
  {name: FX, icon: 'fx', kind: 'Finance, AI', what: 'Upload price history, confirm the columns, then get a range forecast in 30-minute steps.', did: 'project', open: start,
    stack: ['Python, with a local server', 'Kronos model, run with PyTorch', 'Backtester with a SQLite research log', 'Plain HTML, CSS and JavaScript, charts with Lightweight Charts'],
    shots: [['forecaster.webp', 'Forecaster, on invented prices'], ['backtester.webp', 'Backtester, on invented prices']]},
  {name: 'This desktop', icon: 'computer', kind: 'Web, illustration', what: 'A Windows XP desktop that stands somewhere in the Mongolian steppe. Its wallpaper, icons, sounds and game are made in code.', did: 'desktop_project',
    stack: ['Plain HTML, CSS and JavaScript, no framework', 'Wallpaper painted with Python and SVG', 'Game pictures rendered with GLSL', 'Sounds made with Web Audio'],
    shots: [['steppe-day.webp', 'By day'], ['steppe-night.webp', 'By night']]},
];

const group = (title, ...inside) => make('section', {className: 'group'}, make('h3', {textContent: title}), make('div', {}, ...inside));
const text = words => make('p', {textContent: words});
const list = els => make('ul', {}, ...els.map(el => make('li', {}, el)));

export function projects(win) {
  const pane = make('aside', {className: 'pane'}), page = make('article', {className: 'read', tabIndex: 0});
  const links = PROJECTS.map(project => make('button', {className: 'link', onclick: () => show(project)}, icon(project.icon, 16), project.name)), did = make('p');
  const open = make('button', {className: 'btn go', textContent: 'Start'});
  let shown = PROJECTS[0];
  const part = (title, ...inside) => make('section', {}, make('h3', {textContent: title}), ...inside);
  const shot = ([file, label]) => make('figure', {}, make('a', {href: 'desktop/' + file, target: '_blank', rel: 'noopener'},
    Object.assign(new Image(1200, 750), {src: 'desktop/' + file, alt: label, loading: 'lazy'})), make('figcaption', {textContent: label}));
  const first = group('Projects', list(links)), opening = group('Open', open), stack = make('div');
  function show(project) {
    shown = project;
    links.forEach((link, i) => link.setAttribute('aria-current', PROJECTS[i] === project));
    opening.hidden = !project.open;
    open.onclick = project.open;
    stack.replaceChildren(list(project.stack.map(text)));
    page.replaceChildren(
      make('header', {}, icon(project.icon, 48), make('div', {}, make('h3', {textContent: project.name}), text(project.kind))),
      part('What it is', text(project.what)), part('What I did', did), part('Screenshots', ...project.shots.map(shot)));
    page.scrollTop = 0;
    write();
  }
  const write = () => did.replaceChildren(say(shown.did, 'Placeholder: what you built yourself, in your own words'));
  pane.append(first, opening, make('section', {className: 'group'}, make('h3', {textContent: 'Made with'}), stack));
  roam(first, '.link');
  win.body.append(make('div', {className: 'split'}, pane, page));
  show(shown);
  follow(win, write);
}

/* ---------- the FX tool: forecast.html as it is. It needs the Python server ---------- */
function unreachable() {
  message({id: 'unreachable', title: FX, text: [FX + ' cannot reach its server.',
    'The tool calculates in a program on the owner\u2019s computer, and that program does not answer. Nothing can be run until it does.',
    'On that computer, start it in the project folder with ".venv/bin/python server.py".'],
    buttons: [['Try again', start], ['Cancel']]});
}
async function start() {
  document.body.classList.add('waiting');
  const there = await fetch('api/setup').then(r => r.ok && r.json()).catch(() => null);
  document.body.classList.remove('waiting');
  there ? launch('fx') : unreachable();
}

/* Only the cursors reach into the tool, and its terms lose a second way out: Decline does the same. The chart sets its own cross. */
const CURSORS_INSIDE = cursors + `@media(hover:hover) and (pointer:fine){html{cursor:var(--arrow)}
  :is(a,button,select,summary,label,.drop,tr[tabindex]){cursor:var(--hand)!important}:is(input:not([type=checkbox]),textarea){cursor:var(--beam)!important}
  :disabled{cursor:var(--no)!important}.desk-busy *{cursor:var(--working)!important}}
  [data-view=terms] .back{display:none}`;
export function tool(win) {
  const el = make('iframe', {src: 'forecast.html#/forecaster', title: FX});
  win.el.classList.add('starting');
  win.body.classList.add('fills');
  win.body.append(el);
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
      to === './' ? win.close() : launch(to.endsWith('privacy') ? 'privacy' : 'impressum');
    }, true);
    inside.fetch = (...what) => {
      const forecast = String(what[0]).endsWith('/forecast');
      if (forecast) doc.body.classList.add('desk-busy');
      return ask(...what).then(reply => { lost = false; return reply; }, e => {
        if (el.isConnected && e.name !== 'AbortError' && !lost) { lost = true; unreachable(); }     /* not a request that closing cut off */
        throw e;
      }).finally(() => { if (forecast) doc.body.classList.remove('desk-busy'); });
    };
  };
}

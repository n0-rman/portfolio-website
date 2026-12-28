/* The one list of programs. The desktop, the explorer and the start menu all read it, so they cannot drift apart. */
import {icon} from './art.js';
import {taps, phone} from './settings.js';
import {make, openWindow} from './windows.js';

export const APPS = {
  computer: {name: 'Computer', icon: 'computer', w: 640, h: 420, build: explorer},
};
/* What lies on the desktop, in this order. */
export const DESKTOP = ['computer'];

export function launch(id) {
  const app = APPS[id];
  return app.open ? app.open({id, ...app}) : openWindow({id, ...app});
}

/* An icon with its name: a mouse opens it with a double click, a finger with a tap, the keyboard with Enter. */
function item(name, picture, open) {
  const el = make('button', {className: 'item'}, icon(picture, 32), make('span', {textContent: name}));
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

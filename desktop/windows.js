/* The window manager: open, move, resize, minimize, maximize, close, stack, and one taskbar button per window. */
import {icon} from './art.js';
import {phone, play, reduced} from './settings.js';

const layer = document.querySelector('#windows'), tasks = document.querySelector('#tasks');
const wins = new Map();
const MIN_W = 240, MIN_H = 140;
let top = 0, opened = 0;

export const make = (tag, props = {}, ...children) => {
  const el = Object.assign(document.createElement(tag), props);
  el.append(...children);
  return el;
};

const room = () => ({w: innerWidth, h: layer.clientHeight});
const front = () => [...wins.values()].filter(w => !w.minimized).sort((a, b) => b.el.style.zIndex - a.el.style.zIndex)[0];

function show(active) {
  for (const w of wins.values()) {
    w.el.classList.toggle('active', w === active);
    w.task?.setAttribute('aria-pressed', w === active);
  }
}
/* The desktop itself was clicked: no window is in front any more. */
export const unfocus = () => show();

/* `app`: {id, title, icon, w, h, x, y, dialog, pinned, quiet, build(win)}. A program that is open already comes to the front.
   A pinned window can only be minimized, so it is never lost. */
export function openWindow(app) {
  const known = wins.get(app.id);
  if (known) { known.focus(); return known; }

  const from = document.activeElement, title = app.title ?? app.name;
  const button = (name, label, act) => make('button', {className: 'cap ' + name, ariaLabel: label, title: label, onclick: act});
  const heading = make('h2', {id: 'title-' + app.id, textContent: title});
  const min = !app.dialog && button('min', 'Minimize', () => win.minimize());
  const sizable = !app.dialog && !app.pinned;
  const max = sizable && button('max', 'Maximize', () => win.maximize());
  const close = !app.pinned && button('close', 'Close', () => win.close());
  const bar = make('header', {className: 'title'}, icon(app.icon, 16), heading, ...[min, max, close].filter(Boolean));
  const body = make('div', {className: 'body'});
  const el = make('section', {className: 'win' + (app.dialog ? ' dialog' : app.pinned ? ' pinned' : ''), tabIndex: -1}, bar, body);
  el.setAttribute('role', app.dialog ? 'alertdialog' : 'dialog');
  el.setAttribute('aria-labelledby', heading.id);

  const win = {
    id: app.id, el, body, minimized: false, onclose: null,
    focus() {
      if (win.minimized) { win.minimized = false; el.classList.remove('minimized'); zoom(win.task, el); play('restore'); }
      if (!el.classList.contains('active')) el.style.zIndex = ++top;
      show(win);
      if (!el.contains(document.activeElement)) el.focus({preventScroll: true});
      win.onshow?.(true);
    },
    minimize() {
      play('minimize');
      zoom(el, win.task);
      win.minimized = true;
      el.classList.add('minimized');
      win.onshow?.(false);
      next();
    },
    maximize() {
      const on = el.classList.toggle('maximized');
      max.ariaLabel = max.title = on ? 'Restore' : 'Maximize';
      win.focus();
    },
    /* A new size around the same middle, as far as the screen allows; returns the old one. */
    size(w, h) {
      const old = [el.offsetWidth, el.offsetHeight], {w: W, h: H} = room(), wide = Math.min(w, W - 16), high = Math.min(h, H - 16);
      if (el.classList.contains('maximized')) return old;
      const x = el.offsetLeft + (old[0] - wide) / 2, y = el.offsetTop + (old[1] - high) / 2;
      Object.assign(el.style, {width: wide + 'px', height: high + 'px'});
      place(el, Math.max(0, Math.min(x, W - wide)), Math.max(0, Math.min(y, H - high)));
      return old;
    },
    close() {
      play('close');
      win.onclose?.();
      wins.delete(app.id);
      el.remove();
      win.task?.remove();
      next();
      if (!front() && from?.isConnected) from.focus({preventScroll: true});
    },
  };
  const next = () => { const w = front(); w ? w.focus() : show(); };

  const {w: W, h: H} = room(), w = Math.min(app.w, W - 16), h = app.h && Math.min(app.h, H - 16), step = 22 * (opened++ % 6);
  Object.assign(el.style, {width: w + 'px', height: h ? h + 'px' : 'auto'});
  if (!app.dialog) {
    win.task = make('button', {className: 'task', title, ariaLabel: title, onclick: () => el.classList.contains('active') ? win.minimize() : win.focus()},
      icon(app.icon, 16), make('span', {textContent: title}));
    tasks.append(win.task);
  }
  if (sizable) {
    bar.ondblclick = e => e.target.closest('button') || phone.matches || win.maximize();
    for (const way of ['n', 's', 'w', 'e', 'nw', 'ne', 'sw', 'se']) {
      const edge = make('i', {className: 'edge ' + way});
      edge.onpointerdown = e => resize(e, win, way);
      el.append(edge);
    }
  }
  bar.onpointerdown = e => { if (!e.target.closest('button') && !el.classList.contains('maximized')) drag(e, el); };
  el.addEventListener('pointerdown', () => el.classList.contains('active') || win.focus());
  if (app.dialog) el.onkeydown = e => { if (e.key === 'Escape') win.close(); };

  wins.set(app.id, win);
  layer.append(el);
  app.build(win);
  const x = app.x?.(W, w) ?? (W - w) / 2 - 40 + step, y = app.y?.(H, el.offsetHeight) ?? (H - el.offsetHeight) / 3 - 30 + step;
  place(el, Math.max(0, Math.min(x, W - w)), Math.min(y, H - el.offsetHeight));
  win.focus();
  if (!app.quiet) play(app.dialog ? 'error' : 'open');
  return win;
}

/* The title bar never leaves the screen, so a window can always be caught again. */
function place(el, x, y) {
  const {w, h} = room();
  el.style.left = Math.round(Math.min(Math.max(x, 60 - el.offsetWidth), w - 60)) + 'px';
  el.style.top = Math.round(Math.min(Math.max(y, 0), h - 28)) + 'px';
}
addEventListener('resize', () => wins.forEach(w => place(w.el, w.el.offsetLeft, w.el.offsetTop)));

/* Follows the pointer until it is let go. Frames would swallow its moves, so they do not listen meanwhile. */
function follow(e, move, done) {
  if (e.button) return;
  const x0 = e.clientX, y0 = e.clientY, el = e.currentTarget;
  el.setPointerCapture(e.pointerId);
  document.body.classList.add('dragging');
  el.onpointermove = m => move(m.clientX - x0, m.clientY - y0);
  el.onlostpointercapture = () => { el.onpointermove = el.onlostpointercapture = null; document.body.classList.remove('dragging'); done?.(); };
}

/* Windows on a phone fill the screen and stay put. */
function drag(e, el) {
  if (phone.matches && !el.classList.contains('dialog')) return;
  const x = el.offsetLeft, y = el.offsetTop;
  follow(e, (dx, dy) => place(el, x + dx, y + dy));
}

function resize(e, win, way) {
  const {offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h, style} = win.el;
  follow(e, (dx, dy) => {
    if (way.includes('e')) style.width = Math.max(MIN_W, w + dx) + 'px';
    if (way.includes('s')) style.height = Math.max(MIN_H, h + dy) + 'px';
    if (way.includes('w')) { const now = Math.max(MIN_W, w - dx); style.width = now + 'px'; style.left = x + w - now + 'px'; }
    if (way.includes('n')) { const now = Math.min(Math.max(MIN_H, h - dy), y + h); style.height = now + 'px'; style.top = y + h - now + 'px'; }
  });
}

/* The title bar flies between a window and its taskbar button. */
function zoom(a, b) {
  if (reduced.matches || !a || !b) return;
  const [p, q] = [a, b].map(el => el.getBoundingClientRect()), ghost = make('div', {className: 'ghost'});
  document.body.append(ghost);
  const at = r => ({left: r.x + 'px', top: r.y + 'px', width: r.width + 'px', height: '26px'});
  ghost.animate([at(p), at(q)], {duration: 200, easing: 'linear'}).onfinish = () => ghost.remove();
}

/* A Luna message box. `buttons`: [label, action] pairs; every one of them closes it. */
export function message({id, title, icon: picture = 'error', text, buttons = [['OK']]}) {
  return openWindow({id, title, icon: picture, w: 400, dialog: true, build(win) {
    const row = make('div', {className: 'buttons'}, ...buttons.map(([label, act]) =>
      make('button', {className: 'btn', textContent: label, onclick() { win.close(); act?.(); }})));
    win.body.append(make('div', {className: 'message'}, icon(picture, 32), make('div', {}, ...text.map(t => make('p', {textContent: t})))), row);
    win.el.setAttribute('aria-describedby', (win.body.firstChild.id = id + '-text'));
    setTimeout(() => row.firstChild.focus());
  }});
}

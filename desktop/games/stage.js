/* What all games share: a clock that stands still while nobody looks, the paper poster in front of the game, and for those that draw on
   a canvas their pictures, its size and the sky. */
import {reduced} from '../settings.js';
import {make} from '../windows.js';

export const mod = (a, b) => (a % b + b) % b, within = (n, low, high) => Math.max(low, Math.min(high, n));
/* How far something that follows softly comes in this time. */
export const soft = (seconds, fast) => 1 - Math.exp(-seconds * fast);

/* Returns run(on). While it is on, step(seconds) is called for every frame. It waits while the window is minimized or the page is in the
   background, ends with the window, and never makes up for a gap: a game goes on where it was. */
export function loop(win, step) {
  let on = false, shown = true, frame, last;
  const tick = ms => {
    frame = requestAnimationFrame(tick);
    const passed = win.el.classList.contains('active') ? Math.min(.1, (ms - (last ?? ms)) / 1000) : 0;
    last = ms;
    step(passed);
  };
  const turn = () => { cancelAnimationFrame(frame); last = undefined; if (on && shown && !document.hidden) frame = requestAnimationFrame(tick); };
  document.addEventListener('visibilitychange', turn);
  win.onshow = now => { if (now !== shown) { shown = now; turn(); } };
  win.onclose = () => { on = false; turn(); document.removeEventListener('visibilitychange', turn); };
  return now => { on = now; turn(); };
}

/* The focus goes to `el` if its window is in front, unless the visitor is at work elsewhere. */
export function lead(win, el) {
  const at = document.activeElement;
  if (win.el.classList.contains('active') && (at === document.body || win.el.contains(at))) el.focus({preventScroll: true});
}

/* Returns show(title, picture, words, buttons), which puts a poster in front of what the window holds so far, and returns its buttons.
   `buttons`: [label, action]; each of them takes the poster away, and the first is the main one. */
export function poster(win) {
  const behind = [...win.body.children], curtain = make('div', {className: 'curtain', hidden: true});
  const cover = on => { curtain.hidden = !on; behind.forEach(el => { el.inert = on; }); };
  win.body.append(curtain);
  /* A key that is still held down from the game presses nothing here. */
  curtain.onkeydown = e => { if (e.repeat && [' ', 'Enter'].includes(e.key)) e.preventDefault(); };
  return (title, picture, words, buttons) => {
    const row = buttons.map(([label, act]) => make('button', {className: 'send', textContent: label, onclick() { cover(false); act(); }}));
    curtain.replaceChildren(make('div', {className: 'poster', role: 'dialog', ariaLabel: [title, ...words].join('. ')}, make('h3', {textContent: title}), picture, ...words.map(textContent => make('p', {textContent})), make('div', {className: 'ways'}, ...row)));
    cover(true);
    lead(win, row[0]);
    return row;
  };
}

/* The pictures of a game, in desktop/art/`folder`: `load` asks for those that are not there yet. One that does not come is not drawn;
   the game can be played all the same. */
export function gallery(folder, names) {
  const pictures = {};
  return {pictures, load: () => Promise.all(names.filter(name => !pictures[name]).map(async name => {
    const picture = new Image();
    picture.src = `desktop/art/${folder}/${name}.webp`;
    await picture.decode().then(() => { pictures[name] = picture; }, () => {});
  }))};
}

/* Fits the canvas into its box, which shows at least `least` x `low` units. Returns how many of them it shows, how many CSS pixels a unit
   has, and how many pixels of the canvas (k); nothing while the box is not seen. */
export function measure(box, canvas, least, low) {
  const {clientWidth: w, clientHeight: h} = box;
  if (!w || !h) return;
  /* The pictures have 2 pixels for a unit: a canvas that is much finer than they are only costs time. */
  const scale = Math.min(h / low, w / least), k = Math.min(scale * devicePixelRatio, 2.6);
  canvas.width = Math.round(w / scale * k);
  canvas.height = Math.round(h / scale * k);
  box.style.setProperty('--u', scale + 'px');
  return {scale, k, wide: w / scale, high: h / scale};
}

/* Sky and sun do not move, so they are painted once for each size and light. `horizon` and `foot` in units: down to there reaches the
   spray, and from there on it is green, for where the land falls away. The sun: how far across, how high its middle, how large. */
export function paintSky(backdrop, canvas, {'../sun': sun, '../flames': flames, '../spray': spray}, {sky, sun: [x, y, size]}, {k, wide, horizon, foot}) {
  const c = backdrop.getContext('2d');
  backdrop.width = canvas.width;
  backdrop.height = canvas.height;
  const fade = c.createLinearGradient(0, 0, 0, (horizon - 36) * k);
  sky.forEach((colour, i) => fade.addColorStop(i / 2, colour));
  c.fillStyle = fade;
  c.fillRect(0, 0, backdrop.width, backdrop.height);
  if (spray) {
    const grain = make('canvas', {width: backdrop.width, height: backdrop.height}), g = grain.getContext('2d'), thin = g.createLinearGradient(0, 0, 0, horizon * k);
    g.scale(k, k);
    for (let i = 0; i < wide; i += 320) for (let j = 0; j < horizon + 64; j += 320) g.drawImage(spray, i, j, 320, 320);
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalCompositeOperation = 'source-in';
    thin.addColorStop(0, '#1f6f8580'); thin.addColorStop(1, '#1f6f8500');
    g.fillStyle = thin;
    g.fillRect(0, 0, grain.width, grain.height);
    c.drawImage(grain, 0, 0);
  }
  c.imageSmoothingQuality = 'high';
  for (const picture of [flames, sun]) if (picture) c.drawImage(picture, (x * wide - size / 2) * k, (y - size / 2) * k, size * k, size * k);
  c.fillStyle = '#7c9343';
  c.fillRect(0, foot * k, backdrop.width, backdrop.height);
}

/* A word that jumps into the picture. */
export function pop(word, text) {
  word.textContent = text;
  word.classList.add('on');
  if (!reduced.matches) word.animate([{scale: .5, opacity: 0}, {scale: 1.12, opacity: 1, offset: .6}, {scale: 1}], {duration: 220});
}

/* Calls `rest` when the focus leaves the window, by whatever way. */
export const away = (win, rest) => win.el.addEventListener('blur', () => setTimeout(() => { if (!document.hasFocus() || !win.el.contains(document.activeElement)) rest(); }), true);

/* What all games share: a clock that stands still while nobody looks, and the paper poster in front of the game. */
import {make} from '../windows.js';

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

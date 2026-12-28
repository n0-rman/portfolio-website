/* The shell: icons, start menu, taskbar and tray. */
import './scene.js';
import {icon} from './art.js';
import {APPS, DESKTOP, launch, program} from './apps.js';
import {make, unfocus} from './windows.js';

const $ = s => document.querySelector(s);

$('#icons').append(...DESKTOP.map(id => make('li', {}, program(id))));
$('#desktop').onpointerdown = e => {
  if (e.target.closest('button, a, #about')) return;
  unfocus();
  document.querySelectorAll('.item.on').forEach(el => el.classList.remove('on'));
};

/* ---------- start menu ---------- */
const start = $('#start'), startButton = $('#start-button');
startButton.prepend(icon('logo', 16));

const entry = (id, size = 16) => make('button', {className: 'entry', onclick() { closeStart(); launch(id); }}, icon(APPS[id].icon, size), APPS[id].name);
const lines = els => els.map(el => make('li', {}, el));
function flyout(name, picture, inside) {
  const menu = make('ul', {className: 'fly', hidden: true}, ...lines(inside));
  const open = on => { menu.hidden = !on; button.ariaExpanded = on; };
  const button = make('button', {className: 'entry more', ariaExpanded: 'false', ariaHasPopup: 'true', onclick: () => open(menu.hidden)}, icon(picture, 16), name);
  const both = make('div', {className: 'branch'}, button, menu);
  both.onpointerenter = e => { if (e.pointerType === 'mouse') setTimeout(() => both.matches(':hover') && open(true), 250); };
  both.onpointerleave = e => { if (e.pointerType === 'mouse') open(false); };
  return both;
}
function buildStart() {
  const has = ids => ids.filter(id => APPS[id]);
  const games = has(['game']).map(id => entry(id)), all = has(['project', 'forecaster', 'backtester', 'cv', 'mail', 'interests', 'computer', 'settings']).map(id => entry(id));
  start.replaceChildren(
    make('header', {}, Object.assign(new Image(40, 48), {src: 'me.webp', alt: ''}), make('b', {textContent: 'Altanbagana'})),
    make('div', {className: 'columns'},
      make('ul', {}, ...lines([...has(['project', 'forecaster', 'backtester', 'mail', 'interests', 'cv']).map(id => entry(id, 32)),
        flyout('All Programs', 'folder', [...games.length ? [flyout('Games', 'games', games)] : [], ...all])])),
      make('ul', {}, ...lines(has(['about', 'computer', 'settings', 'impressum', 'privacy']).map(id => entry(id))))),
    make('p', {textContent: '\u00a9 2026 Altanbagana. All rights reserved.'}));
}
function openStart() { buildStart(); start.hidden = false; startButton.ariaExpanded = 'true'; }
function closeStart() { start.hidden = true; startButton.ariaExpanded = 'false'; }
startButton.onclick = () => start.hidden ? openStart() : closeStart();
addEventListener('pointerdown', e => { if (!start.hidden && !e.target.closest('#start, #start-button')) closeStart(); });
addEventListener('blur', closeStart);                   /* a click into one of the tools' frames */
addEventListener('keydown', e => { if (e.key === 'Escape' && !start.hidden) { closeStart(); startButton.focus(); } });
start.addEventListener('focusout', e => { if (e.relatedTarget && !e.relatedTarget.closest('#start, #start-button')) closeStart(); });

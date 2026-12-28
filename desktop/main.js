/* The shell: icons, start menu, taskbar and tray. */
import {icon} from './art.js';
import {APPS, DESKTOP, launch, program} from './apps.js';
import {tray} from './clock.js';
import {mine} from './details.js';
import {phone, play, taps} from './settings.js';
import './scene.js';
import {make, openWindow, roam, unfocus} from './windows.js';

const $ = s => document.querySelector(s);

$('#icons').append(...DESKTOP.map(id => make('li', {}, program(id))));
roam($('#icons'), '.item');
$('#desktop').onpointerdown = e => {
  if (e.target.closest('button')) return;
  unfocus();
  document.querySelectorAll('.item.on').forEach(el => el.classList.remove('on'));
};

/* ---------- start menu ---------- */
const start = $('#start'), startButton = $('#start-button');
roam(start, '.entry');
startButton.prepend(icon('logo', 22));

const entry = id => make('button', {className: 'entry', onclick() { closeStart(); launch(id); }}, icon(APPS[id].icon, 16), APPS[id].name);
/* Only what does not lie on the desktop. */
function buildStart() {
  start.replaceChildren(
    make('header', {}, Object.assign(new Image(40, 48), {src: 'me.webp', alt: ''}), make('b', {textContent: 'Altanbagana'})),
    make('i', {className: 'strip'}),
    make('ul', {}, ...['settings', 'impressum', 'privacy', ...mine ? ['details'] : []].map(id => make('li', {}, entry(id)))),
    make('p', {textContent: '\u00a9 2026 Altanbagana. All rights reserved.'}));
}
function openStart() { buildStart(); start.hidden = false; startButton.ariaExpanded = 'true'; }
function closeStart() { start.hidden = true; startButton.ariaExpanded = 'false'; }
startButton.onclick = () => start.hidden ? openStart() : closeStart();
addEventListener('pointerdown', e => { if (!start.hidden && !e.target.closest('#start, #start-button')) closeStart(); });
addEventListener('blur', closeStart);                   /* a click into one of the tools' frames */
addEventListener('keydown', e => { if (e.key === 'Escape' && !start.hidden) { closeStart(); startButton.focus(); } });
start.addEventListener('focusout', e => { if (e.relatedTarget && !e.relatedTarget.closest('#start, #start-button')) closeStart(); });

/* ---------- tray ---------- */
tray($('#clock'));
$('#clock').onclick = () => launch('clock');

/* one hint for the mouse; a finger needs none */
if (!taps.matches && !phone.matches) setTimeout(() => {
  const tip = make('aside', {id: 'tip', role: 'status'}, icon('info', 16), make('p', {textContent: 'Double-click an icon to open it.'}),
    make('button', {ariaLabel: 'Close tip', textContent: '\u00d7', onclick: () => tip.remove()}));
  document.body.append(tip);
  play('tip');
  addEventListener('pointerdown', () => tip.remove(), {capture: true, once: true});
  setTimeout(() => tip.remove(), 9000);
}, 1500);

/* a [placeholder] was pressed: to its field */
document.addEventListener('fill-in', e => launch('details').field(e.detail));

/* ---------- as the desk was left ---------- */
openWindow({id: 'about', ...APPS.about});

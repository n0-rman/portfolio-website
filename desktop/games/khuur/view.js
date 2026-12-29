/* The game of the morin khuur: what one sees, hears and presses. Notes run along the two strings to the bow; whoever plays well gets
   listeners. When a stroke counts is decided in rules.js, and the songs stand in songs.js; both know nothing of all this. */
import {best, score} from '../../progress.js';
import {beat, bow, lag, play, reduced} from '../../settings.js';
import {make, roam} from '../../windows.js';
import {away, gallery, lead, loop, measure, mod, paintSky, pop, poster, soft, within} from '../stage.js';
import {FULL, PASS, beats, lift, press, resume, share, start, step} from './rules.js';
import {SONGS} from './songs.js';
import {HIT, STRINGS, THINGS} from './things.js';

/* The box shows at least so many units; the neck of the instrument takes NECK of them. */
const WIDE = 520, HIGH = 392, NECK = 128;
const ART = {
  '../sun': [600, 600], '../flames': [600, 600], '../spray': [320, 320], '../cloud-1': [620, 220], '../cloud-3': [560, 220], '../race/far': [1800, 230], '../race/hills': [1600, 200], '../archery/field': [1400, 300],
  things: [950, 0], neck: [1400, NECK], bow: [60, 240], beads: [128, 64],
};
const {pictures, load} = gallery('khuur', Object.keys(ART));
/* The light of each song: morning, noon, a golden evening, dusk. The sun: how far across, how far above the horizon, how large. */
const LIGHT = [
  {sky: ['#7fb5bd', '#cfe0d2', '#fbe3c8'], land: '#fff3e6', sun: [.84, 92, 96]},
  {sky: ['#5b9ba6', '#8dbcbb', '#e2e3c8'], land: '#ffffff', sun: [.16, 108, 92]},
  {sky: ['#b8705a', '#eb9f5c', '#fbd88c'], land: '#ffdcae', sun: [.82, 70, 120]},
  {sky: ['#3d3f73', '#a4607a', '#f0a070'], land: '#e4bfc4', sun: [.18, 44, 130]},
];
/* Units a second, so that a quick song does not crowd its notes. */
const SPEED = [150, 180, 215, 235];
/* Who comes to listen, one after the other: picture, how far beside the player, how far in front, whether turned round. */
const LISTENERS = [['kid', -112, 16, true], ['sheep', 122, 14], ['girl', -164, -4], ['foal', 176, -14], ['grandma', 232, 6], ['horse', -232, -20, true], ['calf', 128, -34], ['camel', 262, -40]];
const TONES = [['#d2482c', '#48121a'], ['#3f93c8', '#143b5c']];
/* From UNESCO, Wikipedia and the Mongolian Journal of Arts and Culture. */
const FACTS = ['The morin khuur has two strings of horsehair, and its neck ends in the head of a horse.', 'One well-known tune is called Joroo mori, the ambling horse.',
  'The little finger and the ring finger touch the hair of the bow. That gives a note its accent.', 'Some tunes for the morin khuur, called tatlaga, are meant to tame animals.'];

/* What the poster says after a song: [title, picture, words]. The advice comes from what went wrong most. */
export function verdict(song, percent, {tally, notes}) {
  const {missed, early, late, scratch, let: dropped} = tally, many = part => notes.length * part;
  if (percent >= FULL) return ['Everybody listens', 2, FACTS[song]];
  const advice = scratch > many(.15) ? 'Wait for the note: a stroke without one scratches, and costs a point.' : missed > many(.3) ? 'Many notes slipped by. Keep one finger ready for each string.'
    : dropped > 2 ? 'Hold the long notes until their ribbon has passed the bow.' : early > late * 2 && early > many(.15) ? 'You are often a little early. Wait until the note lies under the bow.'
      : late > early * 2 && late > many(.15) ? 'You are often a little late. Look ahead along the strings.' : 'The hooves keep the time. Let them carry you.';
  return percent >= PASS ? ['A good song', 1, FACTS[song]] : ['Once more', 0, advice];
}

export function khuur(win) {
  const el = (tag, className, ...inside) => make(tag, {className}, ...inside);
  const canvas = make('canvas', {ariaLabel: 'A player with a morin khuur before a ger, and the strings along which the notes come'}), ctx = canvas.getContext('2d', {alpha: false}), backdrop = make('canvas');
  canvas.role = 'img';
  const word = el('b', 'word'), steppe = el('div', 'steppe', canvas, word), told = make('p', {className: 'vh', role: 'status'});
  const name = el('b', ''), percent = el('span', 'rank'), fill = el('i', 'fill'), mark = el('i', 'mark'), meter = make('div', {className: 'meter', role: 'meter', ariaLabel: 'How much of the song you have played'}, fill, mark), row = el('span', 'row');
  const halt = make('button', {className: 'halt', ariaLabel: 'Pause', title: 'Pause (P)', onpointerdown: e => { if (!e.isPrimary) pause(); }, onclick: () => pause()});
  const string = (n, label, keys) => make('button', {className: `part chord ${n ? 'thin' : 'thick'}`, title: `${label} (${keys})`,
    onpointerdown: e => { if (e.button) return; e.currentTarget.setPointerCapture(e.pointerId); down(e.pointerId, n, e); }, onlostpointercapture: e => up(e.pointerId, e), onclick: e => { if (!e.detail) { down('click', n, e); up('click', e); } }}, el('i', 'bead'), el('span', '', label, el('small', '', keys)));
  const pulls = [string(0, 'Thick string', 'F or \u2190'), string(1, 'Thin string', 'J or \u2192')], panel = el('div', 'panel', ...pulls);
  mark.style.setProperty('--ready', PASS / 100);
  win.body.classList.add('game', 'fiddler');
  win.body.append(steppe, el('div', 'board', name, percent, meter, row, halt), panel, told);
  const show = poster(win), run = loop(win, frame);

  /* `on`: which key or finger holds which string. `voices`: what sounds now. `sent`: up to when hooves and tones are ordered. */
  const on = new Map(), voices = [null, null];
  let now = Math.min(best('khuur'), SONGS.length - 1), state, playing = false, loud = true, main, sent, stamp = 0, age = 0, k, wide, high, sharp, foot, horizon, worded = 0, swing = 1, sway = 1, sparks = [], came;

  /* ---------- drawing ---------- */
  function put(name, x, y, flip) {
    const [sx, sy, w, h, left, top] = THINGS[name];
    if (!pictures.things) return;
    ctx.setTransform(flip ? -k : k, 0, 0, k, x * k, y * k);
    ctx.drawImage(pictures.things, sx, sy, w, h, left, top, w / 2, h / 2);
  }
  function behind(name, size, low, shift) {
    const picture = pictures[name], [w, h] = ART[name];
    if (!picture) return;
    ctx.setTransform(k, 0, 0, k, 0, 0);
    for (let x = mod(wide / 2 + shift, w * size) - w * size; x < wide; x += w * size) ctx.drawImage(picture, x, horizon + low - h * size, w * size + .5, h * size);
  }
  function bead(n, x, y, size = 1, alpha = 1) {
    if (!pictures.beads) return;
    const side = pictures.beads.width / 2;
    ctx.globalAlpha = alpha;
    ctx.setTransform(k * size, 0, 0, k * size, x * k, y * k);
    ctx.drawImage(pictures.beads, n * side, 0, side, side, -20, -20, 40, 40);
    ctx.globalAlpha = 1;
  }
  /* The ribbon behind a long note; it waves while it is held. */
  function ribbon(n, from, to, y, held, alpha) {
    if (to - from < 4) return;
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.globalAlpha = alpha;
    ctx.lineCap = 'round';
    ctx.beginPath();
    for (let x = from; ; x = Math.min(to, x + 8)) { ctx.lineTo(x, y + (held && !reduced.matches ? Math.sin(x * .07 + age * 13) * 3 : 0)); if (x >= to) break; }
    for (const [tone, thick] of [[TONES[n][1], 19], [held ? '#f0b545' : TONES[n][0], 13], ['#fdf6e4a0', 2]]) { ctx.strokeStyle = tone; ctx.lineWidth = thick; ctx.stroke(); }
    ctx.globalAlpha = 1;
  }
  function strings() {
    const top = high - NECK, at = t => HIT + (t - state.now) * SPEED[state.song];
    ctx.setTransform(k, 0, 0, k, 0, 0);
    if (pictures.neck) ctx.drawImage(pictures.neck, 0, 0, pictures.neck.width * Math.min(1, wide / 1400), pictures.neck.height, 0, top, Math.min(1400, wide), NECK);
    const seen = state.notes.filter(({t, long, hold, how}) => at(t + (hold ? long : 0)) > -30 && at(t) < wide + 30 && (how !== 'hit' || hold));
    for (const note of seen) if (note.hold) {
      const held = state.held[note.string] === note;
      if (note.how !== 'hit' || held) ribbon(note.string, Math.max(held ? HIT : -40, at(note.t)), at(note.t + note.long) - 16, top + STRINGS[note.string], held, note.how === 'missed' ? .35 : 1);
    }
    for (const {t, string: n, how} of seen) if (how !== 'hit') bead(n, at(t), top + STRINGS[n], 1, how ? .35 : 1);
    if (pictures.bow) ctx.setTransform(k, 0, 0, k, 0, 0), ctx.drawImage(pictures.bow, HIT - 33, top + 64 - 120 + sway * 20, 60, 240);
    for (const {n, clean, old} of sparks) {
      bead(n, HIT, top + STRINGS[n], 1 + old * .9, 1 - old);
      ctx.setTransform(k, 0, 0, k, HIT * k, (top + STRINGS[n]) * k);
      ctx.globalAlpha = 1 - old;
      ctx.strokeStyle = clean ? '#f6c452' : '#fdf6e4';
      ctx.lineWidth = clean ? 4 : 2.4;
      ctx.beginPath();
      for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 + .2, far = 22 + old * 18; ctx.moveTo(Math.cos(a) * far, Math.sin(a) * far); ctx.lineTo(Math.cos(a) * (far + 9), Math.sin(a) * (far + 9)); }
      ctx.stroke();
      ctx.globalAlpha = 1;
    }
  }
  function draw() {
    if (!state || !k) return;
    const calm = reduced.matches, light = LIGHT[state.song], middle = wide / 2;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.drawImage(backdrop, 0, 0);
    ['../cloud-1', '../cloud-3'].forEach((name, i) => {
      const picture = pictures[name], [w, h] = ART[name], size = [.34, .28][i];
      if (picture) { ctx.setTransform(k, 0, 0, k, 0, 0); ctx.drawImage(picture, mod(i * 390 + 40 + (calm ? 0 : age * 5), wide + w * size) - w * size, horizon - [118, 88][i], w * size, h * size); }
    });
    behind('../race/far', .5, 10, state.song * 300 - 120);
    behind('../race/hills', .38, 10, state.song * 260);
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.fillStyle = '#7fae4e';
    ctx.fillRect(0, horizon + 2, wide, high);
    if (pictures['../archery/field']) { const size = Math.max((high - horizon + 8) / 290, wide / 1000); ctx.drawImage(pictures['../archery/field'], 700 - middle / size, 0, wide / size, 300, 0, horizon - 8, wide, 300 * size); }
    put('ger', middle - 118, foot - 52);
    const beside = LISTENERS.map(([who, x, y, flip], i) => {
      const part = came[i], side = Math.sign(x), hop = calm || part > .98 ? 0 : Math.abs(Math.sin(age * 9 + i)) * 5;
      return [foot + y, () => { if (part > .01) put(who, middle + x * Math.min(1, wide / 560 + .1) + side * (1 - part) * (wide / 2 + 90), foot + y - hop, flip); }];
    });
    [...beside, [foot, () => put(`player-${Math.round(within(sway + 1, 0, 2) * 2)}`, middle, foot)]].sort((a, b) => a[0] - b[0]).forEach(([, paint]) => paint());
    if (light.land !== '#ffffff') {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalCompositeOperation = 'multiply';
      ctx.fillStyle = light.land;
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.globalCompositeOperation = 'source-over';
    }
    strings();
  }
  function fit() {
    const size = measure(steppe, canvas, WIDE, HIGH);
    if (!size) return;
    ({k, wide, high} = size);
    sharp = devicePixelRatio;
    foot = high - NECK - 26;
    horizon = foot - 92;
    if (!state) return;
    const light = LIGHT[state.song], [x, up, large] = light.sun;
    paintSky(backdrop, canvas, pictures, {...light, sun: [x, horizon - up, large]}, {k, wide, horizon, foot: horizon});
    draw();
  }

  /* ---------- a song ---------- */
  function prepare(n) {
    now = n;
    state = start(n);
    sparks = [];
    came = LISTENERS.map(() => 0);
    sent = state.now;
    name.textContent = SONGS[n].name;
    hud();
    fit();
  }
  function go() {
    playing = true;
    sent = state.now;
    pulls[0].focus({preventScroll: true});
    run(true);
  }
  function quiet(n, after) { voices[n]?.lift(after); voices[n] = null; }
  function halted() {
    playing = false;
    on.clear();
    [0, 1].forEach(n => { quiet(n); pulls[n].classList.remove('on'); });
    worded = 0;
    word.classList.remove('on');
    run(false);
  }
  function pause() {
    if (!playing) return;
    halted();
    [main] = show('A short rest', '', ['When you go on, the song starts again a little earlier.'], [['Go on', () => { resume(state); go(); }], ['Start again', () => { prepare(now); go(); }], ['Other song', choose]]);
  }
  /* Counted before the poster is there: who closes the window at once has played all the same. */
  function home() {
    halted();
    const {id} = SONGS[now], part = share(state), before = best('khuur-' + id), first = score('khuur-' + id, part), [title, picture, words] = verdict(now, part, state), medal = el('i', 'medal'), passed = part >= PASS;
    if (passed) score('khuur', now + 1);
    medal.style.setProperty('--n', picture);
    play(passed ? 'good' : 'pick');
    const again = ['Play it again', () => { prepare(now); go(); }], other = ['Other song', choose], next = ['Next song', () => { prepare(now + 1); go(); }], more = now < SONGS.length - 1 && best('khuur') > now;
    const line = `${part}% of the song, and ${state.longest} notes in a row. ${first ? 'Your best so far!' : `Your best: ${before}%.`}`;
    [main] = show(title, medal, [line, words, ...more || now === SONGS.length - 1 ? [] : [`With ${PASS}% the next song opens.`]], more ? passed ? [next, again, other] : [again, next, other] : [again, other]);
  }
  function choose() {
    const open = best('khuur'), rows = SONGS.map(({id, name, what}, i) => {
      const most = best('khuur-' + id);
      return make('button', {disabled: i > open, onclick: () => pick(i)}, el('b', '', name), el('span', '', what), el('span', 'record', i > open ? 'Not open yet' : most ? `Best ${most}%` : 'Not played yet'));
    });
    const pick = i => { rows.forEach((row, n) => row.setAttribute('aria-pressed', n === i)); prepare(i); };
    const list = el('div', 'races', ...rows), begin = sound => () => { loud = sound; go(); };
    list.role = 'group';
    list.ariaLabel = 'Songs';
    roam(list, 'button');
    const buttons = show('The morin khuur', list, ['Red notes belong to the thick string, blue ones to the thin string. Press F or J, or the two buttons, when a note lies under the bow.', 'Hold a note with a ribbon until the ribbon has passed.'], [['Play with sound', begin(true)], ['Play without', begin(false)]]);
    [main] = buttons;
    pick(Math.min(now, open));
    buttons.forEach(button => { button.disabled = true; });
    load().then(() => { buttons.forEach(button => { button.disabled = false; }); lead(win, buttons[0]); fit(); });
  }

  /* ---------- the bow ---------- */
  /* When something was pressed, in the time of the song: between two pictures too. */
  const when = e => state.now + within((e.timeStamp - stamp) / 1000, -.05, .05);
  function say(text) { worded = .8; pop(word, text); }
  function down(key, n, e) {
    if (!playing || on.has(key)) return;
    on.set(key, n);
    pulls[n].classList.add('on');
    const {type, note, clean, off, free} = press(state, n, when(e)) ?? {};
    if (type === 'hit') {
      quiet(n);
      if (loud) voices[n] = note.hold ? bow(note.pitch, .03) : bow(note.pitch, .018, Math.max(.16, note.long * .9));
      if (loud && !note.hold) voices[n] = null;
      swing = -swing;
      sparks.push({n, clean, old: 0});
      if (state.streak % 25 === 0) say(`${state.streak} in a row!`); else if (!clean) say(off < 0 ? 'A little early' : 'A little late');
    } else if (type === 'scratch' && loud) beat('scratch');
    if (type && !free) hud();
  }
  function up(key, e) {
    const n = on.get(key);
    if (n === undefined) return;
    on.delete(key);
    if ([...on.values()].includes(n)) return;
    pulls[n].classList.remove('on');
    if (playing) happens(lift(state, n, when(e)));
  }
  function happens(event) {
    if (!event) return;
    const {type, note} = event;
    if (type === 'held' || type === 'let') quiet(note.string);
    if (type === 'let') say('Hold it longer');
    if (type === 'over') return home();
    hud();
  }
  function frame(seconds) {
    age += seconds;
    stamp = performance.now();
    for (const event of step(state, seconds)) happens(event);
    if (!playing) return;
    if (loud) {
      const late = lag(), until = state.now + .12 + late;
      for (const [name, t] of beats(now, sent, until)) beat(name, t - state.now - late);
      sent = Math.max(sent, until);
    }
    const {mood, held, notes} = state, long = held.find(Boolean);
    /* One long stroke lasts as long as its note. */
    sway = long ? within(sway + swing * seconds * 1.9 / long.long, -1, 1) : sway + (swing - sway) * soft(seconds, 13);
    came = came.map((part, i) => part + within(+(mood > .16 + i * .1 - (part > .5) * .12) - part, -seconds * .5, seconds * .55));
    sparks = sparks.filter(spark => (spark.old += seconds / .32) < 1);
    if (worded > 0 && (worded -= seconds) <= 0) word.classList.remove('on');
    if (!notes.length) return;
    sharp === devicePixelRatio ? draw() : fit();       /* the page was zoomed, or lies on another screen now */
  }
  function hud() {
    const part = share(state);
    percent.replaceChildren(el('b', '', `${part}%`));
    fill.style.transform = `scaleX(${part / 100})`;
    meter.ariaValueNow = part;
    row.textContent = `${state.streak} in a row`;
  }

  /* ---------- what one presses ---------- */
  const KEYS = {KeyF: 0, KeyD: 0, ArrowLeft: 0, ArrowDown: 0, KeyJ: 1, KeyK: 1, ArrowRight: 1, ArrowUp: 1};
  const pressed = e => {
    const goes = e.type === 'keydown';
    if (goes && (e.ctrlKey || e.metaKey || e.altKey)) return;
    if (goes && !e.repeat && (e.code === 'KeyP' || e.key === 'Escape') && (playing || main?.textContent === 'Go on')) { playing ? pause() : main.click(); return e.preventDefault(); }
    const both = e.code === 'Space' && e.target !== halt;
    if (!playing && goes || !both && !(e.code in KEYS)) return;
    for (const n of both ? [0, 1] : [KEYS[e.code]]) goes ? e.repeat || down(e.code + n, n, e) : up(e.code + n, e);
    e.preventDefault();
  };
  win.el.addEventListener('keydown', pressed);
  win.el.addEventListener('keyup', pressed);
  /* In the picture itself: above the middle of the neck lies the thin string, below it the thick one. */
  steppe.onpointerdown = e => { if (e.button || !playing) return; steppe.setPointerCapture(e.pointerId); const {bottom, height} = steppe.getBoundingClientRect(); down(e.pointerId, +(e.clientY < bottom - height * NECK / 2 / high), e); };
  steppe.onlostpointercapture = e => up(e.pointerId, e);
  win.body.oncontextmenu = e => e.preventDefault();
  away(win, pause);

  const shown = win.onshow, stop = win.onclose, watch = new ResizeObserver(fit);
  win.onshow = seen => { shown(seen); if (!seen) pause(); else if (main && !playing) lead(win, main); };
  win.onclose = () => { [0, 1].forEach(n => quiet(n)); playing = false; stop(); watch.disconnect(); };
  watch.observe(steppe);
  choose();
}

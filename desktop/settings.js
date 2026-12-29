/* What Settings can change. Kept in this browser, so a reload finds it again. */

export const kept = key => { try { return localStorage.getItem(key); } catch { return null; } };
export const keep = (key, value) => { try { localStorage.setItem(key, value); } catch { /* storage is switched off */ } };

export const reduced = matchMedia('(prefers-reduced-motion: reduce)');
export const phone = matchMedia('(max-width: 767px)');
/* A finger opens with one tap, a mouse with a double click. */
export const taps = matchMedia('(pointer: coarse)');

let look = kept('xp_theme') ?? 'light';
export const settings = {
  /* light, dark, or by the clock: then clock.js calls `turn` */
  get look() { return look; },
  set look(name) {
    keep('xp_theme', look = name);
    name === 'clock' ? document.dispatchEvent(new Event('clock')) : this.turn(name === 'dark');
  },
  get dark() { return document.documentElement.dataset.theme === 'dark'; },
  turn(dark) {
    if (dark === this.dark) return;
    document.documentElement.dataset.theme = dark ? 'dark' : 'light';
    document.dispatchEvent(new Event('theme'));
  },
  sound: kept('xp_sound') === 'on',
  setSound(on) { this.sound = on; keep('xp_sound', on ? 'on' : 'off'); },
};

/* Sounds are made on the spot, in the manner of the system sounds of 2009: soft glass that swells instead of being struck, two or
   three notes close together, wide in the room and gone after half a second. The notes are our own, from the five of Mongolian
   song (D E F# A B); none is taken from Windows. [instrument, note in Hz (for a rush, a puff and a drop: from, to), start, length, loudness] */
const D3 = 146.8, A3 = 220, B3 = 246.9, D4 = 293.7, E4 = 329.6, FS4 = 370, A4 = 440, B4 = 493.9, D5 = 587.3, E5 = 659.3, FS5 = 740, A5 = 880, B5 = 987.8, D6 = 1174.7;
const SOUNDS = {
  welcome: [['pad', D3, 0, 3.4, .09], ['pad', A3, .1, 3.2, .07], ['pad', E4, .4, 2.8, .04], ['glass', A4, .1, 1.49, .13], ['glass', D5, .36, 1.49, .14], ['glass', B5, .66, 1.49, .1], ['glass', A5, 1.02, 1.61, .1], ['glass', FS5, 1.4, 2.3, .13], ['glass', D4, 1.4, 2.3, .12]],
  open: [['glass', FS5, 0, .85, .09], ['glass', B5, .07, .94, .07]], close: [['glass', B5, 0, .68, .07], ['glass', FS5, .07, .85, .08]],
  minimize: [['rush', [2400, 500], 0, .3, .5], ['glass', A4, .05, .59, .04]], restore: [['rush', [500, 2400], 0, .3, .5], ['glass', E5, .08, .59, .04]],
  error: [['wood', D3, 0, .5, .4], ['glass', B3, 0, 1.19, .22], ['glass', FS4, .03, 1.19, .14]],
  tip: [['glass', D6, 0, .68, .12], ['glass', A5, .09, 1.02, .13]],
  good: [['glass', D5, 0, 1.02, .15], ['glass', FS5, .08, 1.02, .13], ['glass', B5, .16, 1.36, .13]],
  bad: [['wood', E4, 0, .4, .2], ['glass', E4, 0, .85, .15], ['wood', B3, .15, .5, .22], ['glass', B3, .15, 1.19, .17]],
  pick: [['wood', A5, 0, .09, .16], ['rush', [3000, 1600], 0, .03, .25]],
  goat: [['bleat', 430, 0, .6, .7]],
  /* The race. A leap is hind, hind, fore, fore, and then the horse flies. `airag` is a bowl, two gulps and a ring, `tired` a snort.
     `home` and `win` set out alike, but `win` climbs on and ends in a neigh. */
  hoof: [['thud', 150, 0, .16, .088], ['thud', 160, .07, .16, .078], ['thud', 135, .155, .17, .1], ['thud', 142, .235, .17, .107]],
  canter: [['thud', 145, 0, .18, .06], ['thud', 125, .17, .2, .078], ['thud', 138, .33, .18, .06]],
  trip: [['thud', 105, 0, .3, .31], ['puff', [4400, 1100], .02, .45, .18], ['thud', 150, .14, .16, .11], ['thud', 125, .2, .2, .18], ['thud', 140, .37, .18, .13]],
  splash: [['puff', [5300, 1500], 0, .3, .2], ['drop', [240, 1200], .03, .24, .13], ['puff', [6600, 1800], .17, .3, .13], ['drop', [330, 1500], .2, .2, .1], ['rush', [900, 2200], .1, .7, .15], ...[[.36, 720], [.43, 1150], [.47, 880], [.55, 1400], [.61, 990]].map(([at, note]) => ['drop', [note, note * 2], at, .08, .04])],
  airag: [['wood', D5, 0, .25, .1], ...[[.07, 270], [.24, 310]].flatMap(([at, note]) => [['drop', [note, note * 3.4], at, .2, .17], ['drop', [note * 1.2, note * 4.5], at + .05, .2, .09], ['puff', [900, 350], at + .04, .16, .12]]), ['glass', A5, .42, .85, .08], ['glass', D6, .49, .9, .06]],
  khadag: [...[0, .1, .19, .27, .36].map((at, i) => ['rush', [1100 + i * 250, 2400 + i * 300], at, .17, .3]), ['glass', FS5, .05, .5, .07], ['glass', A5, .13, .5, .07], ['glass', B5, .21, .6, .07], ['glass', D6, .29, 1, .08]],
  tired: [['rush', [500, 250], 0, .7, 1.3], ...[[0, .11], [.038, .2], [.078, .27], [.121, .27], [.167, .22], [.217, .16], [.271, .11]].map(([at, loud], i) => ['puff', [2000 - i * 150, 900], at, .07, loud])],
  chu: [['thud', 95, 0, .45, .34], ['wood', D4, 0, .2, .12], ['khuur', [[D4, 0], [A4, .07, .03]], 0, .38, .07], ['thud', 125, .17, .25, .17]],
  /* The archery. `bend` is horn and wood that give way, `loose` the string, `strike` the leather that rolls, `uukhai` the judges: two voices on
     one long vowel, a breath, and the call that falls from above. */
  bend: [['puff', [500, 1300], 0, .9, .09], ...[0, .16, .3, .42, .52].map((at, i) => ['wood', 185 + i * 16, at, .07, .12])],
  loose: [['thud', 210, 0, .2, .2], ['wood', A3, 0, .3, .16], ['wood', A4, .012, .18, .07], ['rush', [3200, 1100], .02, .4, .22]],
  strike: [['thud', 190, 0, .18, .28], ['wood', D4, 0, .12, .2], ...[[.07, E4], [.15, B3], [.21, D4], [.32, A3], [.47, B3]].map(([at, note], i) => ['wood', note, at, .1, .12 - i * .018])],
  grass: [['thud', 130, 0, .16, .12], ['puff', [3000, 900], .02, .35, .12]],
  uukhai: [A3, D4].flatMap((note, i) => [['khuur', [[note, 0], [note * 1.12, .5, .12]], 0, .85, .05, [5, 24, .2]], ['khuur', [[note * 1.5, 0], [note, .12, .12]], 1, .75, .06, [5, 30, .15]], ['puff', [2600, 1500], .9, .14, .1 - i * .04]]),
  /* The building of a ger: wood on wood, a cloth that falls into place, and what did not hold. */
  knock: [['thud', 170, 0, .14, .2], ['wood', D4, 0, .16, .22], ['wood', A4, .05, .1, .1]],
  cloth: [['puff', [900, 2600], 0, .3, .13], ['puff', [2200, 700], .2, .4, .12], ['thud', 120, .3, .18, .1]],
  topple: [['wood', B3, 0, .14, .2], ['wood', A3, .09, .14, .18], ['wood', D4, .16, .1, .12], ['wood', D3, .25, .2, .16], ['thud', 105, .28, .25, .22]],
  home: [['khuur', [[A3, 0], [D4, .23], [E4, .345], [A4, .46], [FS4, .69], [E4, .805], [D4, .92]], 0, 1.5, .065], ['pad', D3, .8, 1.3, .04], ['pad', A3, .85, 1.3, .03]],
  /* What goes along with the morin khuur in its own game: the count, two hooves, a low tone, and a bow that finds no note. */
  tick: [['wood', A4, 0, .12, .2], ['wood', D5, 0, .06, .08]], tread: [['thud', 120, 0, .24, .2]], step: [['thud', 150, 0, .15, .1]],
  drone: [['pad', D3, 0, 2, .05], ['pad', A3, .03, 1.9, .035]], scratch: [['rush', [1500, 900], 0, .14, .5], ['wood', B3, 0, .06, .1]],
  win: [['khuur', [[A3, 0], [D4, .23], [E4, .345], [A4, .46], [FS4, .69], [A4, .805], [B4, .92], [D5, 1.15]], 0, 1.52, .06], ['khuur', [[D5, 0], [D6, .02, .05], [A4, .4, .3]], 1.52, .85, .045, [7, 160, .07]], ...[0, .46, .92, 1.15].map(at => ['thud', 110, at, .3, .127]), ['pad', D3, .9, 1.8, .05], ['pad', A3, .95, 1.7, .035]],
};
let audio, out, hiss;
function tuneUp() {
  audio = new AudioContext();
  const long = audio.sampleRate * .9, room = audio.createBuffer(2, long, audio.sampleRate), echo = audio.createConvolver(), wet = audio.createGain();
  for (const side of [0, 1]) {
    const air = room.getChannelData(side);
    for (let i = 0; i < long; i++) air[i] = (Math.random() * 2 - 1) * (1 - i / long) ** 3;
  }
  hiss = room;
  echo.buffer = room;
  wet.gain.value = .3;
  out = audio.createGain();
  out.connect(audio.destination);
  out.connect(echo).connect(wet).connect(audio.destination);
}
/* One voice that swells for `rise` seconds and has died away after `length`; `side` from -1, left, to 1, right. */
function voice(source, t, length, loud, rise, side = 0) {
  const level = new GainNode(audio, {gain: 0});         /* closed until then: noise may begin a fraction of a sample early, and would click */
  level.gain.setValueAtTime(.0001, t);
  level.gain.exponentialRampToValueAtTime(loud, t + rise);
  level.gain.exponentialRampToValueAtTime(.0001, t + length);
  source.connect(level).connect(new StereoPannerNode(audio, {pan: side})).connect(out);
}
const slide = (pitch, [from, to], t, length) => { pitch.setValueAtTime(from, t); pitch.exponentialRampToValueAtTime(to, t + length); };
function tone(type, note, t, length, loud, rise, side) {
  const [frequency, to] = [note].flat(), sound = new OscillatorNode(audio, {type, frequency});
  if (to) slide(sound.frequency, note, t, length);
  voice(sound, t, length, loud, rise, side);
  sound.start(t);
  sound.stop(t + length);
}
/* The same note a little apart in pitch and time at both ears: that is what makes a sound wide. */
const wide = (type, note, t, length, loud, rise) => [-1, 1].forEach(side => tone(type, note * (1 + side * .0015), t + (side + 1) * .007, length, loud, rise, side * .9));
function air(source, way, t, length, loud, rise, Q) {
  const band = new BiquadFilterNode(audio, {type: 'bandpass', Q, frequency: way[0]});
  slide(band.frequency, way, t, length);
  voice(source.connect(band), t, length, loud, rise);
  source.start(t);
  source.stop(t + length);
}
/* A stroke of the bow of the morin khuur: two strings a little apart, a body that sings through its nose, and a hand that sways on the
   string: how often a second, how far in cents, and after what time. */
function stroke(note, t, loud, [often, far, after] = [5.4, 14, .25], swell = .07) {
  const level = new GainNode(audio, {gain: 0}), body = new BiquadFilterNode(audio, {type: 'lowpass', frequency: 1500}), nose = new BiquadFilterNode(audio, {type: 'peaking', frequency: 850, gain: 9, Q: 1.4});
  const strings = [-4, 4].map(detune => new OscillatorNode(audio, {type: 'sawtooth', frequency: note, detune})), hand = new OscillatorNode(audio, {frequency: often}), sway = new GainNode(audio, {gain: 0});
  strings.forEach(string => { string.connect(nose); sway.connect(string.detune); });
  hand.connect(sway);
  nose.connect(body).connect(level).connect(out);
  level.gain.setTargetAtTime(loud, t, swell);
  sway.gain.setTargetAtTime(far, t + after, after * .8);
  [...strings, hand].forEach(source => source.start(t));
  return {
    level: level.gain,
    to(next, t = audio.currentTime, glide = .04) { strings.forEach(string => string.frequency.setTargetAtTime(next, t, glide)); },
    lift(t = audio.currentTime) { level.gain.setTargetAtTime(0, t, .09); [...strings, hand].forEach(source => source.stop(t + .8)); },
  };
}
const INSTRUMENTS = {
  glass(note, t, length, loud) { [[1, 1, 1], [2, .07, .6], [3, .035, .4]].forEach(([times, part, lasts]) => wide('sine', note * times, t, length * lasts, loud * part, .045)); },
  wood(note, t, length, loud) { tone('sine', note, t, length, loud, .004); tone('sine', note * 3.9, t, length * .25, loud * .15, .003); },
  pad(note, t, length, loud) { wide('triangle', note, t, length, loud, length * .35); },
  rush(way, t, length, loud) { air(new AudioBufferSourceNode(audio, {buffer: hiss}), way, t, length, loud, length * .35, 1.2); },
  bleat(note, t, length, loud) {
    const throat = new OscillatorNode(audio, {type: 'sawtooth', frequency: note}), shake = new OscillatorNode(audio, {frequency: 13}), depth = new GainNode(audio, {gain: note * .07});
    shake.connect(depth).connect(throat.frequency);
    shake.start(t);
    shake.stop(t + length);
    air(throat, [900, 1500], t, length, loud, .05, 2);
  },
  /* The hiss, played so slowly that it turns to earth, or to breath; `way` is how high it still reaches. It begins anywhere, so no two are the same. */
  puff(way, t, length, loud) {
    const earth = new AudioBufferSourceNode(audio, {buffer: hiss});
    slide(earth.playbackRate, way.map(top => top * 2 / audio.sampleRate), t, length);
    voice(earth, t, length, loud, .014);
    earth.start(t, Math.random() * .1);
    earth.stop(t + length);
  },
  /* A hoof on grass: a blow whose pitch falls, and earth. Two voices, because a level that two sources share goes on working long after both have ended. */
  thud(note, t, length, loud) {
    const luck = .94 + Math.random() * .12;
    tone('sine', [note * luck, note * .4], t, length, loud * luck, .016);
    INSTRUMENTS.puff([560, 160], t, length, loud * luck * .7);
  },
  /* A gulp, or a drop of water: the pitch climbs while the bubble closes. */
  drop(way, t, length, loud) { tone('sine', way, t, length, loud, length * .4); },
  /* [note, when, glide]: the bow turns for every note, but not where one glides. */
  khuur([[first], ...way], t, length, loud, hand) {
    const {level, to, lift} = stroke(first, t, loud, hand);
    for (const [note, when, glide] of way) {
      if (!glide) { level.setTargetAtTime(loud * .35, t + when - .035, .012); level.setTargetAtTime(loud, t + when, .02); }
      to(note, t + when, glide ?? .012);
    }
    lift(t + length);
  },
};

/* The bow of the morin khuur: it sounds until it is lifted. Whoever takes it wants to hear it, so it does not ask whether sound is on.
   `swell`: how fast the string answers; `long`: after so many seconds it is lifted by itself. */
export function bow(note, swell, long) {
  if (!audio) tuneUp();
  audio.resume();
  const sound = stroke(note, audio.currentTime, .09, undefined, swell);
  if (long) sound.lift(audio.currentTime + long);
  return sound;
}
/* A sound of the game of the morin khuur, `after` so many seconds from now; that game has its own way to be silent. The loudspeaker is
   late by `lag()` seconds, more so without a wire. */
export function beat(name, after = 0) {
  if (!audio) tuneUp();
  audio.resume();
  perform(name, audio.currentTime + Math.max(0, after));
}
export const lag = () => audio?.outputLatency || 0;
const perform = (name, t) => { for (const [instrument, note, start, ...how] of SOUNDS[name]) INSTRUMENTS[instrument](note, t + start, ...how); };

export function play(name) {
  if (!settings.sound || navigator.userActivation?.hasBeenActive === false) return;      /* browsers keep a page silent until it is touched */
  if (!audio) tuneUp();
  audio.resume();
  perform(name, audio.currentTime + .01);
}

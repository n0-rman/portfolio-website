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
   song (D E F# A B); none is taken from Windows. [instrument, note in Hz (for a rush: from, to), start, length, loudness] */
const D3 = 146.8, A3 = 220, B3 = 246.9, D4 = 293.7, E4 = 329.6, FS4 = 370, A4 = 440, D5 = 587.3, E5 = 659.3, FS5 = 740, A5 = 880, B5 = 987.8, D6 = 1174.7;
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
  const level = audio.createGain();
  level.gain.setValueAtTime(.0001, t);
  level.gain.exponentialRampToValueAtTime(loud, t + rise);
  level.gain.exponentialRampToValueAtTime(.0001, t + length);
  source.connect(level).connect(new StereoPannerNode(audio, {pan: side})).connect(out);
}
function tone(type, frequency, t, length, loud, rise, side) {
  const sound = new OscillatorNode(audio, {type, frequency});
  voice(sound, t, length, loud, rise, side);
  sound.start(t);
  sound.stop(t + length);
}
/* The same note a little apart in pitch and time at both ears: that is what makes a sound wide. */
const wide = (type, note, t, length, loud, rise) => [-1, 1].forEach(side => tone(type, note * (1 + side * .0015), t + (side + 1) * .007, length, loud, rise, side * .9));
function air(source, [from, to], t, length, loud, rise, Q) {
  const band = new BiquadFilterNode(audio, {type: 'bandpass', Q, frequency: from});
  band.frequency.setValueAtTime(from, t);
  band.frequency.exponentialRampToValueAtTime(to, t + length);
  voice(source.connect(band), t, length, loud, rise);
  source.start(t);
  source.stop(t + length);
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
};

/* The bow of the morin khuur: it sounds until it is lifted. Whoever takes it wants to hear it, so it does not ask whether sound is on. */
export function bow(note) {
  if (!audio) tuneUp();
  audio.resume();
  const now = audio.currentTime, level = new GainNode(audio, {gain: 0}), body = new BiquadFilterNode(audio, {type: 'lowpass', frequency: 1500}), nose = new BiquadFilterNode(audio, {type: 'peaking', frequency: 850, gain: 9, Q: 1.4});
  const strings = [-4, 4].map(detune => new OscillatorNode(audio, {type: 'sawtooth', frequency: note, detune})), hand = new OscillatorNode(audio, {frequency: 5.4}), sway = new GainNode(audio, {gain: 0});
  strings.forEach(string => { string.connect(nose); sway.connect(string.detune); });
  hand.connect(sway);
  nose.connect(body).connect(level).connect(out);
  level.gain.setTargetAtTime(.09, now, .07);
  sway.gain.setTargetAtTime(14, now + .25, .2);
  [...strings, hand].forEach(source => source.start(now));
  return {
    to(next) { strings.forEach(string => string.frequency.setTargetAtTime(next, audio.currentTime, .04)); },
    lift() { level.gain.setTargetAtTime(0, audio.currentTime, .09); [...strings, hand].forEach(source => source.stop(audio.currentTime + .8)); },
  };
}

export function play(name) {
  if (!settings.sound || navigator.userActivation?.hasBeenActive === false) return;      /* browsers keep a page silent until it is touched */
  if (!audio) tuneUp();
  audio.resume();
  for (const [instrument, note, start, length, loud] of SOUNDS[name]) INSTRUMENTS[instrument](note, audio.currentTime + .01 + start, length, loud);
}

/* What Settings can change. Kept in this browser, so a reload finds it again. */

const kept = key => { try { return localStorage.getItem(key); } catch { return null; } };
const keep = (key, value) => { try { localStorage.setItem(key, value); } catch { /* storage is switched off */ } };

export const reduced = matchMedia('(prefers-reduced-motion: reduce)');
export const phone = matchMedia('(max-width: 767px)');
/* A finger opens with one tap, a mouse with a double click. */
export const taps = matchMedia('(pointer: coarse)');

export const settings = {
  get dark() { return document.documentElement.dataset.theme === 'dark'; },
  set dark(on) { keep('xp_theme', document.documentElement.dataset.theme = on ? 'dark' : 'light'); },
  sound: kept('xp_sound') === 'on',
  setSound(on) { this.sound = on; keep('xp_sound', on ? 'on' : 'off'); },
};

/* Sounds are made on the spot, with what the system sounds of 2001 were made of: a struck bell, a piano, a soft pad, a rush of
   air and a room around them. The notes are our own, from the five of Mongolian song (D E F# A B); none is taken from Windows.
   [instrument, note in Hz (for a rush: from, to), start, length, loudness] */
const D3 = 146.8, A3 = 220, B3 = 246.9, D4 = 293.7, E4 = 329.6, FS4 = 370, A4 = 440, D5 = 587.3, FS5 = 740, A5 = 880, B5 = 987.8, D6 = 1174.7;
const SOUNDS = {
  welcome: [['pad', D3, 0, 3.2, .1], ['pad', A3, .1, 3, .08], ['pad', FS4, .3, 2.8, .05], ['bell', A4, .1, 1.6, .14], ['bell', D5, .34, 1.6, .15], ['bell', B5, .62, 1.6, .13], ['bell', A5, .98, 1.6, .12], ['bell', FS5, 1.34, 2.4, .15], ['piano', D4, 1.34, 2.4, .13]],
  open: [['rush', [500, 1900], 0, .16, .4], ['bell', A5, .08, .5, .08]], close: [['rush', [1700, 450], 0, .16, .4], ['bell', D5, .07, .5, .08]],
  minimize: [['rush', [2600, 420], 0, .24, .8]], restore: [['rush', [420, 2600], 0, .24, .8]],
  error: [['piano', D3, 0, 1.3, .2], ['piano', A3, 0, 1.2, .12], ['piano', B3, 0, 1.1, .11], ['piano', E4, .01, 1, .07]],
  tip: [['bell', B5, 0, .45, .14], ['bell', D6, .09, .7, .13]],
  good: [['piano', D5, 0, .9, .16], ['piano', FS5, .09, .9, .15], ['bell', A5, .18, 1.2, .14]],
  bad: [['piano', E4, 0, .8, .2], ['piano', B3, .16, 1.1, .2]],
  pick: [['rush', [3200, 1800], 0, .035, .3]],
};
let audio, out, hiss;
function tuneUp() {
  audio = new AudioContext();
  const long = audio.sampleRate * 1.5, room = audio.createBuffer(2, long, audio.sampleRate), echo = audio.createConvolver(), wet = audio.createGain();
  for (const side of [0, 1]) {
    const air = room.getChannelData(side);
    for (let i = 0; i < long; i++) air[i] = (Math.random() * 2 - 1) * (1 - i / long) ** 4;
  }
  hiss = room;
  echo.buffer = room;
  wet.gain.value = .35;
  out = audio.createGain();
  out.connect(audio.destination);
  out.connect(echo).connect(wet).connect(audio.destination);
}
/* One voice that swells for `rise` seconds and has died away after `length`. */
function voice(source, t, length, loud, rise = .004) {
  const level = audio.createGain();
  level.gain.setValueAtTime(.0001, t);
  level.gain.exponentialRampToValueAtTime(loud, t + rise);
  level.gain.exponentialRampToValueAtTime(.0001, t + length);
  source.connect(level).connect(out);
}
function tone(type, frequency, t, length, loud, rise) {
  const sound = new OscillatorNode(audio, {type, frequency});
  voice(sound, t, length, loud, rise);
  sound.start(t);
  sound.stop(t + length);
}
const struck = overtones => (note, t, length, loud) => overtones.forEach(([times, part, lasts]) => tone('sine', note * times, t, length * lasts, loud * part));
/* Overtones as [times the note, loudness, how much of the length it lasts]. */
const INSTRUMENTS = {
  bell: struck([[1, 1, 1], [2, .34, .6], [3.01, .2, .4], [5.43, .08, .2]]),
  piano: struck([[1, 1, 1], [2.002, .5, .7], [3.006, .26, .5], [4.013, .13, .35], [5.02, .07, .25]]),
  pad(note, t, length, loud) { for (const off of [.997, 1.003]) tone('triangle', note * off, t, length, loud, length * .3); },
  rush([from, to], t, length, loud) {
    const wind = new AudioBufferSourceNode(audio, {buffer: hiss}), band = new BiquadFilterNode(audio, {type: 'bandpass', Q: 1.4, frequency: from});
    band.frequency.setValueAtTime(from, t);
    band.frequency.exponentialRampToValueAtTime(to, t + length);
    voice(wind.connect(band), t, length, loud, length * .3);
    wind.start(t, 0, length);
  },
};

export function play(name) {
  if (!settings.sound || navigator.userActivation?.hasBeenActive === false) return;      /* browsers keep a page silent until it is touched */
  if (!audio) tuneUp();
  audio.resume();
  for (const [instrument, note, start, length, loud] of SOUNDS[name]) INSTRUMENTS[instrument](note, audio.currentTime + .01 + start, length, loud);
}

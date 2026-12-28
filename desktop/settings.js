/* What Settings can change. Kept in this browser, so a reload finds it again. */

const kept = key => { try { return localStorage.getItem(key); } catch { return null; } };
const keep = (key, value) => { try { localStorage.setItem(key, value); } catch { /* storage is switched off */ } };

export const reduced = matchMedia('(prefers-reduced-motion: reduce)');
export const phone = matchMedia('(max-width: 767px)');
/* A finger opens with one tap, a mouse with a double click. */
export const taps = matchMedia('(pointer: coarse)');

export const settings = {
  get dark() { return document.documentElement.dataset.theme === 'dark'; },
  set dark(on) { keep('xp_theme', document.documentElement.dataset.theme = on ? 'dark' : 'light'); dispatchEvent(new Event('settings')); },
  sound: kept('xp_sound') === 'on',
  setSound(on) { this.sound = on; keep('xp_sound', on ? 'on' : 'off'); dispatchEvent(new Event('settings')); },
};

/* Sounds are made on the spot: [frequency, start, length] in Hz and seconds. */
const SOUNDS = {
  open: [[523, 0, .09], [784, .07, .14]], close: [[784, 0, .09], [523, .07, .14]], minimize: [[440, 0, .1]],
  error: [[196, 0, .16], [147, .13, .34]], tip: [[988, 0, .07], [1319, .08, .16]], good: [[659, 0, .1], [831, .09, .1], [988, .18, .22]],
  bad: [[247, 0, .14], [208, .13, .26]], pick: [[620, 0, .04]],
};
let audio;
export function note(frequency, start = 0, length = .15, loud = .07) {
  if (!settings.sound) return;
  audio ??= new AudioContext();
  audio.resume();
  const t = audio.currentTime + start, tone = audio.createOscillator(), level = audio.createGain();
  tone.type = 'triangle';
  tone.frequency.value = frequency;
  level.gain.setValueAtTime(loud, t);
  level.gain.exponentialRampToValueAtTime(.0001, t + length);
  tone.connect(level).connect(audio.destination);
  tone.start(t);
  tone.stop(t + length);
}
export const play = name => SOUNDS[name].forEach(tone => note(...tone));

/* The four songs, each in the gait of a horse. All are our own, from the five notes of Mongolian song (D E F# A B); none is a known tune.
   A letter is a note, the number behind it how many units it lasts; `A,` lies an octave lower, `a` an octave higher, z is a rest and
   [DA] both strings at once. A bar ends with |. */
const PITCH = {'A,': 220, 'B,': 246.9, D: 293.7, E: 329.6, F: 370, A: 440, B: 493.9, d: 587.3, e: 659.3};

export const SONGS = [
  {id: 'walk', name: 'Walk', what: 'Slow, with long strokes', unit: 60 / 76 / 2, bar: 8, steps: [0, 2, 4, 6], form: 'ABCD', parts: {
    A: 'D4 A4 | B2 A2 F4 | E4 A,4 | D8', B: 'D4 A4 | B2 d2 A4 | F2 E2 B,2 E2 | D8',
    C: 'A4 d4 | e2 d2 B4 | A2 B2 F2 A2 | E8', D: 'F4 A4 | d4 B4 | A2 F2 E2 A,2 | D8'}},
  {id: 'amble', name: 'Amble', what: 'It rocks a little', unit: 60 / 100 / 2, bar: 8, steps: [0, 1.4, 4, 5.4], form: 'ABCDB', parts: {
    A: 'D2 F2 A3 B1 | A2 F2 E4 | D2 E2 F3 A1 | E2 D2 B,4', B: 'D2 F2 A3 B1 | d2 B2 A4 | F2 A2 E3 F1 | E2 B,2 D4',
    C: 'd3 B1 A2 B2 | d2 e2 d4 | B3 A1 F2 A2 | B2 A2 E4', D: 'A3 B1 d2 A2 | F2 E2 A4 | F1 A1 F1 E1 D2 B,2 | A,2 B,2 D4'}},
  {id: 'trot', name: 'Trot', what: 'Quick and even', unit: 60 / 116 / 2, bar: 8, steps: [0, 2, 4, 6], form: 'ABCADB', parts: {
    A: 'D1 D1 A2 F1 F1 A2 | B1 A1 F1 A1 E4 | D1 D1 A2 B1 B1 d2 | B1 A1 F1 E1 D4', B: 'D1 D1 A2 F1 F1 A2 | d1 B1 A1 F1 E4 | F1 A1 B1 d1 A1 F1 E1 D1 | B,2 E2 D4',
    C: 'd2 d1 B1 A2 B1 d1 | e2 d1 B1 A4 | B2 B1 A1 F2 A1 B1 | A1 F1 E1 F1 A,4', D: 'd1 d1 e2 d1 B1 A2 | B1 B1 d2 B1 A1 F2 | A1 A1 B2 A1 F1 E2 | F1 E1 B,2 D4'}},
  {id: 'gallop', name: 'Gallop', what: 'Fast, and sometimes both strings', unit: .2, bar: 6, steps: [0, 1, 2, 3, 4, 5], form: 'ABCBDECBEF', parts: {
    A: 'D2 D1 A2 A1 | B2 A1 F2 E1 | D2 D1 A2 B1 | d3 A3', B: 'D2 D1 A2 A1 | B2 d1 B2 A1 | F1 A1 F1 E2 B,1 | D6',
    C: 'd1 d1 d1 B2 A1 | B1 B1 B1 A2 F1 | A1 A1 A1 F2 E1 | [DA]6', D: 'e2 d1 B2 d1 | A2 B1 F2 A1 | E1 F1 A1 B1 A1 F1 | [EB]3 [A,A]3',
    E: '[Dd]3 B3 | [DA]3 F3 | A1 B1 d1 e1 d1 B1 | A3 [DA]3', F: 'd1 d1 d1 A2 A1 | B1 B1 B1 F2 F1 | E1 F1 A1 B1 d1 e1 | [Dd]6'}},
];

/* So long before the first note begins the count. */
export const COUNT = 3.4;
/* From this length on a note has to be held, in seconds. */
const LONG = .95;

/* The notes of a song in the order in which they sound: {t, long, pitch, string, hold}, in seconds. String 0 is the thick one, for all
   that is lower than A; string 1 the thin one. */
export function read({unit, bar, form, parts}) {
  const notes = [];
  let at = 0;
  for (const part of form) for (const line of parts[part].split('|')) {
    const begins = at;
    for (const [, both, one, units] of line.matchAll(/(?:\[([^\]]+)\]|([a-zA-Z],?))(\d+)/g)) {
      const long = units * unit;
      if (one !== 'z') for (const name of both ? both.match(/[a-zA-Z],?/g) : [one]) notes.push({t: at * unit, long, pitch: PITCH[name], string: +(PITCH[name] >= PITCH.A), hold: long >= LONG});
      at += +units;
    }
    if (at - begins !== bar) throw Error(`a bar of ${at - begins} units: ${line}`);
  }
  return {notes, ends: at * unit};
}

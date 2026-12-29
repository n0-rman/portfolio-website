/* The rules of the morin khuur: which stroke belongs to which note, and what it is worth. Pure: no page, no clock. Times in seconds from
   the first note of the song. */
import {COUNT, SONGS, read} from './songs.js';

/* So far from its time a note is still played cleanly, or played at all. */
export const CLEAN = .065, NEAR = .14, PASS = 60, FULL = 90;
/* A long note is held when the bow lifts no earlier than this before its end. */
const LET = .3;

export function start(n) {
  const {notes, ends} = read(SONGS[n]);
  /* `worth`: what the whole song can bring. `now` runs from the count to the last note. */
  return {song: n, notes: notes.map(note => ({...note, how: ''})), ends, worth: notes.reduce((sum, {hold}) => sum + (hold ? 4 : 2), 0), now: -COUNT, points: 0, streak: 0, longest: 0, mood: .2, held: [null, null], tally: {clean: 0, near: 0, missed: 0, early: 0, late: 0, scratch: 0, let: 0}, over: false};
}

export const share = ({points, worth}) => Math.round(points / worth * 100);
const feel = (state, by) => { state.mood = Math.max(0, Math.min(1, state.mood + by)); };
function lose(state) { state.streak = 0; feel(state, -.07); }

/* The bow touches a string: {type: 'hit', note, clean, off} or {type: 'scratch'}. */
export function press(state, string, at = state.now) {
  if (state.over) return;
  const note = state.notes.find(({t, string: on, how}) => !how && on === string && Math.abs(at - t) <= NEAR), {tally} = state;
  if (!note) {
    if (at < -.5) return {type: 'scratch', free: true};          /* before the song everybody may try the strings */
    tally.scratch++;
    state.points = Math.max(0, state.points - 1);
    lose(state);
    return {type: 'scratch'};
  }
  lift(state, string, at);                                      /* the next note takes over from a long one */
  const off = at - note.t, clean = Math.abs(off) <= CLEAN;
  note.how = 'hit';
  state.points += clean ? 2 : 1;
  state.streak++;
  state.longest = Math.max(state.longest, state.streak);
  tally[clean ? 'clean' : 'near']++;
  if (!clean) tally[off < 0 ? 'early' : 'late']++;
  feel(state, clean ? .035 : .02);
  if (note.hold) state.held[string] = note;
  return {type: 'hit', note, clean, off};
}

/* The bow leaves the string: {type: 'held'} or {type: 'let'}, too early; nothing if no long note was held. */
export function lift(state, string, at = state.now) {
  const note = state.held[string];
  if (!note) return;
  state.held[string] = null;
  if (at < note.t + note.long - LET) { state.tally.let++; return {type: 'let', note}; }
  state.points += 2;
  return {type: 'held', note};
}

/* Time goes on. Returns what happened by itself: {type: 'miss', note}, {type: 'held', note} and {type: 'over'}. */
export function step(state, seconds) {
  const events = [];
  if (state.over) return events;
  state.now += seconds;
  for (const note of state.notes) if (!note.how && state.now > note.t + NEAR) {
    note.how = 'missed';
    state.tally.missed++;
    lose(state);
    events.push({type: 'miss', note});
  }
  state.held.forEach((note, string) => { if (note && state.now >= note.t + note.long) events.push(lift(state, string)); });
  if (state.now >= state.ends + .8) { state.over = true; events.push({type: 'over'}); }
  return events;
}

/* After a rest one hears a little of what came before. What was played stays played. */
export function resume(state) {
  state.held = [null, null];
  if (state.now > -COUNT) state.now = Math.max(-COUNT, state.now - 1.6);
}

/* What goes on beside the melody between two times: [name, when]. The count, the hooves of the horse, a low tone under every second bar. */
export function beats(n, from, to) {
  const {unit, bar, steps} = SONGS[n], {ends} = song(n), all = [], long = unit * bar, add = (name, t) => { if (t >= from && t < to) all.push([name, t]); };
  const beat = bar === 6 ? unit * 3 : unit * 2;
  for (let i = 4; i > 0; i--) add('tick', -i * beat);
  for (let i = Math.max(0, Math.floor(from / long)); i * long < Math.min(to, ends - .01); i++) {
    for (const at of steps) add(at ? 'step' : 'tread', i * long + at * unit);
    if (i % 2 === 0) add('drone', i * long);
  }
  return all;
}
const known = [];
const song = n => known[n] ??= read(SONGS[n]);

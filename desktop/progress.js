/* What a visitor has reached. Kept in this browser only. */
import {keep, kept} from './settings.js';

let all = {best: {}, found: []};
try { all = {...all, ...JSON.parse(kept('xp_progress'))}; } catch { /* nothing kept, or nothing useful */ }

export const best = game => all.best[game] ?? 0;
/* Says whether it is a new best score. */
export function score(game, points) {
  if (points <= best(game)) return false;
  all.best[game] = points;
  save();
  return true;
}

/* The same for a time in seconds, where less is better. */
export function faster(game, seconds) {
  if (best(game) && seconds >= best(game)) return false;
  all.best[game] = seconds;
  save();
  return true;
}

/* What is hidden in My Ger, and what Steppe Explorer holds, once it is found. */
export const found = thing => all.found.includes(thing);
export function discover(thing) {
  if (found(thing)) return;
  all.found.push(thing);
  save();
}
/* A game that begins again forgets what it had found: every name that starts like this. */
export function forget(start) {
  all.found = all.found.filter(thing => !thing.startsWith(start));
  save();
}
function save() {
  keep('xp_progress', JSON.stringify(all));
  document.dispatchEvent(new Event('progress'));
}

/* What a visitor has reached. Kept in this browser only. */
import {keep, kept} from './settings.js';

let all = {best: {}};
try { all = {...all, ...JSON.parse(kept('xp_progress'))}; } catch { /* nothing kept, or nothing useful */ }

export const best = game => all.best[game] ?? 0;
/* Says whether it is a new best score. */
export function score(game, points) {
  if (points <= best(game)) return false;
  all.best[game] = points;
  keep('xp_progress', JSON.stringify(all));
  document.dispatchEvent(new Event('progress'));
  return true;
}

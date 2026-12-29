/* Build a Ger, the rules. A ger is a ring of twelve parts, counted clockwise as seen from the crown; part 0 is the door, which looks to the
   south. Every piece is a bow that covers some of them. No page and no clock; view.js draws it. */

export const RING = 12;
/* wall: length, left end and right end: 'door' is the plain post that stands at the door, the others are the ribbon it is tied with.
   poles, felt: lengths. lean: how far the crown may tip. band: length and pattern. `few`: pieces that a ger of this size needs. */
export const LEVELS = [
  {id: 'three', name: 'Three walls', what: 'for the summer', walls: [[4, 'red', 'door'], [4, 'door', 'blue'], [3, 'blue', 'red']], poles: [3, 3, 3, 3], lean: 2.8, felt: [5, 6], band: [[2, 'hammer'], [3, 'horns'], [2, 'hammer']], few: 19},
  {id: 'four', name: 'Four walls', what: 'for a young family', walls: [[3, 'red', 'blue'], [2, 'gold', 'door'], [3, 'door', 'red'], [3, 'blue', 'gold']], poles: [2, 3, 2, 3, 2], lean: 2.8, felt: [4, 3, 4], band: [[2, 'horns'], [1, 'hammer'], [1, 'wave'], [1, 'hammer'], [2, 'horns']], few: 24},
  {id: 'five', name: 'Five walls', what: 'the usual size', walls: [[2, 'red', 'blue'], [3, 'blue', 'gold'], [2, 'door', 'red'], [2, 'gold', 'red'], [2, 'red', 'door'], [3, 'red', 'blue']], poles: [4, 2, 1, 3, 2], lean: 2.1, felt: [3, 2, 4, 3, 3], band: [[1, 'hammer'], [2, 'wave'], [1, 'horns'], [1, 'hammer'], [2, 'wave'], [2, 'horns']], few: 26},
  {id: 'six', name: 'Six walls', what: 'for a big family', walls: [[2, 'gold', 'red'], [1, 'red', 'gold'], [2, 'blue', 'red'], [2, 'door', 'blue'], [2, 'gold', 'blue'], [2, 'blue', 'door'], [3, 'red', 'blue'], [1, 'gold', 'red']], poles: [1, 4, 2, 1, 3, 1], lean: 1.95, felt: [2, 3, 1, 2, 4, 3], band: [[1, 'horns'], [2, 'hammer'], [1, 'hammer'], [2, 'wave'], [1, 'horns'], [2, 'hammer'], [1, 'wave']], few: 28},
];

/* What belongs to a ger, in the order in which it is built, and what is wrong when something comes too early. */
export const KINDS = {
  door: {name: 'Door', rule: 'The door looks to the south, to you.'},
  walls: {name: 'Walls', after: 'door', early: 'First the door: the walls begin and end at it.', rule: 'Tie equal ribbons together. The plain ends stand at the door.'},
  girth: {name: 'Inner rope', after: 'walls', early: 'The rope goes round a closed ring of walls.', rule: 'It holds the walls together when the roof presses on them.'},
  crown: {name: 'Crown', after: 'girth', early: 'First the inner rope, or the roof pushes the walls apart.', rule: 'The crown stands on two posts in the middle.'},
  poles: {name: 'Roof poles', after: 'crown', early: 'The poles need the crown at their upper end.', rule: 'Keep the crown level: equal bundles lie opposite each other.'},
  felt: {name: 'Wall felt', after: 'poles', early: 'First the whole frame has to stand.', rule: 'No seam of the felt may lie where two walls are tied together.'},
  roof: {name: 'Roof felt', after: 'felt', early: 'First the felt of the walls: the roof hangs over it, so that the rain runs off.', rule: 'It hangs over the felt of the walls.'},
  canvas: {name: 'White cover', after: 'roof', early: 'The white cover comes over all the felt.', rule: 'It keeps the felt dry.'},
  ropes: {name: 'Outer ropes', after: 'canvas', early: 'First the white cover: the ropes hold it down.', rule: 'They hold everything when the wind blows.'},
  flap: {name: 'Crown flap', after: 'ropes', early: 'First the outer ropes.', rule: 'It closes the crown at night and in the rain.'},
  band: {name: 'Pattern', after: 'ropes', early: 'First the outer ropes. What is beautiful comes last.', rule: 'Left and right of the door it looks the same.'},
};
/* The kinds that come in pieces, and which parts of the ring they fill; the ornament goes over the front only. */
const FRONT = [9, 10, 11, 0, 1, 2, 3], ROUND = [...Array(RING).keys()], WALLS = ROUND.slice(1);
export const FILLS = {walls: WALLS, poles: ROUND, felt: WALLS, band: FRONT};

const part = n => (n % RING + RING) % RING;
export const covers = (at, long) => Array.from({length: long}, (_, i) => part(at + i));

export function start(level) {
  const {walls, poles, felt, band} = LEVELS[level], single = [{long: 0}];
  const heap = {door: single, walls: walls.map(([long, left, right]) => ({long, left, right})), girth: single, crown: single, poles: poles.map(long => ({long})), felt: felt.map(long => ({long})),
    roof: single, canvas: single, ropes: single, flap: single, band: band.map(([long, pattern]) => ({long, pattern}))};
  /* `set`: what stands, in the order in which it was built. */
  return {level, moves: 0, set: [], pieces: Object.entries(heap).flatMap(([kind, all]) => all.map((piece, i) => ({...piece, kind, id: `${kind}-${i}`})))};
}

const laid = (state, kind) => state.set.filter(piece => piece.kind === kind);
export const left = state => state.pieces.filter(({id, kind}) => !state.set.some(piece => piece.id === id) && !full(state, kind));
export function full(state, kind) {
  const set = laid(state, kind);
  return kind in FILLS ? set.reduce((sum, {long}) => sum + long, 0) === FILLS[kind].length : set.length > 0;
}
export const done = state => Object.keys(KINDS).every(kind => full(state, kind));

/* Where the crown tips to and how far: every pole pulls it to its side. */
export function tilt(state, more = []) {
  const all = [...laid(state, 'poles'), ...more].flatMap(({at, long}) => covers(at, long)), sum = f => all.reduce((total, n) => total + f(n * 2 * Math.PI / RING), 0);
  return {x: -sum(Math.sin), y: sum(Math.cos)};
}
/* The places where two pieces of a kind meet: the number of the part behind it. */
export const joints = (state, kind) => [...new Set(laid(state, kind).flatMap(({at, long}) => [at, at + long]).map(part))].filter(n => n !== 0 && n !== 1);

const FITS = {
  walls(state, {at, long, left, right}) {
    const set = laid(state, 'walls'), before = set.find(wall => part(wall.at + wall.long) === at), after = set.find(wall => wall.at === part(at + long));
    if ((left === 'door') !== (at === 1) || (right === 'door') !== (at + long === RING)) return 'The plain end belongs to the door, and only there.';
    if (before && before.right !== left || after && after.left !== right) return 'These ribbons are not the same.';
  },
  poles(state, piece) {
    const {x, y} = tilt(state, [piece]);
    if (Math.hypot(x, y) > LEVELS[state.level].lean) return 'The crown tips over! Too much lies on one side.';
  },
  felt(state, {at, long}) {
    const ties = joints(state, 'walls');
    if ([at, part(at + long)].some(n => ties.includes(n))) return 'Here a seam lies on a joint of the walls. The wind would blow in.';
  },
  band(state, {at, long, pattern}) {
    /* Seen in a mirror the bow begins where it ends. */
    const twin = part(1 - at - long), mine = covers(at, long);
    if (mine.includes(0)) return twin === at ? undefined : 'Over the door the pattern lies in the middle.';
    const facing = laid(state, 'band').filter(piece => covers(piece.at, piece.long).some(n => covers(twin, long).includes(n)));
    if (facing.some(piece => piece.at !== twin || piece.long !== long || piece.pattern !== pattern)) return 'The other side of the door looks different.';
  },
};

/* Why a kind cannot be used yet; nothing if it can. */
export const early = (state, kind) => KINDS[kind].after && !full(state, KINDS[kind].after) ? KINDS[kind].early : undefined;
/* All places where the piece could lie, whether it holds there or not. */
export function places(state, {kind, long}) {
  if (!(kind in FILLS)) return [0];
  const taken = laid(state, kind).flatMap(piece => covers(piece.at, piece.long)), free = FILLS[kind].filter(n => !taken.includes(n));
  return FILLS[kind].filter(at => covers(at, long).every(n => free.includes(n)));
}

/* Tries to build a piece in. Counts as a move whether it holds or not; returns what is wrong, or nothing. */
export function build(state, id, at = 0) {
  const piece = {...left(state).find(piece => piece.id === id), at}, {kind} = piece;
  if (!places(state, piece).includes(at)) return 'There is no room.';
  state.moves++;
  const wrong = early(state, kind) ?? FITS[kind]?.(state, piece);
  if (!wrong) state.set.push(piece);
  return wrong;
}
/* Takes the last piece away again, as long as it is one of several; that costs nothing, but the move is spent. */
export const loose = state => state.set.at(-1)?.kind in FILLS;
export const back = state => loose(state) ? state.set.pop() : undefined;

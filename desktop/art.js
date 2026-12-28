/* Icons as they were around 2001, and hard-edged XP cursors. */

const p = (fill, d) => `<path fill="${fill}" d="${d}"/>`;
const line = (colour, d, wide = 1) => `<path fill="none" stroke="${colour}" stroke-width="${wide}" d="${d}"/>`;

/* Every icon is seen a little from the side, lit from the top left, with a thin dark edge and a soft shadow.
   The materials are the print's colours (tools/paint.py): light, middle, dark, edge. */
const MATERIALS = {
  gold: ['#fff2b4', '#f0b03a', '#ab6412', '#5f3208'], paper: ['#fff', '#fbf3df', '#d5c294', '#6f5c36'], plastic: ['#fffaea', '#e3d5b0', '#a28d5e', '#54421f'],
  sky: ['#d2f0fb', '#4a9ed4', '#164c84', '#0c2c50'], rust: ['#ffbc92', '#d4552a', '#7a210e', '#430f05'], leaf: ['#e6f5b0', '#83ae40', '#3a611d', '#1f3a0c'],
  teal: ['#c9f0ea', '#439da6', '#134853', '#0a2b33'], steel: ['#fff', '#b7c6cc', '#586d77', '#26353d'], skin: ['#ffe4c3', '#efb47e', '#b46e3a', '#5a2413'],
};
/* `flat` runs across, as light does on a flat side; `round` sits at the top left, as on a ball; `tube` goes light to dark sideways. */
const LIGHT = {
  flat: ['linear', 'x2="1" y2="1"', [0, .45, 1]], round: ['radial', 'cx=".36" cy=".3" r=".75"', [0, .45, 1]], tube: ['linear', 'x2="1"', [.12, .5, 1]],
};
const paint = (svg, name, tone) => {
  const [kind, where, at] = LIGHT[name], id = `${name}-${tone}`;
  return svg.includes(`#${id})`) ? `<${kind}Gradient id="${id}" ${where}>${at.map((o, i) => `<stop offset="${o}" stop-color="${MATERIALS[tone][i]}"/>`).join('')}</${kind}Gradient>` : '';
};
const solid = (tone, d, light = 'flat') => `<path fill="url(#${light}-${tone})" stroke="${MATERIALS[tone][3]}" stroke-width="1.3" d="${d}"/>`;
const shade = (d, strength = .28) => `<path opacity="${strength}" d="${d}"/>`;
const gloss = (d, strength = .5) => `<path fill="#fff" opacity="${strength}" d="${d}"/>`;
const disc = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0z`;
const oval = (x, y, a, b) => `M${x - a} ${y}a${a} ${b} 0 1 0 ${2 * a} 0a${a} ${b} 0 1 0 ${-2 * a} 0z`;
const around = (x, y, many, what) => Array.from({length: many}, (_, i) => `<g transform="translate(${x} ${y}) rotate(${i * 360 / many})">${what}</g>`).join('');
function gear(x, y, r, teeth) {
  const at = (turn, far) => `${(x + far * Math.sin(turn)).toFixed(1)} ${(y - far * Math.cos(turn)).toFixed(1)}`, step = Math.PI / teeth;
  return 'M' + Array.from({length: teeth}, (_, i) => [[-.62, .76], [-.4, 1], [.4, 1], [.62, .76]].map(([a, far]) => at((2 * i + a) * step, r * far)).join('L')).join('L') + 'z' + disc(x, y, r * .3);
}
const candle = (tone, x, y, h) => line(MATERIALS[tone][3], `M${x + 2.5} ${y - 4}v${h + 8}`, 1.4) + solid(tone, `M${x} ${y}h5v${h}h-5z`, 'tube');

const ICONS = {
  computer: solid('plastic', 'M35 5l7 4v18l-7 5z') + shade('M35 5l7 4v18l-7 5z') + solid('plastic', 'M4 6q0-2 2-2h28q2 0 2 2v24q0 2-2 2H6q-2 0-2-2z') + solid('sky', 'M8 8.5q0-1 1-1h22q1 0 1 1v18q0 1-1 1H9q-1 0-1-1z') +
    solid('gold', disc(25.5, 13.5, 3), 'round') + p('#6f9a35', 'M8.7 22q6-6 11-2t11.7-3v9q0 .8-.8.8H9.5q-.8 0-.8-.8z') + gloss('M8.7 8.2h15Q14 13 11 26.8H8.7z', .38) + p('#83ae40', disc(32, 29.8, .9)) +
    solid('plastic', 'M15 32h10l3 4H12z') + solid('plastic', 'M2 37.5l5-3h36l-3 3z') + solid('plastic', 'M40 37.5l3-3v6l-3 3.5z') + shade('M40 37.5l3-3v6l-3 3.5z') + solid('plastic', 'M2 37.5h38V44H2z') +
    line('#54421f', 'M20 40.7h15', 1.6) + p('#83ae40', disc(6.5, 40.7, 1.2)),
  about: solid('sky', 'M4 43q0-13 12-16h14q12 3 12 16z') + shade('M31 27.5q10 4 10.4 15h-8z', .2) + line('#f0b03a', 'M19 28q8 4 9 14.5', 2.6) + solid('skin', 'M14 18q-1 14 9 14t9-14z', 'round') +
    p('#5a2413', disc(19.5, 23, 1.2) + disc(26.5, 23, 1.2)) + line('#5a2413', 'M20 27.5q3 2 6 0', 1.2) + solid('rust', 'M11 18Q13 9 23 9t12 9z', 'round') + solid('gold', 'M9.5 19q0-3 3-3h21q3 0 3 3t-3 2.5h-21q-3 0-3-2.5z') +
    solid('gold', disc(23, 6.8, 2.6), 'round'),
  fx: solid('plastic', 'M39 4l4 2.5v31L39 39z') + shade('M39 4l4 2.5v31L39 39z') + solid('paper', 'M3 8l36-4v35L3 44z') + line('#c9d8d2', 'M4 17l34-3.5M4 26l34-3.5M4 35l34-3.5M12 8v34M21 7v34M30 6v34', .8) +
    `<path fill="#f0b03a" opacity=".6" d="M24 23L38.3 8.5v20z"/>` + candle('teal', 7, 24, 10) + candle('rust', 13.5, 19, 9) + candle('teal', 20, 16, 9) + line('#7a210e', 'M25 22.5q6-1 11-7.5', 3.6) + line('#ef7a35', 'M25 22.5q6-1 11-7.5', 2) + solid('rust', 'M32.5 13.5l5.5-2-1 6z'),
  pdf: solid('paper', 'M9 3h19l10 10v31H9z') + solid('plastic', 'M28 3v8q0 2 2 2h8z') + line('#9fb0ac', 'M14 12h10M14 17h19M14 37h19M14 40.5h12', 1.3) + solid('rust', 'M4 21h29v12H4z') + gloss('M4.7 21.7h27.6v4.3H4.7z', .28) +
    '<text x="18.5" y="30.7" text-anchor="middle" fill="#fff" font-family="Tahoma,Verdana,sans-serif" font-size="10.5" font-weight="700">PDF</text>',
  mail: `<g transform="rotate(-6 23 24)">` + solid('paper', 'M3 10h40v28H3z') + solid('plastic', 'M3 38l15-14h10l15 14z') + solid('paper', 'M3 10h40L25 26.5q-2 1.7-4 0z') + shade('M4 11.5L21 27.5q2 1.7 4 0L42 11.5 25 25.5q-2 1.7-4 0z', .16) +
    solid('rust', disc(23, 26, 5.6), 'round') + line('#ffd9b8', 'M21 26a2.2 2.2 0 1 1 3.2 2', 1.4) + '</g>',
  bin: solid('steel', oval(23, 11, 16, 5)) + p('#24454f', oval(23, 11.3, 13.8, 3.7)) + `<g opacity=".88">` + solid('steel', 'M7 11.5l4.5 29q11.5 5 23 0l4.5-29q-3 4.5-16 4.5T7 11.5z', 'tube') + '</g>' + line('#ffffffb0', 'M12 17l3.2 22M18 18l1.4 23', 1.2) + line('#26353d55', 'M34 17l-3.2 22M28 18l-1.4 23', 1.2) +
    around(23, 29, 3, line('#1f3a0c', 'M-5.5-4.5A7 7 0 0 1 3-6.3', 5) + `<path fill="#1f3a0c" stroke="#1f3a0c" stroke-width="1.6" d="M2-10.5l6 5.5-7 2.5z"/>` + line('#83ae40', 'M-5.5-4.5A7 7 0 0 1 3-6.3', 3) + p('#83ae40', 'M2-10.5l6 5.5-7 2.5z')),
  settings: `<g fill-rule="evenodd">` + solid('steel', gear(18.5, 19.5, 17, 9)) + line('#ffffffa0', 'M9.5 17a9.5 9.5 0 0 1 11-7', 1.6) + solid('gold', gear(34, 34, 11, 8)) + line('#ffffffb0', 'M28.5 32a6 6 0 0 1 6.5-4', 1.3) + '</g>',
  legal: solid('paper', 'M10 8h27v31H10z') + line('#8a7a58', 'M15 15h17M15 19.5h17M15 24h17M15 28.5h9', 1.4) + solid('plastic', 'M7 3.5h32a3.7 3.7 0 0 1 0 7.4H7a3.7 3.7 0 0 1 0-7.4z') + gloss('M7 4.7h31v1.8H7z', .7) +
    solid('plastic', 'M7 36.5h32a3.7 3.7 0 0 1 0 7.4H7a3.7 3.7 0 0 1 0-7.4z') + gloss('M7 37.7h31v1.8H7z', .7) + solid('rust', 'M27 31l-2 9 4-2 4 2-2-9z') + solid('rust', disc(29, 29, 4.3), 'round'),
  privacy: solid('steel', 'M23 2.5q8 5 18 5Q43 34 23 45 3 34 5 7.5q10 0 18-5z') + solid('teal', 'M23 7q6.5 4 14 4.3Q38 32 23 40.5 8 32 9 11.3 16.5 11 23 7z') + gloss('M23 7.7q-6.5 3.9-13.4 4.2Q9 20 12 26q8-1 11-8z', .3) + solid('gold', 'M18.5 33l2.2-9.5a5.3 5.3 0 1 1 4.6 0L27.5 33z', 'round'),
  folder: solid('gold', 'M3 12q0-2 2-2h11.5q1 0 1.7.8l2.3 2.7H37q2 0 2 2V38H3z') + shade('M3 12q0-2 2-2h11.5q1 0 1.7.8l2.3 2.7H37q2 0 2 2V38H3z', .18) + solid('paper', 'M8 15l28-1.5V36H8z') + solid('gold', 'M2.5 39.5l5.5-19q.5-1.5 2-1.5h33q1.7 0 1.3 1.5l-5 17.5q-.5 1.5-2 1.5z') + gloss('M9 20.5h34l-.5 1.5h-34z', .6),
  games: solid('plastic', 'M4 34l6-6h26l6 6v8q0 2-2 2H6q-2 0-2-2z') + solid('plastic', 'M4 34l6-6h26l6 6z') + shade('M4.5 34.5h37V42q0 1.4-1.4 1.4H6q-1.5 0-1.5-1.4z', .14) + p('#26353d', oval(20, 31, 7.5, 2.8)) + solid('steel', 'M18.3 16h3.4v15q-1.7 1-3.4 0z', 'tube') + solid('rust', disc(20, 11.5, 8), 'round') + gloss(oval(17, 8.3, 2.8, 1.9), .75) + solid('gold', oval(34, 31, 3.4, 1.7)) + p('#83ae40', disc(9, 39, 1.3)),
  cake: solid('gold', 'M4 20v16q0 7 19 7t19-7V20z', 'tube') + p('#a8391a', 'M4.7 29q2 5.5 18.3 5.5T41.3 29v4Q39 38.5 23 38.5T4.7 33z') + solid('paper', 'M4 17v6q2 4 5 1.5 2 5.5 6 2.5 3 5 7 1.5 4 3.5 7-1 4 3 6-2.5 4 3 7-2v-6z') + solid('paper', oval(23, 17, 19, 6.5)) + solid('rust', disc(23, 11, 5), 'round') + gloss(oval(21.3, 9, 1.7, 1.2), .8) + line('#3a611d', 'M23.5 6.5q1-3.5 6-3.8', 1.7),
  error: solid('rust', disc(23, 23, 20), 'round') + gloss('M23 4.5q13 0 17 12.5-17 6-34 0Q10 4.5 23 4.5z', .24) + line('#430f05', 'M16 16.5l15 15M31 16.5l-15 15', 6) + line('#fff', 'M15.5 15.5l15 15M30.5 15.5l-15 15', 5),
  info: solid('paper', 'M23 3.5c12 0 20 7 20 16.5s-8 16.5-20 16.5q-2 0-4-.3L9 44l2-10.5C6 30.5 3 26 3 20 3 10.5 11 3.5 23 3.5z', 'round') + solid('sky', disc(23, 11.5, 3), 'round') + solid('sky', 'M20.3 17.5h5.4V30h-5.4z', 'tube'),
  logo: around(23, 23, 11, solid('rust', 'M-5-10.5Q-3-17 2.5-22 2-16 5.5-10.5z')) + solid('gold', disc(23, 23, 12), 'round') + gloss(oval(19.5, 17.5, 5, 3), .5),
};

export function icon(name, size = 40) {
  const svg = ICONS[name], defs = Object.keys(MATERIALS).flatMap(tone => Object.keys(LIGHT).map(light => paint(svg, light, tone))).join('');
  const page = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" stroke-linejoin="round" stroke-linecap="round"><defs>${defs}<filter id="drop" x="-10%" y="-10%" width="130%" height="130%"><feDropShadow dx="1.5" dy="1.8" stdDeviation="1" flood-color="#1c0f06" flood-opacity=".5"/></filter></defs><g filter="url(#drop)">${svg}</g></svg>`;
  return Object.assign(new Image(size, size), {src: 'data:image/svg+xml,' + encodeURIComponent(page), alt: '', draggable: false, className: 'icon'});
}

/* ---------- cursors: [shape, x and y of the point that clicks, what stands in where pictures are refused] ---------- */
const shape = d => `<path fill="#fff" stroke="#000" d="${d}"/>`;
const ARROW = 'M1.5 1.5v17l4-4 3 7 3-1-3-7h6z', ways = 'M3.5 16.5l5-5v3h15v-3l5 5-5 5v-3h-15v3z';
const turned = (angle, inside) => `<g transform="rotate(${angle} 16.5 16.5)">${inside}</g>`;
const glass = shape('M8.5 7.5h15v3l-6 6 6 6v3h-15v-3l6-6-6-6z') + p('#e0a32e', 'M11 11h10l-5 5zM10 25v-2l6-4 6 4v2z') + shape('M6.5 3.5h19v4h-19zM6.5 25.5h19v4h-19z') + p('#5b8be8', 'M8 5h16v1H8zM8 27h16v1H8z');
const CURSORS = {
  arrow: [shape(ARROW), 1, 1, 'default'],
  hand: [shape('M9.5 3.5l1-1h2l1 1v8h1l1-1h1l1 1v1l1-1h1l1 1v1l1-1h1l1 1v9l-2 4v3h-10v-3l-7-9v-2l2-1 3 3z') + line('#000', 'M13.5 11v5M17.5 12v4M21.5 13v3'), 11, 2, 'pointer'],
  wait: [glass, 16, 16, 'wait'],
  working: [shape(ARROW) + `<g transform="translate(14 13) scale(.56)">${glass}</g>`, 1, 1, 'progress'],
  beam: [line('#fff', 'M11 6.5h11M11 26.5h11M16.5 7v19', 3) + line('#000', 'M12 6.5h3M18 6.5h3M12 26.5h3M18 26.5h3M16.5 7v19'), 16, 16, 'text'],
  move: [shape('M16.5 2.5l5 5h-3v7h7v-3l5 5-5 5v-3h-7v7h3l-5 5-5-5h3v-7h-7v3l-5-5 5-5v3h7v-7h-3z'), 16, 16, 'move'],
  ew: [shape(ways), 16, 16, 'ew-resize'], ns: [turned(90, shape(ways)), 16, 16, 'ns-resize'],
  nwse: [turned(45, shape(ways)), 16, 16, 'nwse-resize'], nesw: [turned(-45, shape(ways)), 16, 16, 'nesw-resize'],
  no: [`<circle cx="16" cy="16" r="10" fill="none" stroke="#fff" stroke-width="6"/><path stroke="#fff" stroke-width="6" d="M9 9l14 14"/><circle cx="16" cy="16" r="10" fill="none" stroke="#c22b1f" stroke-width="3"/><path stroke="#c22b1f" stroke-width="3" d="M9 9l14 14"/>`, 16, 16, 'not-allowed'],
};
async function pixels(svg, size = 32, scale = 1) {
  const image = new Image(size, size), canvas = document.createElement('canvas');
  image.src = 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 32 32" shape-rendering="crispEdges">${svg}</svg>`);
  await image.decode();
  canvas.width = canvas.height = size * scale;
  const pen = canvas.getContext('2d');
  pen.imageSmoothingEnabled = false;
  if (scale === 1) pen.drawImage(image, 0, 0);
  else pen.drawImage(await createImageBitmap(image, {resizeWidth: size, resizeHeight: size}), 0, 0, size * scale, size * scale);
  return canvas.toDataURL();
}
const sharp = CSS.supports('cursor', 'image-set(url("a.png") 1x) 0 0, auto');
/* Custom properties --arrow, --hand and so on, for any page that wants to use them. */
export const cursors = ':root{' + (await Promise.all(Object.entries(CURSORS).map(async ([name, [svg, x, y, native]]) => {
  const one = await pixels(svg), picture = sharp ? `image-set(url("${one}") 1x,url("${await pixels(svg, 32, 2)}") 2x)` : `url("${one}")`;
  return `--${name}:${picture} ${x} ${y},${native}`;
}))).join(';') + '}';
document.head.append(Object.assign(document.createElement('style'), {textContent: cursors}));

/* Icons in the style of the wallpaper, and hard-edged XP cursors. */

const p = (fill, d) => `<path fill="${fill}" d="${d}"/>`;
const line = (colour, d, wide = 1) => `<path fill="none" stroke="${colour}" stroke-width="${wide}" d="${d}"/>`;

/* The print's colours (tools/paint.py): flat fill, a darker shade, and an ink line of the same family. */
const PAPER = '#fbf3df', OCHRE = '#e9a63a', FLAME = '#dc7024', RUST = '#b8461f', BROWN = '#5a2413', LEAF = '#7d9440', PINE = '#1f4a38', TEAL = '#3f8f99', DEEP = '#17404c', SKY = '#2b77b0', NIGHT = '#22356e';
const inked = (colour, fill, d, shade = '') => p(fill, d) + shade + line(colour, d, 2.4);
const disc = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0z`;
const flames = (x, y, r, long, many) => Array.from({length: many}, (_, i) => `<path transform="rotate(${i * 360 / many} ${x} ${y})" d="M${x - r * .42} ${y - r * .9}q${r * .1} ${-long * .7} ${r * .62} ${-long}q${-r * .1} ${long * .6} ${r * .22} ${long}z"/>`).join('');
const candle = (fill, dark, x, y, h) => line(dark, `M${x + 3} ${y - 4}v${h + 8}`, 2) + `<path fill="${fill}" stroke="${dark}" stroke-width="2" d="M${x} ${y}h6v${h}h-6z"/>`;

const ICONS = {
  computer: inked(BROWN, FLAME, 'M5 8q0-3 3-3h32q3 0 3 3v23q0 3-3 3H8q-3 0-3-3z', p(RUST, 'M5 28h38v3q0 3-3 3H8q-3 0-3-3z')) + p('#8fc3c2', 'M10 10h28v18H10z') + p(OCHRE, disc(29, 16, 4)) +
    p(LEAF, 'M10 25q8-8 15-2.5t13-3.5v9H10z') + line(DEEP, 'M10 10h28v18H10z', 2) + inked(BROWN, OCHRE, 'M19 34h10l2 6H17z') + inked(BROWN, FLAME, 'M10 40h28v4H10z'),
  about: inked(DEEP, SKY, 'M6 45q1-13 12-15h12q11 2 12 15z', p('#1c557f', 'M27 30h3q11 2 12 15h-9z') + line(OCHRE, 'M20 31q8 3 9 14', 2.4)) + inked(BROWN, '#efbd8a', 'M15 19q0 14 9 14t9-14z') +
    inked(BROWN, RUST, 'M11 20q2-9 13-9t13 9q-13 5-26 0z', p(OCHRE, 'M12 20q12 4 24 0l-1-3q-11 4-22 0z')) + line(BROWN, 'M20 25v1M28 25v1', 2.4) + inked(BROWN, FLAME, disc(24, 7, 3)),
  fx: inked(DEEP, PAPER, 'M4 6h40v36H4z', p('#e6d8b4', 'M4 36h40v6H4z') + p('#efc26b', 'M27 24L43 12v23z')) + candle(TEAL, DEEP, 9, 22, 9) + candle(RUST, BROWN, 17, 17, 8) + line(FLAME, 'M26 24q8-1 17-6', 2.6) + line(DEEP, 'M4 6h40v36H4z', 2.4),
  pdf: inked(DEEP, PAPER, 'M9 4h21l9 9v31H9z', p('#e6d8b4', 'M32 13h7v31h-7z')) + inked(DEEP, '#cfe0d8', 'M30 4v9h9z') + line(TEAL, 'M14 13h10M14 19h18M14 25h18', 2.4) + inked(BROWN, RUST, 'M22 30h12v10H22z') + line(PAPER, 'M25 35h6', 2),
  mail: inked(BROWN, PAPER, 'M4 11h40v28H4z', p('#e9d5a4', 'M4 39l16-15h8l16 15z')) + inked(BROWN, PAPER, 'M4 11h40L24 28z') + inked(BROWN, RUST, disc(24, 26, 5.5)) + line(OCHRE, 'M22 26a2 2 0 1 1 3 2', 1.8),
  bin: inked(BROWN, OCHRE, 'M8 16l5 26q11 4 22 0l5-26z', p('#c9822b', 'M30 18h10l-5 24-8 2z') + line(BROWN, 'M16 21l3 22M24 22v22M32 21l-3 22M10 27q14 5 28 0M12 35q12 5 24 0', 1.6)) +
    inked(BROWN, BROWN, 'M8 15a16 6 0 1 0 32 0a16 6 0 1 0-32 0z') + p('#8a4a22', 'M12 17a13 4 0 0 0 24 0q-12-5-24 0z') + line(OCHRE, 'M8 15a16 6 0 1 0 32 0a16 6 0 1 0-32 0z', 1.4),
  settings: `<g fill="${FLAME}" stroke="${BROWN}" stroke-width="1.6"><clipPath id="c"><path d="M0 0h24v48H0z"/></clipPath><g clip-path="url(#c)">${flames(24, 24, 13, 9, 12)}</g></g>` +
    p(OCHRE, 'M24 10a14 14 0 0 0 0 28z') + p(NIGHT, 'M24 10a14 14 0 0 1 0 28z') + line(BROWN, 'M24 10a14 14 0 0 0 0 28', 2.4) + line('#7fb3d6', 'M24 10a14 14 0 0 1 0 28z', 2.4) + p(PAPER, 'M33 17a7.5 7.5 0 1 0 0 14a9 9 0 0 1 0-14z') +
    line('#7fb3d6', 'M41 14v5M38.5 16.5h5M41 30v4M39 32h4', 1.8),
  legal: inked(BROWN, PAPER, 'M10 9h28v30H10z', p('#e6d8b4', 'M31 9h7v30h-7z')) + line(TEAL, 'M15 17h18M15 23h18M15 29h11', 2.4) + inked(BROWN, FLAME, 'M6 5h36v6H6z') + inked(BROWN, FLAME, 'M6 37h36v6H6z'),
  privacy: inked(DEEP, TEAL, 'M24 4q8 5 17 5q2 25-17 35Q5 34 7 9q9 0 17-5z', p('#2a6b78', 'M24 4q8 5 17 5q2 25-17 35z')) + inked(BROWN, OCHRE, 'M20 31l2-9a5 5 0 1 1 4 0l2 9z'),
  folder: inked(BROWN, FLAME, 'M4 10h15l4 5h21v25H4z') + inked(BROWN, OCHRE, 'M4 19h40v21H4z', p('#d18a2a', 'M4 34h40v6H4z')),
  drive: inked(BROWN, FLAME, 'M5 13h38v26H5z', p(RUST, 'M5 32h38v7H5z')) + inked(BROWN, OCHRE, 'M8 7h32l3 8H5z') + line(OCHRE, 'M10 20h28v14H10z', 2) + inked(BROWN, TEAL, 'M24 20l6 7-6 7-6-7z') + inked(BROWN, BROWN, 'M9 39h5v4H9zM34 39h5v4h-5z'),
  games: inked(DEEP, TEAL, 'M12 14h24q8 2 9 20q-1 8-7 3l-6-6H16l-6 6q-6 5-7-3q1-18 9-20z', p('#2a6b78', 'M4 30q0 11 6 7l6-6h16l6 6q6 4 6-7l-9-4H13z')) + line(PAPER, 'M15 18v8M11 22h8', 3) + inked(BROWN, OCHRE, disc(31, 24, 2.6)) + inked(BROWN, FLAME, disc(36, 19, 2.6)),
  cake: inked(BROWN, OCHRE, 'M7 22h34v20H7z', p(RUST, 'M7 30h34v5H7z')) + inked(BROWN, PAPER, 'M7 17h34v9q-4 5-7 0q-3 7-7 0q-4 5-7 0q-3 7-7 0q-3 4-6 0z') + inked(BROWN, RUST, disc(24, 11, 5)) + line(PINE, 'M24 7q1-4 6-4', 2.4),
  error: inked(BROWN, RUST, disc(24, 24, 19), p('#94331a', 'M41 16a19 19 0 0 1-32 20q24 4 32-20z')) + line(PAPER, 'M16 16l16 16M32 16L16 32', 5),
  info: inked(DEEP, PAPER, 'M24 5c12 0 20 7 20 16s-8 16-20 16l-9 7 1-9C8 32 4 27 4 21 4 12 12 5 24 5z') + p(SKY, disc(24, 13, 2.8)) + line(SKY, 'M24 19v11', 5),
  logo: `<g fill="${FLAME}" stroke="${BROWN}" stroke-width="1.8">${flames(24, 24, 12, 13, 10)}</g>` + inked(BROWN, '#f8c659', disc(24, 24, 11)),
};

export function icon(name, size = 40) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" stroke-linejoin="round" stroke-linecap="round">${ICONS[name]}</svg>`;
  return Object.assign(new Image(size, size), {src: 'data:image/svg+xml,' + encodeURIComponent(svg), alt: '', draggable: false, className: 'icon'});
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

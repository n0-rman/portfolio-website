/* Icons and cursors, drawn here as hard-edged shapes on a 32 px grid and turned into real pixels once, at the start. */

const p = (fill, d) => `<path fill="${fill}" d="${d}"/>`;
const box = (fill, x, y, w, h) => p(fill, `M${x} ${y}h${w}v${h}h${-w}z`);
const framed = (line, fill, x, y, w, h) => box(line, x, y, w, h) + box(fill, x + 1, y + 1, w - 2, h - 2);
const dot = (fill, x, y, r) => `<circle fill="${fill}" cx="${x}" cy="${y}" r="${r}"/>`;
const line = (colour, d, wide = 1) => `<path fill="none" stroke="${colour}" stroke-width="${wide}" d="${d}"/>`;
const candle = (colour, dark, x, y, h) => box(dark, x + 2, y - 3, 2, h + 6) + framed(dark, colour, x, y, 6, h) + box('#fff8', x + 1, y + 1, 1, h - 2);
const sheet = inside => p('#5a6a86', 'M5 1h16l7 7v23H5z') + p('#fff', 'M6 2h14v7h7v21H6z') + p('#cdd8ec', 'M20 2l7 7h-7z') + box('#dfe6f3', 25, 10, 2, 20) + inside;
const screen = inside => framed('#4d5668', '#d9dde4', 2, 3, 28, 21) + box('#fff', 3, 4, 26, 1) + framed('#3a4255', '#1d4fb8', 5, 6, 22, 14) + inside +
  box('#9aa2b1', 12, 24, 8, 3) + framed('#4d5668', '#d9dde4', 7, 27, 18, 4);

const ICONS = {
  computer: screen(p('#6fb0f5', 'M6 7h20v6l-9 -2l-11 4z') + p('#63a63a', 'M6 15l8-3 12 3v4H6z') + p('#8cc152', 'M6 15l8-3 4 1-12 5z')),
  about: framed('#6b5a3a', '#fffdf4', 4, 2, 24, 28) + framed('#8b95a8', '#a9cdf5', 7, 5, 18, 18) + dot('#5b3b22', 16, 11, 5) + dot('#f0c39a', 16, 13, 4) +
    p('#2f5fc4', 'M8 22v-2l4-3h8l4 3v2z') + box('#c9c2a8', 8, 26, 16, 1),
  project: p('#7a5a14', 'M2 7h11l3 3h14v20H2z') + p('#f7d774', 'M3 8h9l3 3h14v18H3z') + p('#fff0b5', 'M3 13h26v1H3z') + framed('#5a6a86', '#fff', 7, 3, 18, 18) +
    candle('#4caf3f', '#1f5a1a', 8, 10, 6) + candle('#e2574a', '#7a1d15', 13, 7, 6) + candle('#4caf3f', '#1f5a1a', 18, 6, 9) + p('#f3c94f', 'M3 21h26v8H3z') + p('#ffe794', 'M3 21h26v1H3z'),
  forecaster: framed('#1c2f5e', '#0d1f49', 1, 3, 30, 26) + box('#3f74d8', 2, 4, 28, 3) + p('#ffd34d66', 'M15 17L29 9v17z') + line('#ffd34d', 'M15 17L29 9M15 17l14 9') +
    line('#8fe07a', 'M3 22l3-4 3 2 3-5 3 2', 2) + line('#fff', 'M15 17h14'),
  backtester: framed('#1c2f5e', '#fdfdfb', 1, 3, 30, 26) + box('#3f74d8', 2, 4, 28, 3) + candle('#4caf3f', '#1f5a1a', 4, 15, 7) + candle('#e2574a', '#7a1d15', 11, 13, 6) +
    dot('#5c6880', 22, 18, 7) + dot('#dcebff', 22, 18, 5) + line('#23365f', 'M22 14v5h-4', 2) + p('#d2501e', 'M14 11h6v-5z') + p('#7a4a1b', 'M26 22l2-1 4 5-3 3z'),
  pdf: sheet(box('#c22b1f', 2, 15, 22, 10) + p('#fff', 'M4 17h4v4h-3v2h-1zM5 18v2h2v-2zM10 17h3l1 1v4l-1 1h-3zM11 18v4h2v-4zM16 17h4v1h-3v1h2v1h-2v3h-1z') + box('#9fb0cc', 9, 5, 9, 1) + box('#9fb0cc', 9, 8, 9, 1) + box('#9fb0cc', 9, 11, 14, 1) + box('#9fb0cc', 9, 28, 14, 1)),
  mail: framed('#7b6a3c', '#fdf6dc', 2, 7, 28, 19) + p('#e8dcae', 'M3 25l10-10h6l10 10z') + line('#7b6a3c', 'M3 8l13 11L29 8') + p('#fffdf2', 'M4 8h24L16 18z') + framed('#8d1f16', '#d8402f', 21, 3, 8, 8) + box('#fff', 23, 6, 4, 2),
  media: dot('#1d3c86', 16, 16, 14) + dot('#3f78e0', 16, 16, 13) + p('#7fb0ff', 'M6 9a13 13 0 0 1 20 0l-3 3a10 10 0 0 0-14 0z') + dot('#12285e', 16, 16, 8) + p('#ffb52e', 'M13 11l8 5-8 5z') + p('#ffe09a', 'M13 11l3 2-3 5z'),
  settings: framed('#4d5668', '#e9ecf2', 2, 4, 28, 24) + box('#3f74d8', 3, 5, 26, 3) + box('#8a93a6', 7, 12, 18, 2) + box('#8a93a6', 7, 18, 18, 2) + box('#8a93a6', 7, 24, 18, 1) +
    framed('#7a4a05', '#ffc13b', 18, 10, 5, 6) + framed('#1f5a1a', '#5fc24e', 9, 16, 5, 6),
  legal: framed('#2f4d86', '#fff', 5, 4, 22, 27) + box('#6f9be8', 6, 5, 20, 4) + [8, 12, 16, 20, 24].map(x => box('#2b3550', x - 1, 2, 2, 5)).join('') +
    [13, 16, 19, 22, 25].map((y, i) => box('#8fa0bf', 9, y, i % 2 ? 11 : 14, 1)).join(''),
  privacy: p('#1f4a8f', 'M16 1l12 4v11c0 7-6 12-12 15C10 28 4 23 4 16V5z') + p('#5e97ea', 'M16 3l10 3v10c0 6-5 10-10 13z') + p('#8bb8f7', 'M16 3L6 6v10c0 6 5 10 10 13z') + framed('#7a5a14', '#ffd34d', 11, 14, 10, 8) + line('#7a5a14', 'M13 14v-3h6v3', 2) + box('#7a5a14', 15, 17, 2, 3),
  folder: p('#8a6a1c', 'M2 6h11l3 3h14v19H2z') + p('#f7d774', 'M3 7h9l3 3h14v17H3z') + p('#fff0b5', 'M3 12h26v1H3z') + p('#f3c94f', 'M3 20h26v7H3z'),
  drive: p('#4d5668', 'M6 9h20l5 9v9H1v-9z') + p('#eef0f4', 'M7 10h18l4 8H3z') + box('#c3c9d4', 2, 19, 28, 7) + box('#7d879a', 5, 22, 14, 1) + box('#5fc24e', 24, 21, 3, 2),
  games: p('#4d5668', 'M7 9h18l5 6v9l-3 3-6-6H11l-6 6-3-3v-9z') + p('#cfd6e4', 'M8 10h16l5 6v7l-2 2-6-6H11l-6 6-2-2v-7z') + box('#38445e', 8, 12, 2, 6) + box('#38445e', 6, 14, 6, 2) + dot('#e2574a', 24, 13, 2) + dot('#4caf3f', 21, 16, 2),
  cake: p('#6b2f1d', 'M4 14h24v14H4z') + box('#f3d08a', 5, 15, 22, 12) + box('#d8556f', 5, 20, 22, 2) + p('#fff', 'M4 11h24v6h-3v3h-3v-3h-4v2h-3v-2h-4v3H8v-3H4z') + p('#f5b9cb', 'M4 11h24v2H4z') + dot('#7d1020', 16, 7, 4) + dot('#e23a4c', 16, 7, 3) + line('#4a7a2a', 'M16 4l4-3') + box('#aab4c6', 2, 28, 28, 2),
  error: dot('#7d1208', 16, 16, 15) + dot('#e2392a', 16, 16, 13) + p('#f58476', 'M6 11a12 12 0 0 1 20 0l-10 3z') + line('#fff', 'M10 10l12 12M22 10L10 22', 4),
  info: dot('#7d8aa5', 16, 15, 14) + p('#7d8aa5', 'M12 26h9v6z') + dot('#fff', 16, 15, 12) + p('#fff', 'M13 24h6v5z') + box('#2257cf', 14, 7, 4, 4) + box('#2257cf', 14, 13, 4, 10),
  loud: p('#e8edf8', 'M4 11h6l8-7v24l-8-7H4z') + line('#e8edf8', 'M22 11c3 3 3 7 0 10M25 7c6 5 6 13 0 18', 2),
  silent: p('#e8edf8', 'M4 11h6l8-7v24l-8-7H4z') + line('#ff8a7a', 'M21 11l9 10M30 11l-9 10', 3),
  logo: candle('#ffd34d', '#8a5a08', 3, 12, 11) + candle('#ff8a5c', '#8a2f10', 10, 8, 10) + candle('#8fe07a', '#22671a', 17, 11, 10) + candle('#fff', '#5c6a88', 24, 6, 13),
};

const pictures = {};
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
await Promise.all(Object.entries(ICONS).map(async ([name, svg]) => { pictures[name] = await pixels(svg); }));

export function icon(name, size = 32) {
  return Object.assign(new Image(size, size), {src: pictures[name], alt: '', draggable: false, className: 'icon'});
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
const sharp = CSS.supports('cursor', 'image-set(url("a.png") 1x) 0 0, auto');
/* Custom properties --arrow, --hand and so on, for any page that wants to use them. */
export const cursors = ':root{' + (await Promise.all(Object.entries(CURSORS).map(async ([name, [svg, x, y, native]]) => {
  const one = await pixels(svg), picture = sharp ? `image-set(url("${one}") 1x,url("${await pixels(svg, 32, 2)}") 2x)` : `url("${one}")`;
  return `--${name}:${picture} ${x} ${y},${native}`;
}))).join(';') + '}';
document.head.append(Object.assign(document.createElement('style'), {textContent: cursors}));

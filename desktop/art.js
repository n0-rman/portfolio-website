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

const LENS = line('#3d1a0c', 'M29 29l13 13', 8) + line('#d08a45', 'M29.500 29.500l12 12', 4.6) + solid('paper', disc(18, 18, 13)) + `<circle cx="18" cy="18" r="13" fill="#a9dcf0" fill-opacity=".55" stroke="#586d77" stroke-width="3"/>` + line('#fff', 'M9.500 15q2-6 7.500-7', 2.2);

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
  bin: solid('steel', oval(23, 11, 16, 5)) + p('#24454f', oval(23, 11.3, 13.8, 3.7)) + `<g opacity=".88">` + solid('steel', 'M7 11.5l4.5 29q11.5 5 23 0l4.5-29q-3 4.5-16 4.5T7 11.5z', 'tube') + '</g>' + line('#ffffffb0', 'M12 17l3.2 22M18 18l1.4 23', 1.2) + line('#26353d55', 'M34 17l-3.2 22M28 18l-1.4 23', 1.2) +
    around(23, 29, 3, line('#1f3a0c', 'M-5.5-4.5A7 7 0 0 1 3-6.3', 5) + `<path fill="#1f3a0c" stroke="#1f3a0c" stroke-width="1.6" d="M2-10.5l6 5.5-7 2.5z"/>` + line('#83ae40', 'M-5.5-4.5A7 7 0 0 1 3-6.3', 3) + p('#83ae40', 'M2-10.5l6 5.5-7 2.5z')),
  settings: `<g fill-rule="evenodd">` + solid('steel', gear(18.5, 19.5, 17, 9)) + line('#ffffffa0', 'M9.5 17a9.5 9.5 0 0 1 11-7', 1.6) + solid('gold', gear(34, 34, 11, 8)) + line('#ffffffb0', 'M28.5 32a6 6 0 0 1 6.5-4', 1.3) + '</g>',
  legal: solid('paper', 'M10 8h27v31H10z') + line('#8a7a58', 'M15 15h17M15 19.5h17M15 24h17M15 28.5h9', 1.4) + solid('plastic', 'M7 3.5h32a3.7 3.7 0 0 1 0 7.4H7a3.7 3.7 0 0 1 0-7.4z') + gloss('M7 4.7h31v1.8H7z', .7) +
    solid('plastic', 'M7 36.5h32a3.7 3.7 0 0 1 0 7.4H7a3.7 3.7 0 0 1 0-7.4z') + gloss('M7 37.7h31v1.8H7z', .7) + solid('rust', 'M27 31l-2 9 4-2 4 2-2-9z') + solid('rust', disc(29, 29, 4.3), 'round'),
  privacy: solid('steel', 'M23 2.5q8 5 18 5Q43 34 23 45 3 34 5 7.5q10 0 18-5z') + solid('teal', 'M23 7q6.5 4 14 4.3Q38 32 23 40.5 8 32 9 11.3 16.5 11 23 7z') + gloss('M23 7.7q-6.5 3.9-13.4 4.2Q9 20 12 26q8-1 11-8z', .3) + solid('gold', 'M18.5 33l2.2-9.5a5.3 5.3 0 1 1 4.6 0L27.5 33z', 'round'),
  photo: solid('paper', 'M6 5l31-2 3 28-31 3z') + solid('sky', 'M9.500 8.300l24.700-1.600 1.900 17.600-24.700 1.900z') + solid('gold', disc(28, 12.500, 3), 'round') + solid('leaf', 'M10.800 22.500l7-7.500 6 6 4-3.500 7.700 6.300.300.600-24.700 1.900z') +
    line('#3d1a0c', 'M31 33l10 10', 6.4) + line('#d08a45', 'M31.500 33.500l9 9', 3.4) + `<circle cx="25" cy="27" r="9" fill="#d2f0fb" fill-opacity=".72" stroke="#26353d" stroke-width="4"/><circle cx="25" cy="27" r="9" fill="none" stroke="#b7c6cc" stroke-width="1.8"/>` + line('#fff', 'M19.500 25.500q1.500-4 5.500-4.500', 1.8),
  zoomin: LENS + line('#26353d', 'M12 18h12M18 12v12', 3),
  zoomout: LENS + line('#26353d', 'M12 18h12', 3),
  folder: solid('gold', 'M3 12q0-2 2-2h11.5q1 0 1.7.8l2.3 2.7H37q2 0 2 2V38H3z') + shade('M3 12q0-2 2-2h11.5q1 0 1.7.8l2.3 2.7H37q2 0 2 2V38H3z', .18) + solid('paper', 'M8 15l28-1.5V36H8z') + solid('gold', 'M2.5 39.5l5.5-19q.5-1.5 2-1.5h33q1.7 0 1.3 1.5l-5 17.5q-.5 1.5-2 1.5z') + gloss('M9 20.5h34l-.5 1.5h-34z', .6),
  ger: line('#3b434c', 'M31 15V4', 4.4) + line('#8b959e', 'M30.4 14V5', 1.6) + solid('paper', 'M4 24q19 7 38 0v13.5q-19 7.5-38 0z', 'tube') + shade('M30 26.4q7-.8 12-2.4v13.5q-5 2.1-12 3z', .16) + solid('sky', 'M4 23.6q19 7 38 0v3.6q-19 7-38 0z', 'tube') +
    solid('paper', 'M2.5 23.5Q9 15 18.5 11.5h9Q37 15 43.5 23.5q-20.500 7.500-41 0z', 'round') + shade('M27.5 11.500Q37 15 43.500 23.500q-7 2.600-13 3.300Q31 17 27.500 11.500z', .13) + line('#b9a67f', 'M20.500 12.500Q15 18 13.500 26M25.500 12.500Q31 18 32.500 26', 1.1) + solid('gold', oval(23, 11.300, 6.200, 2.600), 'round') + line('#5f3208', 'M17.500 11.300h11M23 9v4.600', .9) +
    solid('rust', 'M17.500 29q5.500.7 11 0v12.500q-5.500.7-11 0z') + line('#f6d079', 'M23 30v11M19.800 32.500v6M26.200 32.500v6', 1.2),
  projects: solid('sky', 'M9 5l25-2 3 27-25 3z') + line('#d2f0fb', 'M13 11l19-1.6M13.8 17l19-1.6M18 7.5l2 21M26 7l2 21', 1) + line('#fff2b4', 'M15 24l6-8 5 4 6-9', 2.2) +
    solid('gold', 'M2.5 41l4-18.5q.4-1.5 2-1.5H20l3 3h20q1.8 0 1.4 1.7L41 41q-.4 1.5-2 1.5H4q-1.8 0-1.5-1.5z') + gloss('M8.3 22.3h11.2l3 3H42.7l-.5 2.2H7.2z', .4) + solid('steel', gear(33, 33.5, 8, 8)),
  games: solid('plastic', 'M4 34l6-6h26l6 6v8q0 2-2 2H6q-2 0-2-2z') + solid('plastic', 'M4 34l6-6h26l6 6z') + shade('M4.5 34.5h37V42q0 1.4-1.4 1.4H6q-1.5 0-1.5-1.4z', .14) + p('#26353d', oval(20, 31, 7.5, 2.8)) + solid('steel', 'M18.3 16h3.4v15q-1.7 1-3.4 0z', 'tube') + solid('rust', disc(20, 11.5, 8), 'round') + gloss(oval(17, 8.3, 2.8, 1.9), .75) + solid('gold', oval(34, 31, 3.4, 1.7)) + p('#83ae40', disc(9, 39, 1.3)),
  archery: '<g transform="rotate(-35 23 23)">' + line('#5a2413', 'M13 1.5L6 23 13 44.5', 1.5) + line('#3d1a0c', 'M15.5 1Q9 3.500 15 9 32 13 32 23T15 37Q9 42.500 15.500 45', 5.6) + line('#e9a13a', 'M15.5 1Q9 3.500 15 9 32 13 32 23T15 37Q9 42.500 15.500 45', 3) + line('#fbe3a8', 'M17 9.600Q29.500 13.500 30.800 21', 1) +
    line('#1c62a0', 'M32 18.500v9', 5.4) + line('#3d1a0c', 'M4 23h37', 3.6) + line('#c98a4a', 'M4 23h36', 1.7) + solid('paper', 'M37.500 20h5q2.500 0 2.500 3t-2.500 3h-5z') + solid('rust', 'M5 22.300L1.500 18h7l4 4.300zM5 23.700L1.500 28h7l4-4.300z') + '</g>',
  build: line('#3d1a0c', 'M6 20v21M13 22v22M20 23v22M26 23v22M33 22v22M40 20v21M5 40L17 23M12 43L27 23M20 45L34 22M28 45L41 20M5 24L18 45M12 22L27 45M20 23L34 43M28 23L41 38', 3.4) + line('#e07c34', 'M5 40L17 23M12 43L27 23M20 45L34 22M28 45L41 20M5 24L18 45M12 22L27 45M20 23L34 43M28 23L41 38', 1.7) +
    line('#3d1a0c', 'M23 9L4 21M23 9L13 23.500M23 9L23 25M23 9L33 23.500M23 9L42 21', 3.8) + line('#e9a13a', 'M23 9L4 21M23 9L13 23.500M23 9L23 25M23 9L33 23.500M23 9L42 21', 2) + solid('rust', oval(23, 8, 9.500, 4.200)) + solid('gold', oval(23, 7, 9.500, 4)) + line('#7a210e', 'M15 7h16M18 4.300l10 5.400M28 4.300l-10 5.400', 1.2),
  steppe: solid('leaf', 'M3 11l13-5v31L3 42z') + solid('leaf', 'M16 6l14 5v31l-14-5z') + solid('gold', 'M30 11l13-5v31l-13 5z') + shade('M16 6l14 5v31l-14-5z', .16) + line('#0c2c50', 'M10 9Q8 18 15 21T27 27 25 40', 4.6) + line('#8ed0ee', 'M10 9Q8 18 15 21T27 27 25 40', 2.4) +
    line('#7a210e', 'M6 34l4-3M13 30l5 1M21 33l5-4M33 25l2-4', 1.7) + solid('rust', 'M36 25Q29.500 17 29.500 12a6.500 6.500 0 0 1 13 0Q42.500 17 36 25z') + p('#fbf3df', disc(36, 11.500, 2.500)),
  khuur: '<g transform="rotate(14 23 23)">' + solid('rust', 'M20.500 9h5v20h-5z', 'tube') + solid('leaf', 'M20 10Q17.500 3 23 1.500L25 0 26 2.500Q31 4 32.500 7.500 31 9.500 28.500 8 26.500 8 26 10.500z') + p('#1f3a0c', disc(26, 4.300, .9)) + line('#430f05', 'M17 13.500l12-1.500M17 17.500l12-1.500', 2.4) +
    solid('gold', 'M14 25h18l4.500 19Q23 46.500 9.500 44z') + solid('rust', 'M16.500 28h13l2.700 12.500Q23 42.300 13.800 40.500z') + line('#fff2b4', 'M22 9.500V41M24.300 9.500V41', .9) + line('#430f05', 'M18.500 38h9', 2) + '</g>' + line('#3d1a0c', 'M3 34L43 27', 3.4) + line('#fbe3a8', 'M3 34L43 27', 1.5),
  race: solid('skin', 'M9 44Q8 31 15 21 19 11 27 8L28 2.5 32 8Q37 13 41 23 44.5 27.5 42 31.5 38.5 34 34.5 31 30 28.5 27.5 30.5 27 37 32 44z') + shade('M27.5 30.5Q22 27 21 20 24 27 34.5 31 30 28.5 27.5 30.5 27 37 32 44H22Q21 35 27.5 30.5z', .22) + gloss('M28.5 9.5Q34 13 38.5 23 33 17 27 12z', .45) +
    p('#4a2413', 'M29 7.5Q24 4 19.5 7.5 10 13 6.5 27 4 36 5.5 44.3L11 44Q10 32 16 22.5 20 13 27.5 9.5z') + line('#7a4526', 'M20 11.5Q12.5 20 9.5 33M23.5 9.5Q18 14 15.5 20', 1.1) + solid('rust', 'M27 3.5Q23.5 1 21.5 3.5 24 5 27.5 8.5z') +
    p('#2a1408', disc(31.7, 16.5, 1.7)) + p('#5a2413', oval(40.3, 27.8, 1.1, 1.5)) + line('#5a2413', 'M41.5 31.5Q38 30.5 36.5 29', 1.1) + line('#97330f', 'M33 26.5Q35.5 22.5 38.8 20.5M26.5 27Q29 20 28.5 11.5M27 24.5L33.5 25.5', 1.5) +
    solid('sky', 'M8.5 33.5Q18 40 29 33.5L30 38.5Q19 45 8 38.5z', 'tube') + solid('sky', 'M22 38.5L31 45.3 25.5 45.5 19.5 40z'),
  aaruul: solid('paper', Array.from({length: 18}, (_, i) => { const a = i / 9 * Math.PI, b = a + Math.PI / 18, c = a + Math.PI / 9, at = (t, r) => `${(23 + r * Math.cos(t)).toFixed(1)} ${(23 + r * .92 * Math.sin(t)).toFixed(1)}`; return `${i ? '' : 'M' + at(a, 19)}Q${at(b, 22.5)} ${at(c, 19)}`; }).join('') + 'z', 'round') + line('#cdb784', oval(23, 22.5, 15.5, 14.2), 1.2) +
    around(23, 22.5, 8, '<path fill="#8a4fae" stroke="#4d2470" stroke-width=".8" d="M0-3.5Q-5-8-.5-11.5 4-9 0-3.5z"/>') + solid('gold', disc(23, 22.5, 3.2), 'round'),
  error: solid('rust', disc(23, 23, 20), 'round') + gloss('M23 4.5q13 0 17 12.5-17 6-34 0Q10 4.5 23 4.5z', .24) + line('#430f05', 'M16 16.5l15 15M31 16.5l-15 15', 6) + line('#fff', 'M15.5 15.5l15 15M30.5 15.5l-15 15', 5),
  info: solid('paper', 'M23 3.5c12 0 20 7 20 16.5s-8 16.5-20 16.5q-2 0-4-.3L9 44l2-10.5C6 30.5 3 26 3 20 3 10.5 11 3.5 23 3.5z', 'round') + solid('sky', disc(23, 11.5, 3), 'round') + solid('sky', 'M20.3 17.5h5.4V30h-5.4z', 'tube'),
  clock: solid('gold', disc(23, 23, 20), 'round') + solid('paper', disc(23, 23, 15.5), 'round') + line('#5f3208', 'M23 10v2.5M23 33.5V36M10 23h2.5M33.5 23H36', 2) + line('#164c84', 'M23 14v9l6.5 4', 2.8) + p('#d4552a', disc(23, 23, 1.8)),
  logo: around(23, 23, 11, solid('rust', 'M-5-10.5Q-3-17 2.5-22 2-16 5.5-10.5z')) + solid('gold', disc(23, 23, 12), 'round') + gloss(oval(19.5, 17.5, 5, 3), .5),
};

const picture = (svg, size) => Object.assign(new Image(size, size), {src: 'data:image/svg+xml,' + encodeURIComponent(svg), alt: '', draggable: false, className: 'icon'});

/* The marks of the four places About Me links to, in their owners' own colours. */
const LOGOS = {
  gmail: '<path fill="#4285f4" d="M1.6 21h3.9v-9.3L0 7.6v11.8C0 20.3.7 21 1.6 21z"/><path fill="#34a853" d="M18.5 21h3.9c.9 0 1.6-.7 1.6-1.6V7.6l-5.5 4.1z"/><path fill="#ea4335" d="M5.5 11.7V4.6L12 9.5l6.5-4.9v7.1L12 16.6z"/><path fill="#fbbc04" d="M18.5 4.6v7.1L24 7.6V5.5c0-2-2.3-3.2-3.9-2z"/><path fill="#c5221f" d="M0 5.5v2.1l5.5 4.1V4.6L3.9 3.5C2.3 2.3 0 3.5 0 5.5z"/>',
  instagram: '<defs><radialGradient id="i" cx=".3" cy="1.07" r="1.1"><stop stop-color="#fdf497"/><stop offset=".08" stop-color="#fdf497"/><stop offset=".45" stop-color="#fd5949"/><stop offset=".6" stop-color="#d6249f"/><stop offset=".95" stop-color="#285aeb"/></radialGradient></defs><rect width="24" height="24" rx="6" fill="url(#i)"/><g fill="none" stroke="#fff" stroke-width="1.9"><rect x="4.2" y="4.2" width="15.6" height="15.6" rx="4.6"/><circle cx="12" cy="12" r="3.7"/></g><circle cx="16.7" cy="7.3" r="1.2" fill="#fff"/>',
  github: '<circle cx="12" cy="12" r="11.5" fill="#fff"/><path fill="#1b1f23" transform="scale(1.5)" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"/>',
  linkedin: '<rect width="24" height="24" rx="3" fill="#0a66c2"/><path fill="#fff" d="M20.4 20.4h-3.5v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9v5.7H9.4V9h3.4v1.6c.5-.9 1.6-1.9 3.4-1.9 3.6 0 4.3 2.4 4.3 5.5zM5.3 7.4a2.1 2.1 0 1 1 0-4.1 2.1 2.1 0 0 1 0 4.1zM7.1 20.4H3.6V9h3.5z"/>',
};

export function icon(name, size = 40) {
  if (LOGOS[name]) return picture(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">${LOGOS[name]}</svg>`, size);
  const svg = ICONS[name], defs = Object.keys(MATERIALS).flatMap(tone => Object.keys(LIGHT).map(light => paint(svg, light, tone))).join('');
  const page = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" stroke-linejoin="round" stroke-linecap="round"><defs>${defs}<filter id="drop" x="-10%" y="-10%" width="130%" height="130%"><feDropShadow dx="1.5" dy="1.8" stdDeviation="1" flood-color="#1c0f06" flood-opacity=".5"/></filter></defs><g filter="url(#drop)">${svg}</g></svg>`;
  return picture(page, size);
}

/* ---------- cursors: [shape, x and y of the point that clicks, what stands in where pictures are refused] ---------- */
const shape = d => `<path fill="#fff" stroke="#000" d="${d}"/>`;
const ARROW = 'M1.5 1.5v17l4-4 3 7 3-1-3-7h6z', ways = 'M3.5 16.5l5-5v3h15v-3l5 5-5 5v-3h-15v3z';
const turned = (angle, inside) => `<g transform="rotate(${angle} 16.5 16.5)">${inside}</g>`;
const glass = shape('M8.5 7.5h15v3l-6 6 6 6v3h-15v-3l6-6-6-6z') + p('#e0a32e', 'M11 11h10l-5 5zM10 25v-2l6-4 6 4v2z') + shape('M6.5 3.5h19v4h-19zM6.5 25.5h19v4h-19z') + p('#5b8be8', 'M8 5h16v1H8zM8 27h16v1H8z');
const lens = inside => line('#000', 'M19.500 19.500l9 9', 6) + line('#fff', 'M20 20l8 8', 3) + '<circle cx="12.500" cy="12.500" r="9" fill="#fff" stroke="#000" stroke-width="2"/>' + p('#000', inside);
const CURSORS = {
  arrow: [shape(ARROW), 1, 1, 'default'],
  hand: [shape('M9.5 3.5l1-1h2l1 1v8h1l1-1h1l1 1v1l1-1h1l1 1v1l1-1h1l1 1v9l-2 4v3h-10v-3l-7-9v-2l2-1 3 3z') + line('#000', 'M13.5 11v5M17.5 12v4M21.5 13v3'), 11, 2, 'pointer'],
  wait: [glass, 16, 16, 'wait'],
  working: [shape(ARROW) + `<g transform="translate(14 13) scale(.56)">${glass}</g>`, 1, 1, 'progress'],
  beam: [line('#fff', 'M11 6.5h11M11 26.5h11M16.5 7v19', 3) + line('#000', 'M12 6.5h3M18 6.5h3M12 26.5h3M18 26.5h3M16.5 7v19'), 16, 16, 'text'],
  move: [shape('M16.5 2.5l5 5h-3v7h7v-3l5 5-5 5v-3h-7v7h3l-5 5-5-5h3v-7h-7v3l-5-5 5-5v3h7v-7h-3z'), 16, 16, 'move'],
  ew: [shape(ways), 16, 16, 'ew-resize'], ns: [turned(90, shape(ways)), 16, 16, 'ns-resize'],
  nwse: [turned(45, shape(ways)), 16, 16, 'nwse-resize'], nesw: [turned(-45, shape(ways)), 16, 16, 'nesw-resize'],
  zoomin: [lens('M8 11.500h9v2h-9zM11.500 8h2v9h-2z'), 12, 12, 'zoom-in'], zoomout: [lens('M8 11.500h9v2h-9z'), 12, 12, 'zoom-out'],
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

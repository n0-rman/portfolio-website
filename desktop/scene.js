/* The wallpaper: sky, clouds, ground and grass on layers of their own, so that night can treat each one differently. */
import {reduced} from './settings.js';

const $ = s => document.querySelector(s);
const ground = $('#ground'), grass = $('#grass'), stars = $('#stars'), clouds = $('#clouds');

/* The ridge is a price line: two pullbacks on the way up, then a top. Invented; heights are shares of the screen. */
const LINE = [.30, .33, .31, .355, .40, .385, .37, .42, .475, .50, .488, .465, .49, .55, .60, .625, .61, .575, .56, .572];

let seed;
const random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const between = (a, b) => a + (b - a) * random();

function price(t) {                                     /* Catmull-Rom through LINE; t from 0 to 1 */
  const at = t * (LINE.length - 1), i = Math.min(LINE.length - 2, Math.floor(at)), f = at - i;
  const [a, b, c, d] = [-1, 0, 1, 2].map(k => LINE[Math.min(LINE.length - 1, Math.max(0, i + k))]);
  return b + f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a))) / 2;
}

/* A narrow screen shows a part of the line, so the hills keep their shape. */
const view = (w, h) => { const span = Math.min(1, w / h / 1.1), from = (1 - span) * .72; return {at: x => from + x / w * span, x: t => (t - from) / span * w}; };

const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
const rgb = (c, alpha = 1) => `rgb(${c.join(' ')} / ${alpha})`;
const SUN = [240, 222, 120], SHADE = [28, 74, 40];
const FIELDS = [[112, 158, 58], [142, 178, 72], [96, 148, 50], [176, 182, 82], [104, 156, 52], [128, 172, 60], [88, 142, 44]];

function fit(canvas, w, h) {
  const scale = Math.min(devicePixelRatio, 2);
  canvas.width = w * scale;
  canvas.height = h * scale;
  const pen = canvas.getContext('2d');
  pen.scale(scale, scale);
  return pen;
}

function drawGround(w, h) {
  const pen = fit(ground, w, h);
  seed = 7;
  /* t runs from the ridge (0) to the viewer (1): the line calms down on the way, and the land gets a roll of its own */
  const n = FIELDS.length, part = view(w, h), middle = .53 * h, reach = .6 * h, field = k => (k / n) ** 1.3;
  const edge = (x, t) => middle + reach * t + (h * (1 - price(Math.min(1, Math.max(0, part.at(x))))) - middle) * (1 - t) ** 1.25 + Math.sin(part.at(x) * 6.5 + t * 7) * h * .05 * t * (1.25 - t);
  const trace = (t, back) => { for (let i = 0; i <= w; i += 6) pen.lineTo(back ? w - i : i, edge(back ? w - i : i, t)); pen.lineTo(back ? 0 : w, edge(back ? 0 : w, t)); };

  /* far hills, pale with distance */
  for (const [level, swing, colour] of [[.36, .022, [142, 184, 158]], [.325, .03, [118, 166, 112]]]) {
    pen.fillStyle = rgb(colour);
    pen.beginPath();
    pen.moveTo(0, h);
    for (let x = 0; x <= w + 6; x += 6) pen.lineTo(x, h * (1 - level) - Math.sin(x / w * 7 + level * 40) * h * swing - Math.sin(x / w * 17) * h * .006);
    pen.lineTo(w, h);
    pen.fill();
  }

  for (let k = 0; k < n; k++) {
    const near = k / (n - 1), t0 = field(k), t1 = field(k + 1);
    /* the evening sun stands on the left: slopes that rise to the right lie in it */
    const light = pen.createLinearGradient(0, 0, w, 0);
    for (let i = 0; i <= 24; i++) {
      const x = i / 24 * w, slope = (edge(x - 40, t0) - edge(x + 40, t0)) / 80 * (1 - near * .5);
      light.addColorStop(i / 24, rgb(slope > 0 ? mix(FIELDS[k], SUN, Math.min(.4, slope * .8)) : mix(FIELDS[k], SHADE, Math.min(.42, -slope))));
    }
    pen.fillStyle = light;
    pen.beginPath();
    pen.moveTo(0, edge(0, t0));
    trace(t0);
    trace(t1 + .02, true);
    pen.fill();
    const dusk = pen.createLinearGradient(0, h * .36, 0, h);                /* and every field is a little darker towards the viewer */
    dusk.addColorStop(0, rgb(SHADE, 0));
    dusk.addColorStop(1, rgb(SHADE, .3));
    pen.fillStyle = dusk;
    pen.fill();
    /* rows */
    const rows = k % 2 ? 9 : 5;
    pen.lineWidth = .6 + near * 1.2;
    for (let r = 1; r < rows; r++) {
      pen.strokeStyle = r % 2 ? rgb(SHADE, .16) : rgb(SUN, .16);
      pen.beginPath();
      trace(t0 + (t1 - t0) * r / rows);
      pen.stroke();
    }
    pen.lineWidth = 1 + near * 2;
    pen.strokeStyle = rgb(SHADE, .3);
    pen.beginPath();
    trace(t0 + .002);
    pen.stroke();
  }

  /* grass, shorter and denser towards the ridge */
  const tufts = Math.min(14000, w * h / 90);
  for (let i = 0; i < tufts; i++) {
    const t = random() ** .8, x = random() * w, y = edge(x, t), size = 1.5 + t * 9;
    pen.strokeStyle = random() < .5 ? rgb(SUN, .06 + t * .14) : rgb(SHADE, .08 + t * .14);
    pen.lineWidth = .6 + t;
    pen.beginPath();
    pen.moveTo(x, y);
    pen.lineTo(x + between(-.3, .5) * size, y - size);
    pen.stroke();
  }

  /* poplars: a wick and a body, like candles */
  const unit = Math.max(.75, Math.min(1.3, h / 900));
  for (const [at, t, tall] of [[.285, 0, 26], [.30, .01, 40], [.317, .02, 31], [.655, .03, 34], [.67, .035, 50], [.686, .045, 38], [.703, .05, 58], [.93, .02, 30], [.945, .025, 42]]) {
    const x = part.x(at), y = edge(x, t), size = tall * unit, wide = size * .2;
    pen.fillStyle = rgb(SHADE, .3);
    pen.beginPath();
    pen.moveTo(x, y);
    pen.lineTo(x + size * 1.5, y + size * .34);
    pen.lineTo(x + size * 1.4, y + size * .5);
    pen.fill();
    pen.fillStyle = '#3d3a22';
    pen.fillRect(x - unit * .8, y - size * 1.12, unit * 1.6, size * 1.12);
    pen.fillStyle = '#2f5a26';
    pen.fillRect(x - wide / 2, y - size, wide, size * .82);
    pen.fillStyle = '#86a83f';
    pen.fillRect(x - wide / 2, y - size, wide * .36, size * .82);
  }
}

function drawStars(w, h) {
  const pen = fit(stars, w, h);
  seed = 11;
  for (let i = 0; i < w * h / 3200; i++) {
    const size = random() < .12 ? 2 : 1;
    pen.fillStyle = `rgb(${random() < .2 ? '255 236 200' : '226 236 255'} / ${between(.35, 1)})`;
    pen.fillRect(Math.round(random() * w), Math.round(random() ** 1.3 * h * .75), size, size);
  }
  const r = Math.max(22, Math.min(38, w / 34)), x = w * .46, y = h * .17;
  const halo = pen.createRadialGradient(x, y, r, x, y, r * 5);
  halo.addColorStop(0, 'rgb(190 208 255 / .28)');
  halo.addColorStop(1, 'rgb(190 208 255 / 0)');
  pen.fillStyle = halo;
  pen.fillRect(x - r * 5, y - r * 5, r * 10, r * 10);
  const disc = (dx, dy, size, colour) => { pen.fillStyle = colour; pen.beginPath(); pen.arc(x + dx * r, y + dy * r, size * r, 0, 7); pen.fill(); };
  disc(0, 0, 1, '#eef1f8');
  for (const [dx, dy, size] of [[-.35, -.3, .25], [.3, .1, .3], [-.2, .45, .17], [.42, -.42, .12], [-.62, .12, .1]]) disc(dx, dy, size, '#ccd3e4');
}

function cloud(w, h) {                                  /* many soft puffs on a flat base, then shade from below */
  const canvas = document.createElement('canvas'), pen = fit(canvas, w, h);
  for (let i = 0; i < 70; i++) {
    const t = random(), rise = Math.sin(t * Math.PI) ** .7, r = between(.1, .24) * h * (.5 + rise);
    const x = w * (.14 + t * .72), y = h * .74 - random() * rise * h * .44, puff = pen.createRadialGradient(x, y, 0, x, y, r);
    puff.addColorStop(0, 'rgb(255 255 255 / .8)');
    puff.addColorStop(.5, 'rgb(255 255 255 / .45)');
    puff.addColorStop(1, 'rgb(255 255 255 / 0)');
    pen.fillStyle = puff;
    pen.fillRect(x - r, y - r, r * 2, r * 2);
  }
  pen.globalCompositeOperation = 'source-atop';
  const shade = pen.createLinearGradient(0, h * .35, 0, h * .9);
  shade.addColorStop(0, 'rgb(255 250 236 / 0)');
  shade.addColorStop(1, 'rgb(142 164 200 / .75)');
  pen.fillStyle = shade;
  pen.fillRect(0, 0, w, h);
  canvas.style.cssText = `width:${w}px;height:${h}px`;
  return canvas;
}

function drawClouds(w, h) {
  seed = 23;
  const size = Math.max(.6, Math.min(1.2, w / 1440));
  clouds.style.setProperty('--w', w + 'px');
  clouds.replaceChildren(...[[.02, .05, 430, 150, 240], [.30, .20, 300, 96, 330], [.47, .03, 520, 170, 210], [.72, .26, 260, 80, 380], [.86, .10, 380, 130, 280]]
    .map(([x, y, cw, ch, time]) => {
      const el = cloud(cw * size, ch * size);
      el.style.top = y * h + 'px';
      el.style.setProperty('--x', x * w + 'px');
      el.style.animationDuration = time + 's';
      el.style.animationDelay = -time * (x * w + 560) / (w + 1120) + 's';       /* starts where it would stand still */
      return el;
    }));
}

/* Grass at the lower edge, bent by a wave of wind. */
let blades = [], pen;
function sow(w, h) {
  pen = fit(grass, w, h);
  seed = 5;
  blades = Array.from({length: Math.round(w / 2.4)}, () => {
    const depth = random();
    return {x: random() * w, y: h - 2 + depth * 6 - (1 - depth) * h * .45, size: 14 + depth * 26, lean: between(-.25, .35),
      colour: rgb(mix(random() < .35 ? [186, 190, 84] : [92, 146, 46], SHADE, random() * .5)), wide: 1 + depth * 1.6};
  }).sort((a, b) => a.y - b.y);
  sway(0);
}
function sway(time) {
  pen.clearRect(0, 0, grass.clientWidth, grass.clientHeight);
  for (const b of blades) {
    const wind = reduced.matches ? 0 : Math.sin(time / 1300 - b.x / 170) * .16 + Math.sin(time / 520 - b.x / 60) * .05;
    pen.strokeStyle = b.colour;
    pen.lineWidth = b.wide;
    pen.beginPath();
    pen.moveTo(b.x, b.y);
    pen.quadraticCurveTo(b.x + b.lean * b.size * .3, b.y - b.size * .6, b.x + (b.lean + wind) * b.size, b.y - b.size);
    pen.stroke();
  }
}

function draw() {
  const w = innerWidth, h = $('#scene').clientHeight;
  drawGround(w, h);
  drawStars(w, h);
  drawClouds(w, h);
  sow(w, grass.clientHeight);
}
let later;
addEventListener('resize', () => { clearTimeout(later); later = setTimeout(draw, 150); });
draw();
setInterval(() => { if (!document.hidden && !reduced.matches && !document.querySelector('.win.maximized.active')) sway(performance.now()); }, 1000 / 12);

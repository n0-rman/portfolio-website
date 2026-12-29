/* Photo Viewer: a picture in a window of its own, so that nobody has to leave the desktop to look at it closely. */
import {icon} from './art.js';
import {make, openWindow} from './windows.js';

const STEP = 1.5, MOST = 4;                                  /* up to four times its own size */

/* A small picture with its words; a click opens it. `size`: width and height, where they are known. */
export const print = (src, words, alt = words, size = []) => make('figure', {}, make('button', {className: 'print', title: 'Open in Photo Viewer', onclick: () => view(src, alt)},
  Object.assign(new Image(...size), {src, alt, loading: 'lazy'})), make('figcaption', {textContent: words}));

function view(src, name) {
  openWindow({id: 'photo-' + src, title: `${name} - Photo Viewer`, icon: 'photo', w: 800, h: 600, build(win) {
    const img = Object.assign(new Image(), {src, alt: name, draggable: false}), size = make('output', {ariaLabel: 'Size'});
    const stage = make('div', {className: 'lens', tabIndex: 0, role: 'group', ariaLabel: 'The picture. Plus and minus zoom, 0 shows all of it, arrow keys move it.'}, img);
    const tool = (to, label, key) => make('button', {className: 'btn', title: `${label} (${key})`, onclick: () => zoom(to)}, icon(to > 0 ? 'zoomin' : 'zoomout', 24), label);
    const out = tool(-1, 'Zoom out', '-'), closer = tool(1, 'Zoom in', '+');
    /* `by`: how many times larger than the whole picture fits into the window. */
    let by = 1, way = 1;
    const fit = () => Math.min(1, (stage.offsetWidth - 16) / img.naturalWidth, (stage.offsetHeight - 16) / img.naturalHeight), most = () => MOST / fit();
    function draw() {
      if (!img.naturalWidth) return;
      by = Math.min(by, most());
      img.style.width = img.naturalWidth * fit() * by + 'px';
      size.textContent = Math.round(fit() * by * 100) + '%';
      for (const [button, off] of [[out, by <= 1], [closer, by >= most()]]) {
        if (off && document.activeElement === button) stage.focus({preventScroll: true});       /* a button that is off lets go of the keyboard */
        button.disabled = off;
      }
    }
    /* Closer or farther; the place under x, y stays where it is. */
    function zoom(to, x, y) {
      const box = stage.getBoundingClientRect(), old = img.getBoundingClientRect();
      x ??= box.x + box.width / 2;
      y ??= box.y + box.height / 2;
      way = to;
      stage.classList.toggle('out', way < 0);
      by = to ? Math.max(1, by * STEP ** to) : 1;
      draw();
      const now = img.getBoundingClientRect();
      stage.scrollLeft += now.x + (x - old.x) / old.width * now.width - x;
      stage.scrollTop += now.y + (y - old.y) / old.height * now.height - y;
    }
    stage.onclick = e => zoom(way || 1, e.clientX, e.clientY);
    win.el.addEventListener('keydown', e => {
      const to = {'+': 1, '=': 1, '-': -1, 0: 0}[e.key];
      if (to === undefined || e.ctrlKey || e.metaKey || e.altKey) return;
      e.preventDefault();
      zoom(to);
    });
    const watch = new ResizeObserver(draw);
    img.onload = draw;
    win.onclose = () => watch.disconnect();
    win.body.append(stage, make('div', {className: 'tools'}, out, closer, size));
    watch.observe(stage);
  }});
}

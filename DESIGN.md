# Desktop design: a Mongolian print, with an XP desktop on it

The wallpaper is a hand-pulled print of a steppe valley; the shell over it is Windows XP Luna.
Everything is drawn here: no Microsoft assets, no downloads, no copied picture.

## Rules
- The print leads. Ink outline in a darker shade of its own colour, flat fill, sprayed grain for shade. Nothing is a perfect circle or a clean ruler line.
- What is in it: the sun and the moon with faces, a holy mountain, red cliffs, a river, an ovoo with blue khadag scarves, Bactrian camels (awake by day, asleep on the ground by night), red steppe lilies, cranes, the Seven Gods (Big Dipper).
- XP keeps its shapes: blue taskbar, green start button, beveled windows. Its blues and greys are mixed from the print's colours; the start button has Luna's own green, with the hammer pattern pressed into it. No glass, pills or emoji.
- Icons are from 2001, not from the print: seen a little from the side, lit from the top left, shaded, a thin dark edge, a soft shadow. Smooth, never pixels.
- One way to each thing. What lies on the desktop is not in the start menu. The explorer shows the same desktop, because that is what an explorer does.
- About Me is a window that is always there: it can be minimized, never closed. Nothing else opens by itself.
- The FX tool keeps its own white design in both themes; only the window around it is ours.
- Facts and texts come from the old site, word for word. What is missing is a visible [placeholder].

## Print colours (tools/paint.py, desktop/art.js)
paper `#fbf3df` · ochre `#e9a63a` · flame `#dc7024` · rust `#b8461f` · brown ink `#5a2413` · leaf `#7d9440` · pine ink `#1f4a38` · teal `#3f8f99` · deep teal ink `#17404c` · khadag blue `#2b77b0` · night `#22356e`

## Type
- Interface: Tahoma 11px (13px on phones). Reading text in windows: Tahoma 13px/1.5.
- Window titles, start menu name: Trebuchet MS bold 13px. Notepad and code: Lucida Console / Menlo 12px.

## Shell tokens
All colours are custom properties at the top of `desktop/desktop.css`, once for day and once for night.
- Raised: 1px `--hi` top/left, 1px `--lo` bottom/right. Sunken: the same, swapped.
- Window: 3px frame, top corners 7px, bottom corners square. Title bar 28px (40px on phones).
- Taskbar 30px at the bottom (44px on phones). Icons run down from the top left. About sits top right.

## Motion
- Title bar zooms to its taskbar button in 200ms. Clouds drift slowly; nothing else in the wallpaper moves.
- Day to night: 600ms crossfade, the sun sinks and the moon rises. `prefers-reduced-motion`: instant and still.

## Sound (off until it is switched on)
- Bell, piano, pad and a rush of air in a small room, made in the browser. Own notes from the five-note scale D E F# A B.
- Never the Windows sounds or their melodies: Microsoft does not allow the use of its product sounds without permission.

## Files
- `tools/paint.py` paints `desktop/art/*.webp` (needs Chrome and Pillow, only when the picture changes)
- `desktop.html` page and wallpaper layers, `desktop/desktop.css` look, `art.js` icons and cursors
- `windows.js` window manager, `apps.js` the one list of programs and what is in them, `main.js` icons, start menu, tray
- `settings.js` theme and sound, `game.js` Layer Shift; `docs/cv.html` source of the PDF

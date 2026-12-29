# Desktop design: a Mongolian print, with an XP desktop on it

The wallpaper is a hand-pulled print of a steppe valley; the shell over it is Windows XP Luna.
Everything is drawn here: no Microsoft assets, no downloads, no copied picture.

## Rules
- The print leads. Ink outline in a darker shade of its own colour, flat fill, sprayed grain for shade. Nothing is a perfect circle or a clean ruler line.
- What is in it: the sun and the moon with faces, a holy mountain among sharp peaks in violet, indigo, crimson, gold and bone, fresh green mounds with the sun on their tops, a river, an ovoo with blue khadag scarves, Bactrian camels, red saraana lilies, cranes, the Seven Gods (Big Dipper), and a camp by the river: a ger, an uher tereg (ox cart), and an aduunii zogsool, posts on ground the horses have eaten bare.
- It is lived in. By day men put up the ger, once per visit; then women wash, go milking, come back with full buckets, and children play, round and round. By night all sleep, the camels too, and the ger is lit.
- XP keeps its shapes: blue taskbar, green start button, beveled windows. Its blues and greys are mixed from the print's colours; the start button has Luna's own green, with the hammer pattern pressed into it. No glass, pills or emoji.
- Icons are from 2001, not from the print: seen a little from the side, lit from the top left, shaded, a thin dark edge, a soft shadow. Smooth, never pixels.
- The print is finished: its pictures are locked by a test. Seasons or weather, if they come, are a layer above it.
- One way to each thing. What lies on the desktop is not in the start menu; contact is in About Me and nowhere else. Projects leads to the FX tool, Games to the games. The explorer shows the same desktop, because that is what an explorer does.
- About Me is a window that is always there: it can be minimized, never closed. Nothing else opens by itself.
- The FX tool keeps its own white design in both themes; only the window around it is ours.
- Facts and texts come from the old site, word for word. What is missing is a visible [placeholder]; the owner fills it in under start > My details, which exists only on their own computer.

## Print colours (tools/paint.py, desktop/art.js)
paper `#fbf3df` · ochre `#e9a63a` · flame `#dc7024` · rust `#b8461f` · brown ink `#5a2413` · leaf `#7d9440` · pine ink `#1f4a38` · teal `#3f8f99` · deep teal ink `#17404c` · khadag blue `#2b77b0` · night `#22356e`

## Type
- Interface: Tahoma 11px (13px on phones). Reading text in windows: Tahoma 13px/1.5.
- The owner's name in Mongolian script runs down the edge of the start menu, once. It is a picture (`art/name.webp`), so no font has to load.
- Window titles, start menu name: Trebuchet MS bold 13px. Notepad and code: Lucida Console / Menlo 12px.

## Shell tokens
All colours are custom properties at the top of `desktop/desktop.css`, once for day and once for night.
- Raised: 1px `--hi` top/left, 1px `--lo` bottom/right. Sunken: the same, swapped.
- Window: 3px frame, top corners 7px, bottom corners square. Title bar 28px (40px on phones).
- Taskbar 30px at the bottom (44px on phones). Icons run down from the top left. About sits top right.

## Keyboard
- Arrow keys walk over icons and lists as they lie on the screen, Enter opens. The icon in a title bar holds the window menu: Move and Size with the arrows, Enter keeps, Escape puts back.

## Motion
- Title bar zooms to its taskbar button in 200ms. Clouds and cranes drift, the sun's flames turn, the river flows, a herd of horses gallops from one side of the screen to the other and splashes through it, khadag and lilies wave.
- The wind is small: a pale streak runs along a wave somewhere in the sky, lifts in a curl and is gone; all winds blow the same way and now and then turn together (`scene.js`). It is the only thing here that is not a painted picture.
- Whoever works or walks is a film of eight frames, set in steps, so it looks printed and not animated by a computer.
- Day to night: 600ms crossfade, the sun sinks and the moon rises. `prefers-reduced-motion`: instant and still.

## Sound (off until it is switched on)
- In the manner of Windows 7: soft glass that swells, wide in the room, gone after half a second. Made in the browser, own notes from the five-note scale D E F# A B. In the race hooves drum on turf, never twice the same, and what is won is played on the morin khuur. That game asks for sound with its own button.
- Never the Windows sounds or their melodies: Microsoft does not allow the use of its product sounds without permission.

## The games and My Ger
- The same print as the wallpaper: ink line, flat colour, sprayed shade, edges cut with a knife. No 3D, no gloss. In Grandma's Aaruul colour is flavour (white aarts, blue blueberry, orange sea buckthorn) and the four patterns follow real aaruul moulds.
- The Naadam race runs through the valley of the wallpaper: peaks, mounds, open grass, no track. Riders wear helmet and vest, horses a trimmed mane and a tied tail, as at a real Naadam; nobody falls and nobody hits a horse. Each of the five races has its own light. What is dark and low is in the way, what is bright and upright is worth fetching. The archery stands in the same valley: a row of plaited surs with a red middle, blunt arrows, judges who sing uukhai. The ger is built as it really is: door, walls, inner rope, crown, poles, felt, cover, ropes; every part is painted where it stands. The land of Steppe Explorer is no rectangle: `EDGE` in `tools/steppe.py` is its rim, and mountains stand around it, each in front of the foot of the next, and the reindeer live in the snow beyond a narrow ridge.
- In My Ger one stands at the door and looks north: morin khuur and airag in the west, the hoimor at the back, books in the east, the stove in the middle. What can be touched is a button with its own picture, and answers when it is looked at; it leads to a sheet of paper in front of the room (the laptop to Projects), four hidden things only play. The light of the crown wanders with the hour, by night there is the fire.

## Date and time
- Follows the visitor's computer; Settings can leave day and night to it (night from 20 to 6). The address lookup (get.geojs.io) runs only after they tick the box, because it shows their IP address to another company.

## Files
- `tools/paint.py` paints the land, `tools/camp.py` the camp and its people, `tools/ger.py` Grandma's Aaruul, `tools/room.py` My Ger, `tools/race_*.py` the race, `tools/archery.py` the archery, `tools/build.py` the ger that one builds; all into `desktop/art/` (needs Chrome, Pillow, only when a picture changes)
- `index.html` page and wallpaper layers, `desktop/desktop.css` look, `art.js` icons and cursors
- `scene.js` who is in the wallpaper and when, `windows.js` window manager, `apps.js` the one list of programs and the small ones, `projects.js` Projects and the FX tool's window, `viewer.js` Photo Viewer, `main.js` icons, start menu, tray
- `settings.js` theme and sound, `clock.js` tray clock and Date and Time, `game.js` Grandma's Aaruul, `games/race/`, `archery/`, `build/`, `steppe/` and `khuur/` (`rules.js` without a page, `view.js` draws it), `games/stage.js` what games share, `ger.js` My Ger, `progress.js` best scores and finds
- `server.py` serves the site and hands everything under `/fx/` to the FX tools, which are a program of their own (fx-strategy-builder)
- `docs/steppe_plan.md` what gets built next, and what is still needed for it
- `details.js` and `tools/details.py` what the owner fills in: `desktop/details.json` and `desktop/photos/` (never in Git), printed through `docs/cv.html` into the PDF

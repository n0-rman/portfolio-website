# Desktop design: "Desk in use"

You sit down at Altanbagana's PC while work is open. Faithful XP Luna, personal and busy, late afternoon.
Everything is drawn here: no Microsoft assets, no downloads.

## Rules
- XP first. No glass, no soft shadows, no pills, no emoji, no gradient that Luna did not have.
- The wallpaper's ridge is a smoothed price line; the fields below it repeat the line as bands. The poplars are candlesticks.
- About and the project window start open and overlapping. On phones no window opens by itself.
- The two FX tools keep their own white design in both themes; only the window around them is ours.
- Facts and texts come from the old site, word for word. What is missing is a visible [placeholder].

## Type
- Interface: Tahoma 11px (13px on phones). Reading text in windows: Tahoma 13px/1.5.
- Window titles, start menu name: Trebuchet MS bold 13px. Notepad and code: Lucida Console / Menlo 12px.

## Tokens (CSS custom properties in desktop/desktop.css)
| token | day | night |
|---|---|---|
| `--face` window face | `#ece9d8` | `#2a2f3d` |
| `--field` text areas | `#ffffff` | `#191d28` |
| `--ink` / `--dim` | `#000000` / `#5c5a4e` | `#e4e8f2` / `#a2abc0` |
| `--title` active | `#0055e5` | `#23407f` |
| `--title-off` | `#7a96df` | `#3a4357` |
| `--frame` | `#0831d9` | `#14285a` |
| `--bar` taskbar | `#245edc` | `#16264f` |
| `--go` start button | `#3c873c` | `#2b5f33` |
| `--pick` selection | `#316ac5` | `#3f66ad` |
| `--link` | `#0b3fb5` | `#8fb4ff` |

## Bevels
- Raised: 1px `--hi` top/left, 1px `--lo` bottom/right. Sunken: the same, swapped. Buttons: 1px `#003c74`, radius 3px (Luna).
- Window: 3px frame, top corners 7px, bottom corners square. Title bar 28px (40px on phones).

## Layout
- Taskbar 30px at the bottom (44px on phones). Icons run down from the top left, 76px cells. About sits top right.
- Icons are drawn as hard-edged SVG on a 32px grid and set into real pixels at start (desktop/art.js).

## Motion
- Title bar zooms to its taskbar button in 200ms. Clouds drift, the grass moves at 12 frames a second.
- Day to night: 600ms crossfade. `prefers-reduced-motion`: everything is instant and still.

## Files
- `desktop.html` page, `desktop/desktop.css` look, `art.js` icons and cursors, `scene.js` wallpaper
- `windows.js` window manager, `apps.js` the one list of programs and what is in them, `main.js` icons, start menu, tray
- `settings.js` theme and sound, `game.js` Layer Shift; `docs/cv.html` source of the PDF

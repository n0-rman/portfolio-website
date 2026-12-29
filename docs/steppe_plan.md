# The Digital Steppe: plan

A Windows XP desktop that stands somewhere in the Mongolian steppe. This is an extension of what is there, not a redesign.
How things look is in `DESIGN.md`; this file says what gets built, in which order, and what is still needed for it.

## What the audit found
- **Stack:** plain HTML, CSS and JavaScript modules, no build step, no dependency in the browser. Python paints the pictures and serves the page. It stays that way.
- **Good, and kept:** one list of programs (`APPS` in `desktop/apps.js`) that the desktop, the explorer and the start menu read; one window manager (`desktop/windows.js`) for every window; colours as tokens; 26 tests in a real browser.
- **Numbers:** 3.3 MB at the first visit, 60 pictures a second with everything in the wallpaper moving, nothing loaded from another company.
- **Weak spots:** windows could not be moved or sized without a mouse (phase 2); icons were reached only with Tab (phase 2); `apps.js` was becoming a place for everything (phase 2: each program gets a file of its own); the game holds rules and pictures in one file (phase 4: rules apart, so that they can be tested without a screen); the FX tool works only next to its Python server, so visitors of a public website cannot start it (see "Open").

## Rules for everything that follows
- **The wallpaper is finished.** Its pictures are locked by a test (`test_the_wallpaper_is_not_touched`). Seasons, if they come, are a layer above it and off by default. On 28 December 2026 the owner had the mountains, mounds and wind redrawn; the new pictures are the locked ones now.
- An icon appears on the desktop only when its program works. No "coming soon".
- One way to each thing: what lies on the desktop is not in the start menu. The terminal and the ger are the two exceptions, because leading elsewhere is what they are for.
- New programs load when they are opened, not at the start.
- Sound stays off until the visitor switches it on. Scores and discoveries stay in the visitor's browser.
- Facts come from the owner. What is missing shows as a yellow [placeholder] that leads to its field in "My details".

## Phases
| | What | Pictures it learns from, and what for |
|---|---|---|
| 1 | Audit, this plan | all, sorted below |
| 2 | Desktop: Projects, Games, window menu, arrow keys, day and night by the clock, Mongolian script in the start menu | XP "My Computer": blue pane with groups, headings with a fading rule |
| 3 | My Ger (built; waits for the owner's photos and texts) | The two interiors: hearth in the middle, two pillars, hoimor at the back, beds left and right, orange furniture with knots. Pixel room: many small objects, each readable at a glance. Morin khuur: trapezoid body, horse head, two strings. Khadag: woven knots, fringe |
| 4a | Naadam horse race (built) | Race photo: child riders, open grass, no rails, bright shirts. Pixel race: layers that pass at different speeds. Horse sheet: only the order of the legs in a gallop |
| 4b | Archery (built) | Archers: deel, pointed hat, short curved bow. Bow game: power and angle shown while pulling, dotted flight path |
| 4c | Build a Ger (built) | Assembly photo and ger photo: lattice, door, crown on its pillars, roof poles, felt, cover, ropes |
| 4d | Steppe Explorer (built; in the print of the wallpaper, not in pixels; 18 places, 10 rare animals) | River from the air: one winding river, few trees, gers in groups. Village map: paths and water readable from above |
| 4e | Morin khuur rhythm game (built) | Morin khuur: horse head, trapezoid body, two strings; four melodies of our own, in four gaits |
| 5 | Terminal, Library, Radio, Guestbook | XP window; caravan painting for the Library |
| 6 | About, journey, education, CV, project texts | none, it is about words |
| 7 | Achievements, seasons, polish, speed, phones | Khadag: in Mongolia it is given to honour somebody, so an achievement is a khadag. Deel: gold braid and knot buttons as an edge. Carpet band: borders |

The Soyombo is a state symbol. It appears once, in its right proportions, never as a button, never bent or recoloured for decoration.
The Buddhist signs on the carpet and the khadag are treated the same way: where they belong, not as wallpaper.
No picture of the reference library is copied, traced or shipped.

## How a game is built (from phase 4 on)
- `desktop/games/<name>/rules.js`: state and `step(state, input, seconds)`, no page, no clock, no chance that cannot be repeated.
- `desktop/games/<name>/view.js`: draws the state and reads keys, mouse and fingers.
- `desktop/games/stage.js`: what all share: the loop, pause when the window is away, start and end posters, best score.

## Needed from the owner
- **Phase 3:** photos of Mongolia for the crown, the only window of a ger; the way from Mongolia to Germany (places, years); what stands on the shelf; the music. All of it is written into start > My details.
- **Phase 5:** where the guestbook may keep messages (see "Open").
- **Phase 6:** education, experience, skills, what they did in each project.
- **Now:** whether the name in Mongolian script in the start menu is spelled right.

## Open
- **Guestbook:** a public website needs a place to store messages, somebody who removes bad ones, and a paragraph in the privacy text. Nothing is built before that is decided.
- **FX tool for visitors:** screenshots, or a server that somebody pays for.
- **Seasons, more characters in the script:** after phase 6.

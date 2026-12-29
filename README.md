# My portfolio website

A portfolio website I created for myself. The whole site is one desktop from the Windows XP days, standing somewhere in the steppe of Mongolia, the country I come from.

![The desktop by day](desktop/steppe-day.webp)

## What is on it

- **About Me**: who I am and how to reach me.
- **Projects**: what I have built, with pictures.
- **My Ger**: a room to look around in, with things to discover.
- **Games**: six small ones, from a Naadam horse race to playing the morin khuur.
- **Settings**: light, dark or by the clock. At night the steppe goes to sleep.

Windows can be moved, resized, minimized and maximized, and it works on a phone too.

## Start it

You only need Python 3:

```bash
python3 server.py
```

Then open <http://localhost:8001>.

The FX Forecaster / Backtester under Projects is a program of its own, [fx-strategy-builder](https://github.com/n0-rman/fx-strategy-builder). Start it as well if you want to open it. Everything else works without it.

## How it is made

Plain HTML, CSS and JavaScript, with no framework and no build step. The wallpaper, icons and games are drawn in code with Python and SVG, and the sounds are made in the browser. How it should look is written down in [DESIGN.md](DESIGN.md).

To run the tests (they need Google Chrome):

```bash
pip install -r requirements-dev.txt
python3 -m pytest
```

© 2026 Altanbagana. All rights reserved. Windows XP is a trademark of Microsoft; this site has nothing to do with Microsoft.

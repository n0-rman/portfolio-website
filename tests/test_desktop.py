"""The desktop in a real browser: a real mouse and a real finger, on the real server with a stand-in for the model."""
import hashlib, json, re, time
from pathlib import Path

import pytest

from tests.browser import CHROME, Chrome
from tests.test_page import prices, site  # noqa: F401  (fixtures)
from tools import details

ROOT = Path(__file__).resolve().parent.parent

pytestmark = [pytest.mark.browser, pytest.mark.skipif(not CHROME, reason="needs Google Chrome")]
ICONS = "[...document.querySelectorAll('#icons .item')]"
FX = "FX Forecaster / Backtester"
GAME, RACE, ARCHERY = "Grandma\u2019s Aaruul", "Naadam Horse Race", "Naadam Archery"
BUILD = "Build a Ger"
DESKTOP = ["Computer", "My Ger", "Projects", "Games", "CV_Altanbagana.pdf", "Recycle Bin"]
ABOUT = ("Hello welcome and here is my portfolio, I am Altanbagana and I am interested in Economics, Programming / Development "
         "and AI. I am 18 and I would love to work with you!")
RECT = "(r => [r.x, r.y, r.width, r.height])({}.getBoundingClientRect())"


@pytest.fixture(scope="module")
def browser():
    chrome = Chrome()
    yield chrome
    chrome.close()


@pytest.fixture(autouse=True)
def nothing_filled_in(monkeypatch, tmp_path):
    """The owner's own details are neither shown to the tests nor written over by them."""
    monkeypatch.setattr(details, "FILE", tmp_path / "details.json")
    monkeypatch.setattr(details, "CV", tmp_path / "printed.pdf")
    monkeypatch.setattr(details, "PHOTOS", tmp_path / "photos")


def arrive(browser, site, width=1440, height=900, phone=False, calm=True):  # noqa: F811
    browser.resize(width, height, phone)
    browser.calm(calm)
    browser.open(site)                                      # any page of the site, to empty what an earlier test left
    browser.js("sessionStorage.clear(); localStorage.clear()")
    browser.open("about:blank")
    browser.open(site.replace("forecast.html", "desktop.html"))
    browser.until("document.querySelector('#clock span').textContent")


@pytest.fixture
def desk(browser, site):  # noqa: F811
    arrive(browser, site)
    yield browser
    assert browser.errors() == []


@pytest.fixture
def phone(browser, site):  # noqa: F811
    arrive(browser, site, 390, 844, phone=True)
    yield browser
    assert browser.errors() == []


def middle(page, element):
    x, y, w, h = page.js(RECT.format(element))
    return x + w / 2, y + h / 2


def mouse(page, kind, x, y, count=1):
    page.ask("Input.dispatchMouseEvent", type="mouse" + kind, x=x, y=y, button="left", buttons=int(kind != "Released"),
             clickCount=count)


def click(page, element, times=1):
    x, y = middle(page, element)
    for count in range(1, times + 1):
        mouse(page, "Pressed", x, y, count)
        mouse(page, "Released", x, y, count)


def tap(page, element):
    x, y = middle(page, element)
    page.ask("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x, "y": y}])
    page.ask("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])


def drag(page, x, y, dx, dy):
    mouse(page, "Pressed", x, y)
    for part in (.5, 1):
        mouse(page, "Moved", x + dx * part, y + dy * part)
    mouse(page, "Released", x + dx, y + dy)


def icon(name):
    return f"{ICONS}.find(b => b.textContent === {json.dumps(name)})"


def menu(page, name):
    page.click("#start-button")
    page.js(f"[...document.querySelectorAll('#start .entry')].find(b => b.textContent === {json.dumps(name)}).click()")


def win(title):
    return f"[...document.querySelectorAll('.win')].find(w => w.querySelector('h2').textContent === {json.dumps(title)})"


def box(page, title):
    return page.js(RECT.format(win(title)))


def titles(page):
    return page.js("[...document.querySelectorAll('.win h2')].map(h => h.textContent)")


def task(title):
    return f"[...document.querySelectorAll('.task')].find(b => b.textContent === {json.dumps(title)})"


def button(title, label):
    return f"[...{win(title)}.querySelectorAll('button')].find(b => b.textContent === {json.dumps(label)})"


def shown(page, title):
    return page.js(f"{win(title)}.checkVisibility({{visibilityProperty: true}})")


def names(page, selector):
    return page.js(f"[...document.querySelectorAll({json.dumps(selector)})].map(e => e.textContent)")


def test_only_about_me_is_open_at_start(desk):
    assert desk.js("[document.documentElement.scrollHeight, document.documentElement.scrollWidth, scrollY]") == [900, 1440, 0]
    parts = "['.land', '#icons', '.win.pinned', '#taskbar', '#start-button', '#clock']"
    assert desk.js(f"{parts}.filter(s => !document.querySelector(s).checkVisibility())") == []
    assert titles(desk) == ["About Me"]
    assert names(desk, ".task") == ["About Me"]
    assert desk.js("document.querySelector('.about p').textContent") == ABOUT
    assert desk.js("document.querySelector('.about img').getAttribute('src')") == "me.webp"
    x, y, w, _ = box(desk, "About Me")
    assert (x, y, w) == (1440 - 290 - 24, 22, 290)


def test_about_me_can_be_minimized_but_never_lost(desk):
    caps = desk.js(f"[...{win('About Me')}.querySelectorAll('.title button')].map(b => b.ariaLabel)")
    assert caps == ["Window menu", "Minimize"]
    assert desk.js(f"{win('About Me')}.querySelectorAll('.edge').length") == 0
    x, y, w, h = box(desk, "About Me")
    drag(desk, x + 60, y + 12, -90, 100)                     # it moves like any window
    assert box(desk, "About Me") == [x - 90, y + 100, w, h]
    click(desk, f"{win('About Me')}.querySelector('h2')", 2)  # a double click does not maximize it
    for kind in ("keyDown", "keyUp"):
        desk.ask("Input.dispatchKeyEvent", type=kind, key="Escape", code="Escape", windowsVirtualKeyCode=27)
    assert box(desk, "About Me") == [x - 90, y + 100, w, h] and shown(desk, "About Me")
    click(desk, f"{win('About Me')}.querySelector('.min')")
    assert not shown(desk, "About Me")
    click(desk, task("About Me"))
    assert shown(desk, "About Me")
    click(desk, task("About Me"))                            # its button also puts it away
    assert not shown(desk, "About Me")
    click(desk, task("About Me"))
    assert shown(desk, "About Me") and titles(desk) == ["About Me"]


def test_every_thing_is_reachable_from_one_place(desk):
    assert names(desk, "#icons .item") == DESKTOP
    click(desk, "document.querySelector('#start-button')")
    entries = names(desk, "#start .entry")
    assert entries == ["Settings", "Impressum", "Datenschutz", "My details"]
    assert not set(entries) & set(DESKTOP) and "About Me" not in entries + DESKTOP
    assert desk.js("document.querySelectorAll('#tray button').length") == 1


def test_windows(desk):
    click(desk, icon("Projects"), 2)
    x, y, w, h = box(desk, "Projects")
    assert (w, h) == (620, 480)
    drag(desk, x + 200, y + 12, 100, 60)                     # not over the icons
    assert box(desk, "Projects") == [x + 100, y + 60, w, h]
    x, y = x + 100, y + 60
    drag(desk, x + w - 1, y + h - 1, 40, 30)                 # each corner moves its own two sides
    assert box(desk, "Projects") == [x, y, w + 40, h + 30]
    drag(desk, x + 1, y + 200, -20, 0)
    assert box(desk, "Projects") == [x - 20, y, w + 60, h + 30]
    drag(desk, x + 200, y - 1, 0, -25)
    assert box(desk, "Projects") == [x - 20, y - 25, w + 60, h + 55]
    shape = box(desk, "Projects")

    click(desk, icon("Recycle Bin"), 2)
    assert titles(desk) == ["About Me", "Projects", "Recycle Bin"]
    above = f"+{win('Recycle Bin')}.style.zIndex > +{win('Projects')}.style.zIndex"
    assert desk.js(above)
    x, y, w, h = shape
    drag(desk, x + 4, y + h - 40, 0, 0)                      # a press on the one behind brings it to the front
    assert not desk.js(above)
    assert desk.js("[...document.querySelectorAll('.task')].map(b => [b.textContent, b.getAttribute('aria-pressed')])") == [
        ["About Me", "false"], ["Projects", "true"], ["Recycle Bin", "false"]]

    click(desk, f"{win('Projects')}.querySelector('.max')")
    assert box(desk, "Projects") == [0, 0, 1440, 870]                # everything but the taskbar
    click(desk, f"{win('Projects')}.querySelector('.max')")
    assert box(desk, "Projects") == shape
    click(desk, f"{win('Projects')}.querySelector('.min')")
    assert not shown(desk, "Projects")
    assert desk.js(f"{win('Recycle Bin')}.classList.contains('active')")
    click(desk, task("Projects"))
    assert box(desk, "Projects") == shape
    click(desk, f"{win('Projects')}.querySelector('.close')")
    assert titles(desk) == ["About Me", "Recycle Bin"]
    assert names(desk, ".task") == ["About Me", "Recycle Bin"]


def test_the_explorer_shows_the_desktop(desk):
    click(desk, icon("Computer"), 2)
    files = "[...document.querySelectorAll('.files .item')]"
    assert desk.js("document.querySelector('.address').textContent") == "C:\\user\\altanbagana\\desktop\\"
    assert desk.js(f"{files}.map(b => b.textContent)") == [name for name in DESKTOP if name != "Computer"]
    click(desk, f"{files}.find(b => b.textContent === 'Recycle Bin')", 2)
    assert titles(desk) == ["About Me", "Computer", "Recycle Bin"]
    desk.js(f"{win('Recycle Bin')}.querySelector('.close').click()")
    for _ in range(3):
        desk.js("document.querySelector('.tools .btn').click()")
    assert desk.js("document.querySelector('.address').textContent") == "C:\\"
    assert desk.js(f"[{files}[0].textContent, document.querySelector('.tools .btn').disabled]") == ["user", True]


def test_the_recycle_bin_does_nothing(desk):
    click(desk, icon("Recycle Bin"), 2)
    body = f"{win('Recycle Bin')}.querySelector('.body')"
    assert desk.js(f"[{body}.textContent, {body}.querySelectorAll('button, input, a').length]") == ["Full of scrapped ideas.", 0]


def test_contact_is_in_about_me(desk):
    links = "[...document.querySelectorAll('.about a')].map(a => [a.textContent, a.href.replace(/:.*@/, ':'), a.target])"
    assert desk.js(links) == [
        ["Gmail", "mailto:gmail.com", ""], ["Instagram", "https://www.instagram.com/altabishee/", "_blank"],
        ["GitHub", "https://github.com/n0-rman", "_blank"],
        ["LinkedIn", "https://www.linkedin.com/in/altanbagana-batmunkh-42a560449/", "_blank"]]


PICTURES = "peaks land land-tall land-small river river-tall flames sun moon stars spray cloud-1 cloud-2 cloud-3 cranes khadag " \
    "lily-1 lily-2 lily-3 camel camel-asleep camel-2 camel-2-asleep z"


def test_the_wallpaper_is_not_touched():
    """The owner has called it finished. Whoever paints a layer again has to mean it, and change this number."""
    art = ROOT / "desktop" / "art"
    files = [art / f"{name}.webp" for name in PICTURES.split()] + sorted((art / "camp").glob("*.webp"))
    assert len(files) == 44
    assert hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()[:16] == "0d1a2680f26c60a2"


def test_the_wind_winds_itself_up_and_starts_again_elsewhere(browser, site):  # noqa: F811
    arrive(browser, site, calm=False)
    assert browser.js("document.querySelectorAll('#scene .wind').length") == 6
    browser.js("""window.places = () => [...document.querySelectorAll('#scene .wind')]
            .map(w => [parseFloat(w.style.left), parseFloat(w.style.top)]);
        window.before = places();
        document.querySelectorAll('.wind path').forEach(p => p.getAnimations().forEach(a => a.finish()))""")
    browser.until("places().length === 6 && places().every((p, i) => p[0] !== before[i][0])")
    assert browser.js("places().every(([x, y]) => x >= 2 && x <= 86 && y >= 3 && y <= 34)")       # in the sky, not on the land
    assert browser.errors() == []


def test_the_wind_turns_for_all_at_once(browser, site):  # noqa: F811
    arrive(browser, site, calm=False)
    seen = browser.js("""(async () => {
        const ways = [], west = () => document.querySelector('#scene').classList.contains('west');
        for (let n = 0; n < 300 && ways.length < 40; n++) {
            const winds = [...document.querySelectorAll('.wind')];
            ways.push([west(), new Set(winds.map(w => getComputedStyle(w).transform)).size, winds.length]);
            winds.forEach(w => w.lastElementChild.getAnimations().forEach(a => a.finish()));
            await new Promise(done => setTimeout(done, 40));
        }
        return ways; })()""")
    assert {way for way, _, _ in seen} == {True, False} and all(ways == 1 and many <= 6 for _, ways, many in seen)
    assert "matrix(-1" in browser.js("""document.querySelector('#scene').classList.add('west'),
        document.querySelector('.day .khadag').style.transition = 'none',
        getComputedStyle(document.querySelector('.day .khadag')).transform""")
    assert browser.errors() == []


@pytest.mark.parametrize("size", [(1440, 900), (390, 844), (2200, 900)])
def test_the_horses_come_from_outside_and_leave_the_screen(browser, site, size):  # noqa: F811
    arrive(browser, site, *size, phone=size[0] < 500, calm=False)
    seen = browser.js("""(() => {
        const films = [...document.querySelectorAll('.day .gallop')], runs = films.map(f => f.getAnimations()[0]);
        const at = ms => { runs.forEach(a => { a.pause(); a.currentTime = ms; });
            return films.map(f => f.getBoundingClientRect()).map(r => [r.left, r.right]); };
        const {delay, duration} = runs[0].effect.getTiming(), first = at(0), last = at(delay + duration * .47);
        return {first, last, half: at(delay + duration * .25)}; })()""")
    assert all(left >= size[0] for left, _ in seen["first"]) and all(right <= 0 for _, right in seen["last"])
    assert seen["half"][0] == seen["half"][1]                    # the splashes stay with the hooves


def test_no_layer_needs_the_browser_to_blend_it():
    assert not re.search(r"mix-blend-mode *: *[a-z]", (ROOT / "desktop/desktop.css").read_text())  # Safari loses what lies behind


def test_at_night_the_cows_sleep_too(desk):
    herds = "['day', 'night'].map(time => document.querySelector(`.${time} .herd`).getAttribute('src').split('/').pop())"
    assert desk.js(herds) == ["herd.webp", "herd-asleep.webp"]


def test_a_screenshot_opens_in_the_photo_viewer(desk):
    click(desk, icon("Projects"), 2)
    desk.js("document.querySelector('.print').scrollIntoView()")
    assert desk.js("[...document.querySelectorAll('.read a')].length") == 0                 # nothing leads out of the desktop
    click(desk, "document.querySelector('.print')")
    title = "Forecaster, on invented prices - Photo Viewer"
    assert titles(desk) == ["About Me", "Projects", title]
    size, picture = "document.querySelector('.lens + .tools output').textContent", "document.querySelector('.lens img')"
    desk.until(size)
    before, whole = desk.js(size), box(desk, title)
    assert desk.js("document.querySelector('.lens + .tools .btn').disabled") is True         # all of it is seen: no smaller
    x, y, w, h = desk.js(RECT.format(picture))
    assert whole[0] <= x and x + w <= whole[0] + whole[2] and h < whole[3]
    point = [x + w * .25, y + h * .3]
    for kind in ("Pressed", "Released"):
        mouse(desk, kind, *point)
    a, b, c, d = desk.js(RECT.format(picture))
    assert c == pytest.approx(w * 1.5, rel=.01) and [(point[0] - a) / c, (point[1] - b) / d] == pytest.approx([.25, .3], abs=.03)
    click(desk, "document.querySelector('.lens + .tools .btn')")
    assert desk.js(size) == before and desk.js("document.querySelector('.lens').className") == "lens out"
    for _ in range(12):
        press(desk, "+")
    assert desk.js(size) == "400%"
    press(desk, "0")
    assert desk.js(size) == before
    for kind in ("Pressed", "Released"):  # the glass is still the one that enlarges
        mouse(desk, kind, *point)
    assert desk.js(size) != before


def test_nothing_moves_for_who_wants_no_motion(desk):
    assert desk.js("document.getAnimations().length") == 0
    drawn = """[...document.querySelectorAll('.wind path')].map(p => getComputedStyle(p))
        .filter(p => parseFloat(p.strokeDashoffset) <= parseFloat(p.strokeDasharray)).length"""
    assert desk.js(drawn) == 0                               # no half a wind that stands still in the sky


KEYS = {" ": 32, "Enter": 13, "Escape": 27, "ArrowLeft": 37, "ArrowUp": 38, "ArrowRight": 39, "ArrowDown": 40, "0": 48, "+": 187}


def press(page, *keys):
    for key in keys:
        for kind in ("keyDown", "keyUp"):
            text = "\r" if key == "Enter" and kind == "keyDown" else ""
            page.ask("Input.dispatchKeyEvent", type=kind, key=key, code=key, text=text, windowsVirtualKeyCode=KEYS[key])


FOCUS = "document.activeElement.textContent"


def test_the_desktop_works_with_the_keyboard_alone(desk):
    desk.js(f"{ICONS}[0].focus()")
    press(desk, "ArrowDown", "ArrowDown", "ArrowDown", "ArrowUp")
    assert desk.js(FOCUS) == "Projects"
    press(desk, "Enter")
    assert titles(desk) == ["About Me", "Projects"]
    desk.js("document.querySelector('.link').focus()")
    press(desk, "ArrowDown", "Enter")
    assert desk.js("document.querySelector('.read header h3').textContent") == "This desktop"

    menu_button = f"{win('Projects')}.querySelector('.system')"
    x, y, w, h = box(desk, "Projects")
    desk.js(f"{menu_button}.click()")
    assert names(desk, ".window-menu .entry") == ["Restore", "Move", "Size", "Minimize", "Maximize", "Close"]
    assert desk.js(FOCUS) == "Move"                          # Restore has nothing to do
    press(desk, "Enter", "ArrowRight", "ArrowDown", "ArrowDown", "Enter")
    assert box(desk, "Projects") == [x + 16, y + 32, w, h]
    desk.js(f"{menu_button}.click()")
    press(desk, "ArrowDown", "Enter", "ArrowRight", "ArrowUp", "Enter")
    assert box(desk, "Projects") == [x + 16, y + 32, w + 16, h - 16]
    desk.js(f"{menu_button}.click()")
    press(desk, "Enter", "ArrowLeft", "Escape")               # Escape puts it back
    assert box(desk, "Projects") == [x + 16, y + 32, w + 16, h - 16]
    desk.js(f"{menu_button}.click()")
    press(desk, "ArrowUp", "ArrowDown", "ArrowDown", "ArrowDown", "ArrowDown", "Enter")
    assert titles(desk) == ["About Me"]
    assert desk.js("document.querySelectorAll('.window-menu').length") == 0
    desk.js(f"{win('About Me')}.querySelector('.system').click()")
    assert names(desk, ".window-menu .entry") == ["Move", "Minimize"]
    press(desk, "Escape")
    desk.until("!document.querySelector('.window-menu')")


def test_the_tip_goes_at_the_first_press(desk):
    desk.until("document.querySelector('#tip')", 5)
    assert desk.js("document.querySelector('#tip p').textContent") == "Double-click an icon to open it."
    drag(desk, 700, 400, 0, 0)
    assert not desk.js("document.querySelector('#tip')")


CHOSEN = "[...document.querySelectorAll('.control input:checked')].map(i => i.parentElement.textContent)"


def test_settings_survive_a_reload(desk, site):  # noqa: F811
    assert desk.js("[document.documentElement.dataset.theme, localStorage.length]") == ["light", 0]
    menu(desk, "Settings")
    assert desk.js(CHOSEN) == ["Light", "Off"]
    click(desk, "[...document.querySelectorAll('.choice')].find(c => c.textContent === 'Dark')")
    desk.until("[...document.querySelectorAll('#scene img')].every(i => i.complete && i.naturalWidth > 0)")
    assert desk.js("getComputedStyle(document.querySelector('.night')).opacity") == "1"
    desk.open("about:blank")
    desk.open(site.replace("forecast.html", "desktop.html"))
    assert desk.js("document.documentElement.dataset.theme") == "dark"
    menu(desk, "Settings")
    assert desk.js(CHOSEN) == ["Dark", "Off"]


def test_day_and_night_can_follow_the_clock(desk):
    desk.ask("Emulation.setTimezoneOverride", timezoneId="Etc/UTC")
    try:
        menu(desk, "Settings")
        click(desk, "[...document.querySelectorAll('.choice')].find(c => c.textContent === 'By the clock')")
        look = "document.documentElement.dataset.theme"
        hour = desk.js("new Date().getHours()")
        # none of them has summer time
        for ahead, zone in ((0, "UTC"), (6, "Asia/Bishkek"), (12, "Pacific/Tarawa"), (-8, "Pacific/Pitcairn")):
            click(desk, "document.querySelector('#clock')")
            choose(desk, "Time zone", zone)
            click(desk, button("Date and Time", "OK"))
            now = (hour + ahead) % 24
            assert desk.js(look) == ("dark" if now < 6 or now >= 20 else "light"), zone
    finally:
        desk.ask("Emulation.setTimezoneOverride", timezoneId="")


def test_the_tray_shows_the_visitors_time(desk):
    shown, expected = "[...document.querySelectorAll('#clock span')].map(s => s.textContent)", """[
        new Date().toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'}), new Date().toLocaleDateString()]"""
    before = desk.js(shown)
    desk.ask("Emulation.setTimezoneOverride", timezoneId="Asia/Kolkata")
    try:
        desk.until(f"{shown}[0] !== {json.dumps(before[0])}", 5)           # by itself, without a reload
        assert desk.js(shown) == desk.js(expected)
    finally:
        desk.ask("Emulation.setTimezoneOverride", timezoneId="")


CLOCK = "[...document.querySelectorAll('#clock span')].map(s => s.textContent)"
ZONE = "document.querySelector('.clock [aria-label=\"Time zone\"]')"


def shows(page, at, zone):
    """What the clock in the tray has to say at this moment in this zone."""
    return page.js(f"""[new Date({at}).toLocaleTimeString([], {{hour: '2-digit', minute: '2-digit', timeZone: '{zone}'}}),
        new Date({at}).toLocaleDateString([], {{timeZone: '{zone}'}})]""")


def choose(page, field, value):
    page.js(f"""{{
        const el = [...document.querySelectorAll('.clock [aria-label]')].find(e => e.ariaLabel === {json.dumps(field)});
        el.value = {json.dumps(value)};
        for (const kind of ['input', 'change']) el.dispatchEvent(new Event(kind, {{bubbles: true}}));
    }}""")


def test_date_and_time_can_be_set(desk, site):  # noqa: F811
    desk.ask("Emulation.setTimezoneOverride", timezoneId="Europe/Berlin")
    try:
        before = desk.js(CLOCK)
        for answer in ("Cancel", "OK"):
            click(desk, "document.querySelector('#clock')")
            choose(desk, "Month", "2")
            choose(desk, "Year", "2028")
            assert desk.js("document.querySelectorAll('.days button').length") == 29             # a leap year
            click(desk, "[...document.querySelectorAll('.days button')].find(b => b.textContent === '29')")
            choose(desk, "Time", "07:45:00")
            click(desk, button("Date and Time", answer))
            assert titles(desk) == ["About Me"]
            if answer == "Cancel":
                assert desk.js(CLOCK)[1] == before[1] and desk.js("localStorage.length") == 0
        expected = shows(desk, "'2028-02-29T07:45:00+01:00'", "Europe/Berlin")
        assert desk.js(CLOCK) == expected
        desk.open("about:blank")
        desk.open(site.replace("forecast.html", "desktop.html"))
        desk.until("document.querySelector('#clock span').textContent")
        assert desk.js(CLOCK)[1] == expected[1]              # and it is kept
    finally:
        desk.ask("Emulation.setTimezoneOverride", timezoneId="")


def test_the_time_zone_is_chosen_or_found_by_address(desk):
    here = desk.js("Intl.DateTimeFormat().resolvedOptions().timeZone")
    desk.js("""window.asked = []; window.answer = {timezone: 'Asia/Ulaanbaatar', city: 'Ulaanbaatar'};
        window.fetch = async url => {
            asked.push(url);
            if (!answer) throw new TypeError('offline');
            return {ok: true, json: async () => answer};
        }; 1""")
    click(desk, "document.querySelector('#clock')")
    choose(desk, "Time zone", "Asia/Tokyo")
    click(desk, button("Date and Time", "Apply"))
    assert desk.js(CLOCK) == shows(desk, "Date.now()", "Asia/Tokyo")
    assert desk.js("asked") == []                            # nobody is told the address before the box is ticked
    box, note = "document.querySelector('.clock [type=checkbox]')", "document.querySelector('.clock .note').textContent"
    click(desk, box)
    desk.until(f"{note}.startsWith('Found Ulaanbaatar')")
    assert desk.js(f"[asked.length, {ZONE}.disabled]") == [1, True]
    click(desk, button("Date and Time", "Apply"))
    assert desk.js(CLOCK) == shows(desk, "Date.now()", "Asia/Ulaanbaatar")
    click(desk, box)                                         # off again: the zone can be chosen
    choose(desk, "Time zone", "Asia/Tokyo")
    click(desk, button("Date and Time", "Apply"))
    assert desk.js(CLOCK) == shows(desk, "Date.now()", "Asia/Tokyo")
    desk.js("answer = null")
    click(desk, box)
    desk.until(f"{note}.startsWith('The address could not')")
    assert desk.js(f"[{box}.checked, {ZONE}.value]") == [False, here]


def test_my_details_fill_the_placeholders(desk, site):  # noqa: F811
    menu(desk, "Impressum")
    page = win("Impressum.txt - Notepad")
    click(desk, f"[...{page}.querySelectorAll('.blank')].find(b => b.textContent === '[Street and house number]')")
                                        # a placeholder leads to its field
    at = "[document.querySelector('.win.active h2').textContent, document.activeElement.name]"
    assert desk.js(at) == ["My details", "street"]
    mine = {"name": "Test Person", "street": "Example Street 1", "project": "I built <b>it</b>.", "languages": "Mongolian"}
    desk.js(f"""for (const [name, value] of Object.entries({json.dumps(mine)}))
        document.querySelector(`.details [name=${{name}}]`).value = value""")
    click(desk, button("My details", "Save"))
    desk.until("document.querySelector('.details .note').textContent.startsWith('Saved, and the CV is printed.')", 30)
    assert json.loads(details.FILE.read_text()) == mine
    assert details.CV.read_bytes().startswith(b"%PDF")
    assert "Example Street 1" in desk.js(f"{page}.textContent")          # at once, in the open window
    desk.open("about:blank")
    desk.open(site.replace("forecast.html", "desktop.html"))
    desk.until("document.querySelector('#clock span').textContent")
    click(desk, icon("Projects"), 2)
    assert "I built <b>it</b>." in desk.js(f"{win('Projects')}.textContent")                         # as text, not as HTML
    reply = desk.js("""fetch('api/details', {method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name: 'x'.repeat(3001)})}).then(async r => [r.status, (await r.json()).error])""")
    assert reply[0] == 400 and "3000 letters" in reply[1]
    assert json.loads(details.FILE.read_text())["name"] == "Test Person"
    assert [e for e in desk.errors() if "400" not in e] == []


THING = "document.querySelector('.thing.{}')"
PAPER = "document.querySelector('.paper')"
TOLD = "document.querySelector('.myger .status')?.textContent"


def test_my_ger(desk, site):  # noqa: F811
    click(desk, icon("My Ger"), 2)
    desk.until("document.querySelectorAll('.thing').length === 9")
    assert desk.js("[...document.querySelectorAll('.thing')].every(t => t.ariaLabel)")
    assert desk.js("(r => r.scrollWidth - r.clientWidth)(document.querySelector('.room'))") == 0       # all of it is in view
    papers = {"map": "Mongolia", "shelf": "Economics", "fiddle": "horsehair", "crown": "Photos of Mongolia"}
    for thing, words in papers.items():
        click(desk, THING.format(thing))
        assert words in desk.js(f"{PAPER}.textContent")
        assert desk.js(f"[{FOCUS}, document.querySelector('.room').inert]") == ["Back to the room", True]
        press(desk, "Escape")
        assert desk.js(f"[{PAPER}.hidden, document.activeElement === {THING.format(thing)}]") == [True, True]
    hidden = {"stove": "suutei tsai", "airag": "Yours so far: 1", "kid": "Mee!", "bones": "our"}
    for count, (thing, words) in enumerate(hidden.items()):
        assert f"{count} of 4" in desk.js(TOLD)
        click(desk, THING.format(thing))
        assert words in desk.js(TOLD) and f"{count + 1} of 4" in desk.js(TOLD)
    assert desk.js("""import('./desktop/ger.js').then(({reading}) => [reading([2, 0, 3, 1]), reading([0, 0, 1, 2])])""") == [
        "Horse, camel, sheep and goat, all four: d\u00f6rv\u00f6n berkh, the best throw there is!",
        "Horse, horse, camel, sheep. Four different sides would bring luck."]
    click(desk, THING.format("table"))
    assert titles(desk)[-1] == "Projects"
    desk.open("about:blank")
    desk.open(site.replace("forecast.html", "desktop.html"))
    desk.until("document.querySelector('#clock span').textContent")
    click(desk, icon("My Ger"), 2)
    desk.until(f"{TOLD}?.includes('4 of 4')")                 # what was found stays found


def test_the_strings_of_the_morin_khuur(desk):
    desk.js("""window.bows = 0; window.lifted = 0;
        { const {start, stop} = OscillatorNode.prototype;
          OscillatorNode.prototype.start = function (t) { bows++; start.call(this, t); };
          OscillatorNode.prototype.stop = function (t) { lifted++; stop.call(this, t); }; }""")
    click(desk, icon("My Ger"), 2)
    desk.until(THING.format("fiddle"))
    click(desk, THING.format("fiddle"))
    note, on = "document.querySelectorAll('.strings button')[{}]", "document.querySelector('.strings .on')?.textContent"
    x, y = middle(desk, note.format(2))
    assert desk.js("bows") == 0
    mouse(desk, "Pressed", x, y)
    assert desk.js(on) == "D"
    mouse(desk, "Moved", *middle(desk, note.format(4)))      # one stroke from note to note
    assert desk.js(on) == "F\u266f" and desk.js("[bows, lifted]") == [3, 0]
    mouse(desk, "Released", x, y)
    assert desk.js(on) is None and desk.js("[bows, lifted]") == [3, 3]
    desk.js(f"{note.format(0)}.focus()")
    desk.ask("Input.dispatchKeyEvent", type="keyDown", key=" ", code="Space")
    assert desk.js(on) == "A"
    press(desk, "Escape")                                    # away from it, and it is quiet
    assert desk.js("[bows, lifted]") == [6, 6]


def test_the_owner_fills_my_ger(browser, site, tmp_path):  # noqa: F811
    from PIL import Image
    details.FILE.write_text(json.dumps({"journey": "2008 Place A\n2015 Place B\n2024 Place <C>", "shelf": "A Book"}))
    arrive(browser, site)
    click(browser, icon("My Ger"), 2)
    browser.until(THING.format("map"))
    click(browser, THING.format("map"))
    assert names(browser, ".paper li") == ["2008 Place A", "2015 Place B", "2024 Place <C>"]
    assert names(browser, ".chart g text") == ["1", "2", "3"]
    press(browser, "Escape")
    click(browser, THING.format("shelf"))
    assert "A Book" in names(browser, ".books li")
    press(browser, "Escape")
    click(browser, THING.format("crown"))
    click(browser, f"{PAPER}.querySelector('.blank')")
    assert browser.js("document.activeElement.name") == "photos"

    big, exif = tmp_path / "steppe.jpg", Image.Exif()
    exif[0x010F] = "Secret camera"
    Image.new("RGB", (3200, 1200), "#7d9440").save(big, exif=exif)
    browser.upload(".details input[type=file]", big)
    lines = "document.querySelector('.details [name=photos]').value"
    browser.until(lines)
    name = browser.js(lines).strip()
    kept = details.PHOTOS / name
    assert re.fullmatch(r"[0-9a-f]{12}\.jpg", name) and Image.open(kept).size == (1600, 600)
    assert b"Secret" not in kept.read_bytes()                # nor the place where it was taken
    browser.js(f"{lines} += 'Our summer'")
    click(browser, button("My details", "Save"))
    browser.until(f"{PAPER}.querySelector('figcaption')", 30)
    assert names(browser, ".paper figcaption") == ["Our summer"]
    reply = browser.js("""Promise.all(['aGVsbG8=', 5, '/9j/' + 'A'.repeat(6e6)].map(photo => fetch('api/details', {method: 'POST',
        headers: {'Content-Type': 'application/json'}, body: JSON.stringify({photo})}).then(r => r.status)))""")
    assert reply == [400] * 3 and len(list(details.PHOTOS.iterdir())) == 1
    assert json.loads(details.FILE.read_text())["photos"] == f"{name} Our summer"
    # the photo lies in the test's own folder, so the page cannot find it
    assert [e for e in browser.errors() if "400" not in e and "/desktop/photos/" not in e] == []


FASTER = """if (location.pathname.endsWith('desktop.html')) {
    const real = setTimeout; window.setTimeout = (act, ms, ...more) => real(act, ms >= 15000 ? ms / 50 : ms, ...more); }"""


def test_the_ger_is_built_once_and_then_the_day_goes_round(browser, site):  # noqa: F811
    script = browser.ask("Page.addScriptToEvaluateOnNewDocument", source=FASTER)["identifier"]
    try:
        arrive(browser, site, calm=False)
        browser.js("""window.seen = [document.querySelector('.act.on').className];
            window.now = () => document.querySelector('.act.on')?.className;
            new MutationObserver(() => now() && now() !== seen.at(-1) && seen.push(now()))
                .observe(document.querySelector('.day'), {subtree: true, attributeFilter: ['class']})""")
        browser.until("seen.length > 8")
        order = [name.split()[1] for name in browser.js("seen")][:9]
        assert order == ["build", "wash", "go", "back", "play", "wash", "go", "back", "play"]
        browser.js("import('./desktop/settings.js').then(m => { m.settings.look = 'dark'; })")
        assert browser.js("document.querySelectorAll('.act.on').length") == 0                   # at night everybody sleeps
        browser.js("import('./desktop/settings.js').then(m => { m.settings.look = 'light'; })")
        assert browser.js("now()") == "act wash on"
        assert browser.js("[...document.querySelectorAll('#scene img')].every(i => i.complete && i.naturalWidth > 0)")
        assert browser.errors() == []
    finally:
        browser.ask("Page.removeScriptToEvaluateOnNewDocument", identifier=script)


def test_the_cv_downloads(desk, tmp_path):
    desk.ask("Browser.setDownloadBehavior", behavior="allow", downloadPath=str(tmp_path))
    click(desk, icon("CV_Altanbagana.pdf"), 2)
    file, end = tmp_path / "CV_Altanbagana.pdf", time.monotonic() + 10
    while not file.exists() and time.monotonic() < end:
        time.sleep(.05)
    time.sleep(.3)
    assert [f.name for f in tmp_path.iterdir()] == ["CV_Altanbagana.pdf"]  # one double click, one file
    assert file.read_bytes().startswith(b"%PDF")


@pytest.mark.parametrize("name, words", [("Impressum", "[Street and house number]"), ("Datenschutz", "xp_theme")])
def test_legal_texts_are_one_click_from_the_start_menu(desk, name, words):
    menu(desk, name)
    assert words in desk.js("document.querySelector('.win.active .notepad').textContent")


INSIDE = "document.querySelector('.win.active iframe').contentWindow"


def open_tool(page):
    click(page, icon("Projects"), 2)
    click(page, button("Projects", "Start"))
    page.until("document.querySelector('.win.active:not(.starting) iframe')")


def forecast(page, inside, prices):  # noqa: F811
    """The same steps on the page itself and in the window; returns what the page then says."""
    text = json.dumps(prices.read_text())
    page.js(f"""window.inner = {inside};
        inner.document.querySelector('#agree').click(); inner.document.querySelector('#accept').click();
        inner.load(new inner.File([{text}], 'EURUSD_M30.csv', {{lastModified: 1.7983e12}}))""")
    page.until("inner.document.querySelector('#msg').textContent.startsWith('Ready')")
    page.until("inner.document.querySelector('#stored-as').textContent.includes('EURUSD')")
    page.js("inner.document.querySelector('#run').click()")
    page.until("inner.document.querySelector('#status').textContent.includes('Forecast ready')")
    return page.js("inner.document.querySelector('#said').innerText")


def test_a_tool_in_a_window_says_what_the_page_says(desk, site, prices):  # noqa: F811
    open_tool(desk)
    assert titles(desk) == ["About Me", "Projects", FX]
    inside = forecast(desk, INSIDE, prices)
    desk.js("inner.document.querySelector('#tools .back').click()")          # its way back is the project
    assert titles(desk) == ["About Me", "Projects"]
    assert desk.js("document.querySelectorAll('iframe').length") == 0
    assert desk.js(f"{win('Projects')}.classList.contains('active')")
    desk.open("about:blank")
    desk.open(site)
    desk.js("sessionStorage.clear()")
    desk.open("about:blank")
    desk.open(site)
    assert forecast(desk, "window", prices) == inside
    assert re.search(r"\d\.\d{4}", inside)


def test_the_terms_lead_back_to_the_project(desk):
    open_tool(desk)
    ways = f"[...{INSIDE}.document.querySelectorAll('[data-view=terms] [href=\"./\"]')].filter(a => a.checkVisibility())"
    desk.until(f"{ways}.length")
    assert desk.js(f"{ways}.map(a => a.textContent)") == ["Decline"]
    desk.js(f"{ways}[0].click()")
    assert titles(desk) == ["About Me", "Projects"]


def test_going_back_during_a_request_raises_no_error_box(desk):
    open_tool(desk)
    desk.js(f"""window.inner = {INSIDE}; inner.fetch('/api/setup').catch(() => 0);
        inner.document.querySelector('#tools .back').click()""")
    time.sleep(.5)
    assert titles(desk) == ["About Me", "Projects"]


def test_without_the_server_there_is_an_error_box(desk):
    desk.js("window.real = window.fetch; window.fetch = () => Promise.reject(new TypeError('Failed to fetch'))")
    click(desk, icon("Projects"), 2)
    click(desk, button("Projects", "Start"))
    desk.until("document.querySelector('[role=alertdialog]')")
    assert "cannot reach its server" in desk.js("document.querySelector('[role=alertdialog]').textContent")
    assert desk.js("document.querySelectorAll('iframe').length") == 0
    answer = "[...document.querySelectorAll('[role=alertdialog] .btn')].find(b => b.textContent === '{}').click()"
    desk.js(answer.format("Cancel"))
    assert titles(desk) == ["About Me", "Projects"]
    click(desk, button("Projects", "Start"))
    desk.until("document.querySelector('[role=alertdialog]')")
    desk.js("window.fetch = window.real")
    desk.js(answer.format("Try again"))
    desk.until("document.querySelector('.win:not(.starting) iframe')")
    assert titles(desk) == ["About Me", "Projects", FX]


def test_a_server_that_stops_later_is_noticed(desk):
    open_tool(desk)
    desk.js(f"window.inner = {INSIDE}; 1")
    desk.ask("Network.enable")
    desk.ask("Network.emulateNetworkConditions", offline=True, latency=0, downloadThroughput=-1, uploadThroughput=-1)
    try:
        desk.js("inner.fetch('/api/setup').catch(() => 0)")
        desk.until("document.querySelector('[role=alertdialog]')")
    finally:
        desk.ask("Network.emulateNetworkConditions", offline=False, latency=0, downloadThroughput=-1, uploadThroughput=-1)
    assert [e for e in desk.errors() if "ERR_INTERNET_DISCONNECTED" not in e] == []


def test_sound_is_off_until_it_is_asked_for(desk):
    desk.js("""window.made = 0;
        { const Real = AudioContext; window.AudioContext = class extends Real { constructor() { super(); made++; } } }""")
    click(desk, icon("Recycle Bin"), 2)
    menu(desk, "Settings")
    assert desk.js("made") == 0
    click(desk, "[...document.querySelectorAll('.choice')].find(c => c.textContent === 'On')")
    assert desk.js("[made, localStorage.xp_sound]") == [1, "on"]


def test_every_sound_is_heard_and_none_is_too_loud(desk):
    calls = [call for file in (ROOT / "desktop").rglob("*.js")
             for call in re.findall(r"\b(?:play|beat)\(([^)]*)\)", file.read_text())]
    calls += re.findall(r"\badd\(([^)]*)\)", (ROOT / "desktop/games/khuur/rules.js").read_text())
    sounds = sorted({name for call in calls for name in re.findall(r"'(\w+)'", call)})
    assert len(sounds) == 34
    click(desk, icon("Recycle Bin"))                            # a page is silent until it is touched
    for name in sounds:
        loudest = desk.js(f"""(async () => {{
            let room;
            window.AudioContext = function () {{ return room = new OfflineAudioContext(1, 44100, 44100); }};
            OfflineAudioContext.prototype.resume = () => {{}};
            const {{play, settings}} = await import('./desktop/settings.js?{name}');
            settings.sound = true;
            play('{name}');
            return (await room.startRendering()).getChannelData(0).reduce((most, x) => Math.max(most, Math.abs(x)), 0);
        }})()""")
        assert .03 < loudest < .9, name


PRESS = "[...document.querySelectorAll('.part')].find(b => b.textContent === {}).click()"


def serve(page, wrong=False):
    """One order as grandma says it, or with another pattern on the last piece."""
    page.until("document.querySelector('.stage').dataset.mood === 'calm' && document.querySelector('.curtain').hidden")
    pieces = page.js("""[...document.querySelectorAll('.wanted li')].map(li =>
        [...li.querySelectorAll('span')].map(s => s.textContent))""")
    if wrong:
        pieces[-1][2] = "Whirl" if pieces[-1][2] != "Whirl" else "Sprig"
    for piece in pieces:
        for part in piece:
            page.js(PRESS.format(json.dumps(part)))
    page.js("document.querySelector('.panel .send').click()")
    page.until("document.querySelector('.stage').dataset.mood !== 'calm'")
    return page.js("document.querySelector('.stage').dataset.mood")


def play(name):
    """Its button in the window Games."""
    return f"[...document.querySelectorAll('.games button')].find(b => b.ariaLabel === {json.dumps('Play ' + name)})"


def test_the_game_from_start_to_win_and_lose(desk):
    assert GAME not in names(desk, "#icons .item")
    click(desk, icon("Games"), 2)
    assert "Not played yet" in desk.js(f"{win('Games')}.textContent")
    click(desk, play(GAME))
    desk.js("""{ const wait = setTimeout, frame = requestAnimationFrame;
        window.setTimeout = (act, ms, ...more) => wait(act, ms / 10, ...more);
        window.requestAnimationFrame = act => frame(ms => act(ms * 20)); }""")
    poster = "document.querySelector('.curtain:not([hidden]) .poster')"
    desk.js(f"{poster}.querySelector('button').click()")
    goat = "document.querySelector('.goat').style.transform"
    click(desk, f"{win(GAME)}.querySelector('.min')")
    time.sleep(.1)
    stopped = desk.js(goat)
    time.sleep(.2)
    assert desk.js(goat) == stopped                          # she waits while the window is away
    click(desk, task(GAME))
    assert [serve(desk) for _ in range(12)] == ["happy"] * 12
    desk.until(f"{poster}?.textContent.includes('Everybody is full')", 10)
    points = desk.js("+document.querySelectorAll('.board b')[1].textContent")
    assert points > 2300 and "Your best so far!" in desk.js(f"{poster}.textContent")
    assert f"Your best score: {points}." in desk.js(f"{win('Games')}.textContent")      # at once, in the open window
    desk.js(f"{poster}.querySelector('button').click()")
    assert desk.js("document.querySelectorAll('.board b')[1].textContent") == "0"
    desk.until("document.querySelector('.stage').dataset.mood === 'sad'", 30)      # nothing made in time is a mistake too
    assert [serve(desk, wrong=True) for _ in range(2)] == ["sad"] * 2
    desk.until(f"{poster}?.textContent.includes('The goat needs a rest')", 10)
    assert f"Your best: {points}." in desk.js(f"{poster}.textContent")


SHEET = "document.querySelector('.race .curtain:not([hidden]) .poster')"
CHUU, UP, DOWN = (f"document.querySelector('.race {part}')" for part in (".chu", ".up", ".down"))
STRENGTH = "+document.querySelector('.meter').ariaValueNow"
MINE = "document.querySelector('.course .mine')"            # the own horse on the strip above the picture
CLOCKED = "document.querySelector('.race .time').textContent"
ROWS = "[...document.querySelectorAll('.races button')]"
BESTS = "JSON.parse(localStorage.xp_progress).best"


def hurry(page, times):
    """The clock of the pictures runs faster, and never backwards when it changes its pace."""
    page.js(f"""window.pace = {times}; window.real ??= (frame => {{
        let now = 0, last;
        window.requestAnimationFrame = act => frame(ms => {{ now += (ms - (last ?? ms)) * pace; last = ms; act(now); }});
        return frame; }})(requestAnimationFrame); 1""")


def to_the_start(page, press=click):
    press(page, icon("Games"), *([2] if press is click else []))
    page.until(play(RACE))
    press(page, play(RACE))
    page.until(f"{SHEET}?.querySelector('.ways button:not(:disabled)')")


def off(page):
    """From the poster to where the horses run."""
    page.js(f"{SHEET}.querySelector('.ways button').click()")
    page.until(f"{CLOCKED} > '0:01'")


def key(page, name, down=True):
    code = {" ": "Space"}.get(name, name)
    page.ask("Input.dispatchKeyEvent", type="keyDown" if down else "keyUp", key=name, code=code, windowsVirtualKeyCode=KEYS[name])


def test_the_race_opens_with_the_first_of_five(desk, site):  # noqa: F811
    click(desk, icon("Games"), 2)
    assert "Not played yet" in desk.js(f"{play(RACE)}.closest('li').textContent")
    click(desk, play(RACE))
    desk.until(f"{SHEET}?.querySelector('.ways button:not(:disabled)')")
    assert desk.js(f"{ROWS}.map(b => b.disabled)") == [False, True, True, True, True]
    assert desk.js(f"{ROWS}[1].textContent").endswith("First five in Daaga opens it")
    assert desk.js(f"[{FOCUS}, document.querySelector('.steppe').inert]") == ["Start", True]   # what is behind is out of reach
    desk.js("localStorage.setItem('xp_progress', JSON.stringify({best: {race: 2, 'race-daaga': 61.4}, found: []}))")
    desk.open("about:blank")
    desk.open(site.replace("forecast.html", "desktop.html"))
    desk.until("document.querySelector('#clock span').textContent")
    to_the_start(desk)
    assert desk.js(f"{ROWS}.map(b => b.disabled)") == [False, False, False, True, True]
    assert "Best 1:01.4" in desk.js(f"{ROWS}[0].textContent")
    assert desk.js(f"{ROWS}.findIndex(b => b.ariaPressed === 'true')") == 2         # the newest that is open


def test_the_horse_does_what_the_keys_say(desk):
    to_the_start(desk)
    hurry(desk, 3)
    off(desk)
    way = f"[new DOMMatrix(getComputedStyle({MINE}).transform).e, parseFloat({CLOCKED}.split(':')[1])]"

    def speed():
        (x, t), _, (x2, t2) = desk.js(way), time.sleep(.3), desk.js(way)
        return (x2 - x) / (t2 - t)

    assert desk.js(f"[{UP}, {DOWN}].map(b => b.ariaDisabled)") == ["false", "false"]
    canter = speed()
    press(desk, "ArrowUp")
    desk.until(f"{UP}.ariaDisabled === 'true'")
    press(desk, "ArrowDown", "ArrowDown")
    desk.until(f"{DOWN}.ariaDisabled === 'true'")
    desk.js(f"{UP}.focus()")                                 # Space gallops, wherever the focus is, and presses nothing
    key(desk, " ")
    assert max(speed() for _ in range(5)) > canter * 1.25     # not at every moment: there may be a marsh, or a stone
    desk.until(f"{STRENGTH} < 60")
    key(desk, " ", down=False)
    assert desk.js(f"[{DOWN}.ariaDisabled, {CHUU}.classList.contains('on')]") == ["true", False]
    low = desk.js(STRENGTH)
    desk.until(f"{STRENGTH} > {low + 5}")
    press(desk, "Escape")
    assert desk.js(FOCUS) == "Go on"
    assert "of 10" in desk.js("document.querySelector('.race [role=status]').textContent")     # said in words, now and then


def test_a_key_that_is_still_held_does_not_press_the_poster(desk):
    to_the_start(desk)
    off(desk)
    key(desk, " ")
    desk.js("document.querySelector('.halt').click()")
    for name in (" ", "Enter"):
        code, text = {" ": ("Space", " "), "Enter": ("Enter", "\r")}[name]
        desk.ask("Input.dispatchKeyEvent", type="keyDown", autoRepeat=True, key=name, code=code, text=text,
                 windowsVirtualKeyCode=KEYS[name])
        key(desk, name, down=False)
    assert desk.js(FOCUS) == "Go on"
    press(desk, "Enter")
    assert desk.js(f"{SHEET} === null")


def test_the_race_waits_while_the_window_is_away(desk):
    to_the_start(desk)
    off(desk)
    key(desk, " ")
    desk.until(f"{STRENGTH} < 97")
    click(desk, f"{win(RACE)}.querySelector('.min')")
    time.sleep(.1)
    stopped = desk.js(CLOCKED)
    time.sleep(.3)
    assert desk.js(CLOCKED) == stopped
    click(desk, task(RACE))
    time.sleep(.2)
    assert desk.js(f"[{CLOCKED}, {FOCUS}]") == [stopped, "Go on"]                # and does not run off when it comes back
    key(desk, " ", down=False)
    press(desk, "Escape")
    desk.until(f"{CLOCKED} !== {json.dumps(stopped)}")
    assert desk.js(f"{CHUU}.classList.contains('on')") is False                  # nothing stayed pressed
    click(desk, "document.querySelector('#clock')")                              # another window in front: it waits too
    desk.until(f"{SHEET}?.textContent.includes('Go on')")


# Rides like a visitor who has learned the course by heart: it knows its number, sees on the strip above the picture where the
# horse is and how strong it is, and presses keys.
RIDE = """import('./desktop/games/race/rules.js').then(({start, RACES}) => new Promise(done => {
    const {things, ground, length} = start(0, SEED), el = document.querySelector('.race').closest('.win'), dot = MINE;
    const send = (type, code) => el.dispatchEvent(new KeyboardEvent(type, {code, key: code, bubbles: true}));
    const wide = dot.parentElement.clientWidth - 22;
    let lane = 1, on = false, at = -1;
    const look = () => {
        if (!document.querySelector('.race .curtain').hidden) return done(true);
        requestAnimationFrame(look);
        const x = (new DOMMatrix(getComputedStyle(dot).transform).e - 4) / wide * length, strong = STRENGTH;
        const want = CARE ? on ? strong > 6 : strong > 55 || length - x < strong * 30 : true;
        if (want !== on) send((on = want) ? 'keydown' : 'keyup', 'Space');
        if (!CARE || x === at) return;
        at = x;
        const cost = [0, 1, 2].map(l => Math.abs(l - lane) * .4);
        for (const {kind, x: there, lane} of things)
            if (there > x + 40 && there < x + 460) cost[lane] += kind === 'hole' || kind === 'stone' ? 9 : -1;
        for (const {kind, x: from, to, lanes} of ground)
            if (kind !== 'stream' && to > x && from < x + 460) lanes.forEach(l => { cost[l] += 5; });
        const best = cost.indexOf(Math.min(...cost));
        if (best !== lane) { send('keydown', best < lane ? 'ArrowUp' : 'ArrowDown'); lane += Math.sign(best - lane); }
    };
    look();
}))"""


@pytest.mark.parametrize("care", [True, False])
def test_a_race_ends_with_the_poster_it_deserves(desk, care):
    desk.js("Math.random = () => .5")
    to_the_start(desk)
    hurry(desk, 6)
    desk.js(f"{SHEET}.querySelector('.ways button').click()")
    known = {"SEED": str(2 ** 30), "CARE": json.dumps(care), "MINE": MINE, "STRENGTH": STRENGTH}
    desk.js(re.sub("|".join(known), lambda name: known[name[0]], RIDE))
    words, best = desk.js(f"{SHEET}.textContent"), desk.js(BESTS)
    n, minutes, seconds = re.search(r"(\d+)(?:st|nd|rd|th) of 10 in (\d):([\d.]+)\. Your best time so far!", words).groups()
    assert best["race-daaga"] == pytest.approx(int(minutes) * 60 + float(seconds))
    ways, games = names(desk, ".race .ways button"), f"{play(RACE)}.closest('li').textContent"
    if care:
        assert int(n) <= 5 and ("ekh" in words or "airag five" in words)
        assert best["race"] == 1 and "Among the first five in 1 of 5 races" in desk.js(games)
        assert ways == ["Next race", "Ride again", "Other race"]
        desk.js(f"{SHEET}.querySelector('.ways button').click()")
        desk.until(f"{CLOCKED} > '0:00.5'")
        assert "Sh\u00fcdlen" in desk.js("document.querySelector('.race .board').textContent")
    else:                                                    # who only gallops has a tired horse and comes in late
        assert int(n) > 5 and "race" not in best and "Not yet among the first five" in desk.js(games)
        assert ways == ["Ride again", "Other race"]
        desk.js(f"{SHEET}.querySelectorAll('.ways button')[1].click()")
        assert desk.js(f"{ROWS}.map(b => b.disabled)") == [False, True, True, True, True]


def test_what_the_poster_says(desk):
    said = desk.js("""import('./desktop/games/race/view.js').then(({clock, verdict}) => {
        const say = (n, race, how) => verdict(n, race, {spent: 0, trips: 0, gallop: .7, ...how});
        return {times: [clock(59.96), clock(8.04)],
            places: [[1, 4], [2, 0], [5, 3], [10, 0], [10, 1]].map(([n, race]) => say(n, race).slice(0, 2)),
            hints: [{spent: 2}, {trips: 3}, {gallop: .3}, {}].map(how => say(7, 2, how)[2])}; })""")
    assert said["times"] == ["1:00.0", "0:08.0"]
    assert said["places"] == [
        ["T\u00fcmnii ekh!", 0], ["Aman kh\u00fcz\u00fc\u00fc", 1], ["Airgiin tav", 1], ["Bayan khodood", 2], ["Home safe", 2]]
    for word, hint in zip(["spent", "stumbled", "Gallop more", "close behind"], said["hints"], strict=True):
        assert word in hint


def touch(page, kind, *fingers, first=0):
    points = [{"x": x, "y": y, "id": i} for i, (x, y) in enumerate(fingers, first)]
    page.ask("Input.dispatchTouchEvent", type="touch" + kind, touchPoints=points)


def fits(page, game=".race"):
    """Nothing scrolls or hangs over the edge, and every button in use is big enough, on the screen and not covered."""
    return page.js("""(game => {
        const within = b => b.x >= 0 && b.y >= 0 && b.right <= innerWidth && b.bottom <= innerHeight;
        const lost = [...game.querySelectorAll('button')].filter(e => e.checkVisibility() && !e.closest('[inert]')).filter(e => {
            const b = e.getBoundingClientRect(), on = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
            return !within(b) || b.width < 43.5 || b.height < 43.5 || !e.contains(on); });
        const calm = game.scrollWidth <= game.clientWidth && game.scrollHeight <= game.clientHeight;
        return calm && within(game.closest('.win').getBoundingClientRect()) && !lost.length
            || lost.map(e => e.textContent + e.className);
    })(document.querySelector(""" + json.dumps(game) + "))")


def test_the_race_with_two_thumbs_on_a_phone_that_is_turned(site):  # noqa: F811
    page = Chrome()                                          # its own: after another size of phone it sends taps, not touches
    try:
        arrive(page, site, 390, 664, phone=True)             # what the bars of a browser leave of 844
        to_the_start(page, tap)
        assert fits(page) is True
        tap(page, f"{SHEET}.querySelector('.ways button')")
        page.until(f"{CLOCKED} > '0:01'")
        assert fits(page) is True
        held, on = middle(page, CHUU), f"{CHUU}.classList.contains('on')"
        touch(page, "Start", held)
        touch(page, "Start", held, middle(page, DOWN))       # the other thumb changes the lane
        page.until(f"{DOWN}.ariaDisabled === 'true'")
        touch(page, "End", middle(page, DOWN), first=1)      # it is lifted, the first stays
        assert page.js(on) is True
        page.until(f"{STRENGTH} < 95")
        halt = middle(page, "document.querySelector('.halt')")
        touch(page, "Start", held, halt)                     # nor does a second finger make a click
        touch(page, "End")
        page.until(f"{SHEET}?.textContent.includes('Go on')")
        tap(page, f"{SHEET}.querySelector('.ways button')")
        assert page.js(on) is False
        page.ask("Emulation.setDeviceMetricsOverride", width=750, height=340, deviceScaleFactor=1, mobile=True)
        page.until(f"innerWidth === 750 && document.querySelector('.steppe').clientWidth > 700 && {SHEET} === null")
        assert fits(page) is True                            # the race goes on, and everything is in reach
        x, y, w, h = page.js(RECT.format("document.querySelector('.steppe')"))
        right = (x + w * .6, y + h * .5)
        touch(page, "Start", right)                          # the right half of the picture gallops too, and a swipe steers
        assert page.js(on) is True
        for far in (40, 80, 120):
            touch(page, "Move", (right[0], right[1] - far))
        page.until(f"{DOWN}.ariaDisabled === 'false'")
        assert page.js(f"{UP}.ariaDisabled") == "false"      # one stroke is one lane, however long it is
        touch(page, "End")
        assert page.js(on) is False
        tap(page, "document.querySelector('.halt')")
        assert [fits(page), names(page, ".race .ways button")] == [True, ["Go on", "Start again", "Other race"]]
        tap(page, f"{SHEET}.querySelectorAll('.ways button')[2]")
        assert [fits(page), names(page, ".race .ways button")] == [True, ["Start"]]
        assert page.errors() == []
    finally:
        page.close()


CARD = "document.querySelector('.archery .curtain:not([hidden]) .poster')"
FIELD, DRAW, POWER = (f"document.querySelector('.archery {part}')" for part in (".steppe", ".chu", ".meter"))
BOARD, HEARD = (f"document.querySelector('.archery {part}').textContent" for part in (".board", "[role=status]"))
CARRIES = .325                                               # so much of a full pull reaches the row of the first round


def to_the_field(page, press=click):
    press(page, icon("Games"), *([2] if press is click else []))
    page.until(play(ARCHERY))
    press(page, play(ARCHERY))
    page.until(f"{CARD}?.querySelector('.ways button:not(:disabled)')")


def full(page):
    """So many pixels are a full pull."""
    return page.js("Math.max(130, Math.min(200, document.querySelector('.archery').clientHeight * .42))")


def shoot(page, power=CARRIES, aside=0):
    """Pulls back in the picture with the mouse and lets go; `aside` in parts of a full pull."""
    long = full(page)
    drag(page, *middle(page, FIELD), aside * long, power * long)


def test_an_arrow_is_shot_with_the_mouse(desk):
    desk.js("Math.random = () => .5")
    to_the_field(desk)
    assert desk.js(f"[...{CARD}.querySelectorAll('.races button')].map(b => b.disabled)") == [False, True, True]
    assert desk.js(f"[{FOCUS}, {FIELD}.inert]") == ["Start", True]
    hurry(desk, 4)
    desk.js(f"{CARD}.querySelector('.ways button').click()")
    shoot(desk, .05)
    desk.until("document.querySelector('.archery .word.on')?.textContent === 'Pull back further'")
    assert "0 of 40" in desk.js(BOARD) and "Arrow 1 of 8" in desk.js(BOARD) and desk.js(HEARD) == ""
    shoot(desk)
    desk.until(HEARD)
    points = int(re.match(r"Uukhai! (\d) points?\. \1 so far\.", desk.js(HEARD))[1])
    desk.until(f"{BOARD}.includes('Arrow 2 of 8')")
    assert f"{points} of 40" in desk.js(BOARD)
    mark = desk.js(f"{POWER}.style.getPropertyValue('--ready')")
    assert float(mark) == pytest.approx(CARRIES, abs=.01)    # where the last arrow left its mark
    shoot(desk, CARRIES - .12)
    desk.until(f"/^\\d+ m short/.test({HEARD})")
    desk.until(f"{BOARD}.includes('Arrow 3 of 8')")
    shoot(desk, CARRIES, aside=.9)                           # pulled to the right, so it flies to the left
    desk.until(f"{HEARD}.includes('too far left')")


def test_the_bow_does_what_the_keys_say(desk):
    to_the_field(desk)
    desk.js(f"{CARD}.querySelector('.ways button').click()")
    drawn = f"+{POWER}.ariaValueNow"
    key(desk, " ")
    desk.until(f"{drawn} > 20")
    assert desk.js(f"{DRAW}.classList.contains('on')") is True
    press(desk, "Escape")                                    # lets the string down, and it stays down
    desk.until(f"{drawn} === 0")
    time.sleep(.3)
    assert desk.js(f"[{drawn}, {CARD} === null]") == [0, True]
    key(desk, " ", down=False)
    key(desk, "ArrowLeft")
    time.sleep(1.2)
    key(desk, "ArrowLeft", down=False)
    key(desk, " ")
    desk.until(f"{drawn} > 25")
    key(desk, " ", down=False)
    desk.until(HEARD)
    desk.until(f"{BOARD}.includes('Arrow 2 of 8')")
    press(desk, "Escape")
    assert desk.js(FOCUS) == "Go on"


def test_the_archer_waits_when_one_looks_elsewhere(desk):
    to_the_field(desk)
    desk.js(f"{CARD}.querySelector('.ways button').click()")
    key(desk, " ")
    desk.until(f"+{POWER}.ariaValueNow > 20")
    click(desk, "document.querySelector('#clock')")
    desk.until(f"{CARD}?.textContent.includes('Go on')")
    key(desk, " ", down=False)
    click(desk, task(ARCHERY))
    press(desk, "Escape")
    desk.until(f"+{POWER}.ariaValueNow === 0")
    time.sleep(.3)
    assert "Arrow 1 of 8" in desk.js(BOARD) and desk.js(HEARD) == ""              # no arrow flew off
    assert desk.js(f"{DRAW}.classList.contains('on')") is False


def test_a_round_of_archery_ends_with_its_poster(desk):
    desk.js("Math.random = () => .5")
    to_the_field(desk)
    hurry(desk, 6)
    desk.js(f"{CARD}.querySelector('.ways button').click()")
    for n in range(1, 9):
        desk.until(f"{BOARD}.includes('Arrow {n} of 8')")
        desk.js("document.querySelector('.archery [role=status]').textContent = ''")
        shoot(desk)
        desk.until(HEARD)
    points = int(re.search(r"(\d+) so far", desk.js(HEARD))[1])
    assert points >= 24 and desk.js(BESTS) == {"archery-near": points, "archery": 1}         # kept before the poster is there
    desk.until(CARD)
    words = desk.js(f"{CARD}.textContent")
    assert "Mergen" in words and f"{points} of 40 points. Your best so far!" in words
    assert names(desk, ".archery .ways button") == ["Next round", "Shoot again", "Other round"]
    assert "1 of 3 rounds passed" in desk.js(f"{play(ARCHERY)}.closest('li').textContent")
    desk.js(f"{CARD}.querySelector('.ways button').click()")
    desk.until(f"{BOARD}.includes('60 metres')")
    said = desk.js("""import('./desktop/games/archery/view.js').then(({verdict}) => {
        const shots = how => Array(8).fill({x: 0, points: 2, miss: null, tremble: 0, ...how});
        return [[2, 30, {}], [0, 23, {miss: 'short'}], [1, 9, {miss: 'over'}], [1, 9, {tremble: 1}], [2, 9, {x: 1.2}], [2, 9, {}]]
            .map(([round, points, how]) => verdict(round, points, shots(how))); })""")
    assert said[0][:2] == ["Ulsyn mergen", 2] and all(title == ["A day of practice", 1] for title in (s[:2] for s in said[1:]))
    for hint, word in zip(said[1:], ["short", "over the row", "trembled", "to the right", "same mark"], strict=True):
        assert word in hint[2]


def test_the_archery_with_a_finger_on_a_phone(site):  # noqa: F811
    page = Chrome()
    try:
        arrive(page, site, 390, 664, phone=True)
        to_the_field(page, tap)
        assert fits(page, ".archery") is True
        tap(page, f"{CARD}.querySelector('.ways button')")
        assert fits(page, ".archery") is True
        (x, y), long = middle(page, FIELD), full(page)
        touch(page, "Start", (x, y))
        touch(page, "Move", (x, y + CARRIES * long))
        page.until(f"+{POWER}.ariaValueNow > 30")
        touch(page, "End")
        page.until(HEARD)
        page.until(f"{BOARD}.includes('Arrow 2 of 8')")
        held = middle(page, DRAW)
        touch(page, "Start", held)                           # or with the button; a second finger pauses, and no arrow flies
        page.until(f"+{POWER}.ariaValueNow > 20")
        touch(page, "Start", held, middle(page, "document.querySelector('.archery .halt')"))
        touch(page, "End")
        page.until(f"{CARD}?.textContent.includes('Go on')")
        tap(page, f"{CARD}.querySelector('.ways button')")
        assert "Arrow 2 of 8" in page.js(BOARD)
        page.ask("Emulation.setDeviceMetricsOverride", width=750, height=340, deviceScaleFactor=1, mobile=True)
        page.until(f"innerWidth === 750 && {FIELD}.clientWidth > 700 && {CARD} === null")
        assert fits(page, ".archery") is True
        tap(page, "document.querySelector('.archery .halt')")
        assert fits(page, ".archery") is True
        tap(page, f"{CARD}.querySelectorAll('.ways button')[2]")
        assert [fits(page, ".archery"), names(page, ".archery .ways button")] == [True, ["Start"]]
        assert page.errors() == []
    finally:
        page.close()


NOTE = "document.querySelector('.builder .curtain:not([hidden]) .poster')"
MOVES, ANSWER = (f"document.querySelector('.builder {part}').textContent" for part in (".board span", "[role=status]"))
GROUND = "document.querySelector('.builder .steppe')"


def pile(kind):
    return f"document.querySelector('.pile[data-kind={kind}]')"


def lath(name):
    return f"document.querySelector('.piece[data-id={name}]')"


def to_the_site(page, press=click):
    press(page, icon("Games"), *([2] if press is click else []))
    page.until(play(BUILD))
    press(page, play(BUILD))
    page.until(f"{NOTE}?.querySelector('.ways button:not(:disabled)')")


def carry(page, what, x=.5, y=.6):
    """Drags with the mouse to a place in the picture, in parts of its width and height."""
    (ax, ay), (left, top, w, h) = middle(page, what), page.js(RECT.format(GROUND))
    drag(page, ax, ay, left + w * x - ax, top + h * y - ay)


def test_a_ger_is_carried_together_with_the_mouse(desk):
    to_the_site(desk)
    assert desk.js(f"[...{NOTE}.querySelectorAll('.races button')].map(b => b.disabled)") == [False, True, True, True]
    desk.js(f"{NOTE}.querySelector('.ways button').click()")
    carry(desk, pile("walls"))                               # a pile of several is opened, not carried
    assert desk.js(MOVES) == "0 moves"
    carry(desk, pile("crown"))
    desk.until(f"{ANSWER}.startsWith('First the inner rope')")
    carry(desk, pile("door"))
    desk.until(f"{MOVES} === '2 moves' && {pile('door')}.disabled")
    click(desk, pile("walls"))
    assert desk.js("document.querySelectorAll('.piece').length") == 3
    carry(desk, lath("walls-1"), .3, .75)                    # plain on the left: it begins at the door
    desk.until(f"{MOVES} === '3 moves' && !{lath('walls-1')}")
    carry(desk, lath("walls-0"), .5, 2)                      # let go outside: nothing happens
    assert desk.js(MOVES) == "3 moves" and desk.js("document.querySelector('.carried')") is None
    click(desk, lath("walls-2"))                             # or chosen, and then the place is pressed
    click(desk, GROUND)
    desk.until(f"{MOVES} === '4 moves'")
    click(desk, "document.querySelector('.builder .board button')")
    desk.until(f"{ANSWER}.startsWith('Taken back')")
    assert desk.js(MOVES) == "4 moves"


def test_a_ger_is_built_with_the_keys_and_kept(desk):
    to_the_site(desk)
    press(desk, "Enter")
    holds = ["door-0", ("walls-1", 1), ("walls-2", 5), ("walls-0", 8), "girth-0", "crown-0",
             ("poles-0", 0), ("poles-1", 6), ("poles-2", 3), ("poles-3", 9), ("felt-1", 1), ("felt-0", 7),
             "roof-0", "canvas-0", "ropes-0", "flap-0", ("band-1", 11), ("band-0", 2), ("band-2", 9)]
    for n, piece in enumerate(holds, 1):
        name, at = piece if isinstance(piece, tuple) else (piece, None)
        kind = name.split("-")[0]
        if desk.js(f"{lath(name)} === null"):
            desk.js(f"{pile(kind)}.focus()")
            press(desk, "Enter")
        desk.js(f"{lath(name)}.focus()")
        press(desk, "Enter")
        if at is not None:
            for _ in range(12):
                if desk.js(f"{ANSWER}.includes(': parts {at or 'door'},')"):
                    break
                press(desk, "ArrowRight")
            else:
                pytest.fail(f"{name} never came to {at}: {desk.js(ANSWER)}")
        press(desk, "Enter")
        assert desk.js(MOVES) == f"{n} move{'s' * (n > 1)}", (name, desk.js(ANSWER))
    assert desk.js(BESTS) == {"build-three": 19, "build": 1}                               # kept before the poster is there
    desk.until(NOTE)
    assert "19 moves: not one too many!" in desk.js(f"{NOTE}.textContent")
    assert names(desk, ".builder .ways button") == ["Next ger", "Build it again", "Other ger"]
    assert "1 of 4 gers built" in desk.js(f"{play(BUILD)}.closest('li').textContent")
    press(desk, "Enter")
    desk.until("document.querySelector('.builder .board b').textContent === 'Four walls'")
    press(desk, "Escape")
    assert desk.js(FOCUS) == "Go on"


def test_a_ger_with_a_finger_on_a_phone(site):  # noqa: F811
    page = Chrome()
    try:
        arrive(page, site, 390, 664, phone=True)
        to_the_site(page, tap)
        assert fits(page, ".builder") is True
        tap(page, f"{NOTE}.querySelector('.ways button')")
        x, y, w, h = page.js(RECT.format(GROUND))
        touch(page, "Start", middle(page, pile("door")))
        for part in (.4, .7, 1):
            touch(page, "Move", (x + w / 2, y + h + 60 - part * (h * .4 + 60)))
        touch(page, "End")
        page.until(f"{MOVES} === '1 move'")
        tap(page, pile("walls"))
        assert page.js(f"[{pile('walls')}.offsetWidth, {lath('walls-0')}.offsetWidth > 40]") == [0, True]   # instead of the heap
        assert fits(page, ".builder") is True
        tap(page, lath("walls-1"))
        tap(page, lath("walls-1"))                           # put down again
        tap(page, "document.querySelector('.builder .other')")
        assert page.js(f"{pile('walls')}.offsetWidth > 40") is True and page.js(MOVES) == "1 move"
        page.ask("Emulation.setDeviceMetricsOverride", width=750, height=340, deviceScaleFactor=1, mobile=True)
        page.until(f"innerWidth === 750 && {GROUND}.clientWidth > 380 && {GROUND}.clientHeight > 200")
        assert fits(page, ".builder") is True
        assert page.errors() == []
    finally:
        page.close()


STEPPE = "Steppe Explorer"
LETTER = "document.querySelector('.wander .curtain:not([hidden]) .poster')"
AIM = "document.querySelector('.wander .aim').textContent"
LINES = "document.querySelector('.talk:not([hidden]) .says')?.textContent"
MEET = "document.querySelector('.wander .does:not([hidden])')"
VISITED = "JSON.parse(localStorage.xp_progress).found"


def to_the_steppe(page, press=click):
    press(page, icon("Games"), *([2] if press is click else []))
    page.until(play(STEPPE))
    press(page, play(STEPPE))
    page.until(f"{LETTER}?.querySelector('.ways button:not(:disabled)')")


def test_the_steppe_with_the_keys_and_its_map(desk):
    to_the_steppe(desk)
    press(desk, "Enter")
    assert desk.js(AIM) == "Talk to grandma, beside the ger."
    key(desk, "ArrowRight")
    key(desk, "ArrowUp")
    desk.until(f"{MEET}?.ariaLabel === 'Talk: Grandma'")
    key(desk, " ")
    key(desk, " ", down=False)
    desk.until(f"{LINES}?.startsWith('You have sat')")
    key(desk, "ArrowUp", down=False)
    key(desk, "ArrowRight", down=False)
    for start in ("Find eight good places", "And help the herder"):
        press(desk, "Enter")
        desk.until(f"{LINES}?.startsWith('{start}')")
    press(desk, "Enter")
    desk.until(f"!{LINES} && {AIM}.startsWith('Talk to the herder')")
    assert desk.js(VISITED) == ["steppe:hello"]
    press(desk, "Escape")
    desk.until(LETTER)
    assert len(names(desk, ".notes button")) == 18
    desk.js("document.querySelector('.notes button').click()")
    assert "Walk round it three times" in desk.js("document.querySelector('.fact').textContent")
    desk.js(f"{LETTER}.querySelectorAll('.ways button')[1].click()")
    assert len(names(desk, ".notes button")) == 10
    assert "Animals 0 of 10" in desk.js("document.querySelector('.wander .board').textContent")
    press(desk, "Escape")
    assert desk.js(LETTER) is None
    click(desk, "document.querySelector('#clock')")          # who looks elsewhere finds the map open and nobody lost
    desk.until(LETTER)


def test_the_steppe_is_kept_until_one_starts_again(desk):
    kept = ["hello", "asked", "kid-0", "kid-1", "kid-2", "horse", "ovoo", "khulan"]
    desk.js(f"""import('./desktop/progress.js').then(({{discover, score}}) => {{
        discover('cat'); {kept}.forEach(id => discover('steppe:' + id)); score('steppe', 1); }})""")
    to_the_steppe(desk)
    assert "1 of 18 places seen" in desk.js(f"{play(STEPPE)}.closest('li').textContent")
    assert desk.js(f"{LETTER}.querySelector('.ways button').textContent") == "Go on"
    press(desk, "Enter")
    assert desk.js(AIM) == "See the land: 1 of 8 places for tea."
    press(desk, "Escape")
    desk.until(LETTER)
    assert names(desk, ".notes .known") == ["The ovoo"]
    desk.js(f"{LETTER}.querySelectorAll('.ways button')[1].click()")
    assert names(desk, ".notes .known") == ["Khulan, the wild ass"]
    desk.js("document.querySelector('.notes .known').click()")
    assert desk.js("document.querySelector('.fact').textContent").startswith("Near threatened. The southern Gobi.")
    desk.js(f"{LETTER}.querySelectorAll('.ways button')[2].click()")
    desk.until(f"{LETTER}.textContent.includes('will be forgotten')")
    desk.js(f"{LETTER}.querySelectorAll('.ways button')[1].click()")
    desk.until(f"{AIM} === 'Talk to grandma, beside the ger.'")
    assert desk.js(VISITED) == ["cat"]                         # what belongs to another game stays


def test_the_steppe_with_a_finger_on_a_phone(site):  # noqa: F811
    page = Chrome()
    try:
        arrive(page, site, 390, 664, phone=True)
        to_the_steppe(page, tap)
        assert fits(page, ".wander") is True
        tap(page, f"{LETTER}.querySelector('.ways button')")
        x, y, w, h = page.js(RECT.format("document.querySelector('.wander .steppe')"))
        unit = min(h / 420, w / 460)
        touch(page, "Start", (x + w / 2 + 80 * unit, y + h / 2 - 63 * unit))       # a tap on grandma goes to her and greets her
        touch(page, "End")
        page.until(f"{LINES}?.startsWith('You have sat')")
        assert fits(page, ".wander") is True
        for _ in range(3):
            tap(page, "document.querySelector('.talk button')")
        page.until(f"!{LINES} && {MEET}")
        assert fits(page, ".wander") is True
        touch(page, "Start", (x + w / 2, y + h - 90))          # a finger that stays down leads the way
        page.until(f"!{MEET}")
        touch(page, "End")
        page.ask("Emulation.setDeviceMetricsOverride", width=750, height=340, deviceScaleFactor=1, mobile=True)
        page.until("innerWidth === 750 && document.querySelector('.wander .steppe').clientWidth > 700")
        assert fits(page, ".wander") is True
        assert page.errors() == []
    finally:
        page.close()


KHUUR = "Morin Khuur"
SONG = "document.querySelector('.fiddler .curtain:not([hidden]) .poster')"
PLAYED = "document.querySelector('.fiddler .rank').textContent"
PLAYER = """(pick => {
    const pull = document.querySelector('.chord'), keys = ['KeyF', 'KeyJ'], ways = ['ArrowLeft', 'ArrowRight'];
    const send = (type, code) => pull.dispatchEvent(new KeyboardEvent(type, {code, key: code, bubbles: true}));
    window.playing = import('./desktop/games/khuur/songs.js').then(({SONGS, COUNT, read}) => {
        const {notes} = read(SONGS[pick]);
        let time = -COUNT, last, next = 0;
        requestAnimationFrame(function go(ms) {
            time += Math.min(.1, (ms - (last ?? ms)) / 1000);
            last = ms;
            for (; notes[next]?.t <= time; next++) {
                const {string, long, hold} = notes[next], code = (next % 2 ? keys : ways)[string];
                send('keydown', code);
                setTimeout(() => send('keyup', code), hold ? long * 900 / pace : 0);
            }
            if (notes[next]) requestAnimationFrame(go);
        });
        document.querySelector('.fiddler .curtain:not([hidden]) .ways button:nth-child(2)').click();
    }); })"""


def to_the_strings(page, press=click):
    press(page, icon("Games"), *([2] if press is click else []))
    page.until(play(KHUUR))
    page.js(f"{play(KHUUR)}.scrollIntoView()")                  # the list is longer than a phone
    press(page, play(KHUUR))
    page.until(f"{SONG}?.querySelector('.ways button:not(:disabled)')")


def test_a_song_on_the_morin_khuur_with_the_keys_and_kept(desk):
    desk.js("""window.made = 0;
        { const Real = AudioContext; window.AudioContext = class extends Real { constructor() { super(); made++; } } }""")
    to_the_strings(desk)
    assert desk.js(f"[...{SONG}.querySelectorAll('.races button')].map(b => b.disabled)") == [False, True, True, True]
    assert names(desk, ".fiddler .ways button") == ["Play with sound", "Play without"]
    hurry(desk, 3)
    desk.js(PLAYER + "(0)")
    desk.until(f"parseInt({PLAYED}) > 5")
    desk.until(SONG, seconds=30)
    kept = desk.js(BESTS)
    assert kept["khuur"] == 1 and kept["khuur-walk"] >= 60 and desk.js("made") == 0           # played without a sound
    assert names(desk, ".fiddler .ways button") == ["Next song", "Play it again", "Other song"]
    assert "1 of 4 songs played well" in desk.js(f"{play(KHUUR)}.closest('li').textContent")
    said = desk.js("""import('./desktop/games/khuur/view.js').then(({verdict}) => {
        const none = {clean: 0, near: 0, missed: 0, early: 0, late: 0, scratch: 0, let: 0}, notes = Array(50);
        const faults = [{missed: 30}, {scratch: 20}, {let: 4}, {early: 20}, {late: 20}].map(how => [30, how]);
        const parts = [[95, {}], [70, {}], ...faults];
        return parts.map(([percent, how]) => verdict(0, percent, {tally: {...none, ...how}, notes})); })""")
    assert [picture for _, picture, _ in said] == [2, 1, 0, 0, 0, 0, 0]
    advice = ["slipped by", "Wait for the note", "Hold the long", "little early", "little late"]
    for hint, piece in zip(said[2:], advice, strict=True):
        assert piece in hint[2]


def test_the_morin_khuur_rests_and_sounds_when_asked(desk):
    desk.js("""window.made = 0;
        { const Real = AudioContext; window.AudioContext = class extends Real { constructor() { super(); made++; } } }""")
    to_the_strings(desk)
    press(desk, "Enter")
    desk.until("made === 1")                                     # its own button for sound; the desktop stays as it was
    assert desk.js("localStorage.xp_sound ?? 'off'") == "off"
    press(desk, "Escape")
    desk.until(f"{SONG}?.textContent.includes('Go on')")
    press(desk, "Escape")
    assert desk.js(SONG) is None
    click(desk, "document.querySelector('#clock')")
    desk.until(SONG)


def test_the_morin_khuur_with_two_thumbs_on_a_phone(site):  # noqa: F811
    page = Chrome()
    try:
        arrive(page, site, 390, 664, phone=True)
        to_the_strings(page, tap)
        assert fits(page, ".fiddler") is True
        tap(page, f"{SONG}.querySelectorAll('.ways button')[1]")
        assert fits(page, ".fiddler") is True
        both = [middle(page, f"document.querySelectorAll('.chord')[{n}]") for n in (0, 1)]
        touch(page, "Start", *both)
        assert page.js("document.querySelectorAll('.chord.on').length") == 2
        touch(page, "End")
        assert page.js("document.querySelectorAll('.chord.on').length") == 0
        page.ask("Emulation.setDeviceMetricsOverride", width=750, height=340, deviceScaleFactor=1, mobile=True)
        page.until("innerWidth === 750 && document.querySelector('.fiddler .steppe').clientWidth > 700")
        assert fits(page, ".fiddler") is True
        assert page.errors() == []
    finally:
        page.close()


def test_on_a_phone(phone):
    assert titles(phone) == ["About Me"]                     # nothing else opens by itself
    x, y, w, h = box(phone, "About Me")
    assert (x, w, y + h) == (4, 382, 796)                    # across the screen, directly above the taskbar
    assert phone.js("document.querySelector('.about img').getBoundingClientRect().right <= "
                    "document.querySelector('.about p').getBoundingClientRect().left")
    assert names(phone, "#icons .item") == DESKTOP
    tap(phone, icon("Recycle Bin"))
    phone.until(win("Recycle Bin"))
    assert box(phone, "Recycle Bin") == [4, 4, 382, 792]
    assert phone.js(RECT.format("document.querySelector('#taskbar')")) == [0, 800, 390, 44]
    assert phone.js("document.documentElement.scrollWidth") == 390
    phone.js(f"{win('Recycle Bin')}.querySelector('.close').click()")
    small = """[...document.querySelectorAll('button, input, .foot a')].filter(e => e.checkVisibility() &&
        e.getBoundingClientRect().height < 36).map(e => e.textContent || e.name)"""
    wide = "[...document.querySelectorAll('.body, .read, .files')].filter(e => e.scrollWidth > e.clientWidth + 1).length"
    for name in DESKTOP:
        if name != "CV_Altanbagana.pdf":
            tap(phone, icon(name))
            phone.until(win(name))
            assert phone.js(small) == [], name
            assert phone.js(wide) == 0, name
            phone.js(f"{win(name)}.querySelector('.close').click()")

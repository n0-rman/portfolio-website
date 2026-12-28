"""The desktop in a real browser: a real mouse and a real finger, on the real server with a stand-in for the model."""
import json, re, time
from pathlib import Path

import pytest

from tests.browser import CHROME, Chrome
from tests.test_page import prices, site  # noqa: F401  (fixtures)

ROOT = Path(__file__).resolve().parent.parent

pytestmark = [pytest.mark.browser, pytest.mark.skipif(not CHROME, reason="needs Google Chrome")]
ICONS = "[...document.querySelectorAll('#icons .item')]"
FX = "FX Forecaster / Backtester"
DESKTOP = ["Computer", FX, "CV_Altanbagana.pdf", "Contact", "Recycle Bin"]
ABOUT = ("Hello welcome and here is my portfolio, I am Altanbagana and I am interested in Economics, Programming / Development "
         "and AI. I am 18 and I would love to work with you!")
RECT = "(r => [r.x, r.y, r.width, r.height])({}.getBoundingClientRect())"


@pytest.fixture(scope="module")
def browser():
    chrome = Chrome()
    yield chrome
    chrome.close()


def arrive(browser, site, width=1440, height=900, phone=False):  # noqa: F811
    browser.resize(width, height, phone)
    browser.calm()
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


def menu(page, *path):
    page.click("#start-button")
    for name in path:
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
    assert desk.js(f"[...{win('About Me')}.querySelectorAll('.title button')].map(b => b.ariaLabel)") == ["Minimize"]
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
    assert entries == ["Settings", "Impressum", "Datenschutz", "All Programs", "Games", "Layer Shift"]
    assert not set(entries) & set(DESKTOP) and "About Me" not in entries + DESKTOP
    assert desk.js("document.querySelectorAll('#tray button').length") == 0


def test_windows(desk):
    click(desk, icon(FX), 2)
    x, y, w, h = box(desk, FX)
    assert (w, h) == (1000, 680)
    drag(desk, x + 200, y + 12, 100, 60)                     # not over the icons
    assert box(desk, FX) == [x + 100, y + 60, w, h]
    x, y = x + 100, y + 60
    drag(desk, x + w - 1, y + h - 1, 40, 30)                 # each corner moves its own two sides
    assert box(desk, FX) == [x, y, w + 40, h + 30]
    drag(desk, x + 1, y + 200, -20, 0)
    assert box(desk, FX) == [x - 20, y, w + 60, h + 30]
    drag(desk, x + 200, y - 1, 0, -25)
    assert box(desk, FX) == [x - 20, y - 25, w + 60, h + 55]
    shape = box(desk, FX)

    click(desk, icon("Contact"), 2)
    assert titles(desk) == ["About Me", FX, "Contact"]
    above = f"+{win('Contact')}.style.zIndex > +{win(FX)}.style.zIndex"
    assert desk.js(above)
    x, y, w, h = shape
    drag(desk, x + 4, y + h - 40, 0, 0)                      # a press on the one behind brings it to the front
    assert not desk.js(above)
    assert desk.js("[...document.querySelectorAll('.task')].map(b => [b.textContent, b.getAttribute('aria-pressed')])") == [
        ["About Me", "false"], [FX, "true"], ["Contact", "false"]]

    click(desk, f"{win(FX)}.querySelector('.max')")
    assert box(desk, FX) == [0, 0, 1440, 870]                # everything but the taskbar
    click(desk, f"{win(FX)}.querySelector('.max')")
    assert box(desk, FX) == shape
    click(desk, f"{win(FX)}.querySelector('.min')")
    assert not shown(desk, FX)
    assert desk.js(f"{win('Contact')}.classList.contains('active')")
    click(desk, task(FX))
    assert box(desk, FX) == shape
    click(desk, f"{win(FX)}.querySelector('.close')")
    assert titles(desk) == ["About Me", "Contact"]
    assert names(desk, ".task") == ["About Me", "Contact"]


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


def test_the_recycle_bin_holds_nothing(desk):
    click(desk, icon("Recycle Bin"), 2)
    body = f"{win('Recycle Bin')}.querySelector('.body')"
    assert desk.js(f"[{body}.textContent, {body}.querySelectorAll('button, input, a').length]") == ["Nothing in here.", 0]


def test_contact_is_a_message_and_one_row(desk):
    click(desk, icon("Contact"), 2)
    body = f"{win('Contact')}.querySelector('.body')"
    assert desk.js(f"[...{body}.querySelectorAll('button, a')].map(e => e.textContent)") == ["Send", "instagram.com/altabishee"]
    assert desk.js(f"[...{body}.querySelectorAll('input, textarea')].map(e => e.name)") == ["", "subject", "message"]
    assert desk.js(f"{body}.querySelector('input').readOnly")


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
    assert desk.js("[...document.querySelectorAll('#scene img')].every(i => i.complete && i.naturalWidth > 0)")
    assert desk.js("getComputedStyle(document.querySelector('.night')).opacity") == "1"
    desk.open("about:blank")
    desk.open(site.replace("forecast.html", "desktop.html"))
    assert desk.js("document.documentElement.dataset.theme") == "dark"
    menu(desk, "Settings")
    assert desk.js(CHOSEN) == ["Dark", "Off"]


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
    click(page, icon(FX), 2)
    click(page, button(FX, "Start"))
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
    assert titles(desk) == ["About Me", FX]                  # the same window
    inside = forecast(desk, INSIDE, prices)
    desk.js("inner.document.querySelector('#tools .back').click()")          # its way back shows the project again
    assert titles(desk) == ["About Me", FX]
    assert desk.js("document.querySelectorAll('iframe').length") == 0
    assert desk.js(f"{button(FX, 'Start')}.checkVisibility()")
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
    assert titles(desk) == ["About Me", FX]
    assert desk.js(f"!document.querySelector('iframe') && {button(FX, 'Start')}.checkVisibility()")


def test_going_back_during_a_request_raises_no_error_box(desk):
    open_tool(desk)
    desk.js(f"""window.inner = {INSIDE}; inner.fetch('/api/setup').catch(() => 0);
        inner.document.querySelector('#tools .back').click()""")
    time.sleep(.5)
    assert titles(desk) == ["About Me", FX]


def test_without_the_server_there_is_an_error_box(desk):
    desk.js("window.real = window.fetch; window.fetch = () => Promise.reject(new TypeError('Failed to fetch'))")
    click(desk, icon(FX), 2)
    click(desk, button(FX, "Start"))
    desk.until("document.querySelector('[role=alertdialog]')")
    assert "cannot reach its server" in desk.js("document.querySelector('[role=alertdialog]').textContent")
    assert desk.js("document.querySelectorAll('iframe').length") == 0
    answer = "[...document.querySelectorAll('[role=alertdialog] .btn')].find(b => b.textContent === '{}').click()"
    desk.js(answer.format("Cancel"))
    assert titles(desk) == ["About Me", FX]
    assert desk.js(f"{button(FX, 'Start')}.checkVisibility()")
    click(desk, button(FX, "Start"))
    desk.until("document.querySelector('[role=alertdialog]')")
    desk.js("window.fetch = window.real")
    desk.js(answer.format("Try again"))
    desk.until("document.querySelector('.win:not(.starting) iframe')")
    assert titles(desk) == ["About Me", FX]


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


def play(page, right):
    """One cake: the order as it stands on the ticket, or with another topping."""
    page.until("!document.querySelector('.part[aria-pressed=true]') && document.querySelector('.curtain').hidden")
    page.js(f"""[...document.querySelectorAll('.ticket li')].forEach((li, i) => {{
        const row = [...document.querySelectorAll('.choices')[i].querySelectorAll('button')];
        const wanted = row.find(b => b.textContent === li.textContent);
        ({json.dumps(right)} || i < 4 ? wanted : row.find(b => b !== wanted)).click();
    }}); document.querySelector('.send').click()""")


def test_sound_is_off_until_it_is_asked_for(desk):
    desk.js("""window.made = 0;
        { const Real = AudioContext; window.AudioContext = class extends Real { constructor() { super(); made++; } } }""")
    click(desk, icon("Contact"), 2)
    menu(desk, "Settings")
    assert desk.js("made") == 0
    click(desk, "[...document.querySelectorAll('.choice')].find(c => c.textContent === 'On')")
    assert desk.js("[made, localStorage.xp_sound]") == [1, "on"]


def test_every_sound_is_heard_and_none_is_too_loud(desk):
    calls = [call for file in (ROOT / "desktop").glob("*.js") for call in re.findall(r"\bplay\(([^)]*)\)", file.read_text())]
    sounds = sorted({name for call in calls for name in re.findall(r"'(\w+)'", call)})
    assert len(sounds) == 10
    click(desk, icon("Contact"))                            # a page is silent until it is touched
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


def test_the_game_from_start_to_win_and_lose(desk):
    assert "Layer Shift" not in names(desk, "#icons .item")
    click(desk, "document.querySelector('#start-button')")
    for name in ("All Programs", "Games", "Layer Shift"):    # the way a mouse goes: over an entry, then a click
        entry = f"[...document.querySelectorAll('#start .entry')].find(b => b.textContent === '{name}')"
        mouse(desk, "Moved", *middle(desk, entry))
        time.sleep(.4)
        click(desk, entry)
    poster = "document.querySelector('.curtain:not([hidden]) .poster')"
    desk.js(f"{poster}.querySelector('button').click()")
    for _ in range(15):
        play(desk, True)
    desk.until(f"{poster}?.textContent.includes('Shift done')", 10)
    assert desk.js("+document.querySelector('.board b').textContent") > 1500
    desk.js(f"{poster}.querySelector('button').click()")
    assert desk.js("document.querySelector('.board b').textContent") == "0"
    for _ in range(3):
        play(desk, False)
    desk.until(f"{poster}?.textContent.includes('You are fired')", 10)


def test_on_a_phone(phone):
    assert titles(phone) == ["About Me"]                     # nothing else opens by itself
    x, y, w, h = box(phone, "About Me")
    assert (x, w, y + h) == (4, 382, 796)                    # across the screen, directly above the taskbar
    assert phone.js("document.querySelector('.about img').getBoundingClientRect().right <= "
                    "document.querySelector('.about p').getBoundingClientRect().left")
    assert names(phone, "#icons .item") == DESKTOP
    tap(phone, icon("Contact"))
    phone.until(win("Contact"))
    assert box(phone, "Contact") == [4, 4, 382, 792]
    assert phone.js(RECT.format("document.querySelector('#taskbar')")) == [0, 800, 390, 44]
    assert phone.js("document.documentElement.scrollWidth") == 390
    phone.js(f"{win('Contact')}.querySelector('.close').click()")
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

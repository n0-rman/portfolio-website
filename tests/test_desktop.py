"""The desktop in a real browser: a real mouse and a real finger, on the real server with a stand-in for the model."""
import json, re, time

import pytest

from tests.browser import CHROME, Chrome
from tests.test_page import prices, site  # noqa: F401  (fixtures)

pytestmark = [pytest.mark.browser, pytest.mark.skipif(not CHROME, reason="needs Google Chrome")]
ICONS = "[...document.querySelectorAll('#icons .item')]"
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


def test_one_screen_and_nothing_to_scroll(desk):
    assert desk.js("[document.documentElement.scrollHeight, document.documentElement.scrollWidth, scrollY]") == [900, 1440, 0]
    parts = "['#ground', '#icons', '#about', '#taskbar', '#start-button', '#clock']"
    assert desk.js(f"{parts}.filter(s => !document.querySelector(s).checkVisibility())") == []
    assert titles(desk) == ["FX Forecaster"]                 # as the desk was left
    menu(desk)
    assert not desk.js("document.querySelector('#start').hidden")
    about = "Hello welcome and here is my portfolio, I am Altanbagana and I am interested in Economics, Programming / Development"
    assert about in desk.js("document.querySelector('#about p').textContent")


def test_windows(desk):
    x, y, w, h = box(desk, "FX Forecaster")
    drag(desk, x + 200, y + 12, -150, 60)
    assert box(desk, "FX Forecaster") == [x - 150, y + 60, w, h]
    x, y = x - 150, y + 60
    drag(desk, x + w - 1, y + h - 1, 40, 30)                 # each corner moves its own two sides
    assert box(desk, "FX Forecaster") == [x, y, w + 40, h + 30]
    drag(desk, x + 1, y + 200, -20, 0)
    assert box(desk, "FX Forecaster") == [x - 20, y, w + 60, h + 30]
    drag(desk, x + 200, y - 1, 0, -25)
    assert box(desk, "FX Forecaster") == [x - 20, y - 25, w + 60, h + 55]
    shape = box(desk, "FX Forecaster")

    click(desk, icon("Contact"), 2)
    assert titles(desk) == ["FX Forecaster", "Contact"]
    above = f"+{win('Contact')}.style.zIndex > +{win('FX Forecaster')}.style.zIndex"
    assert desk.js(above)
    x, y, w, h = shape
    drag(desk, x + 4, y + h - 40, 0, 0)                      # a press on the one behind brings it to the front
    assert not desk.js(above)
    assert desk.js("[...document.querySelectorAll('.task')].map(b => [b.textContent, b.getAttribute('aria-pressed')])") == [
        ["FX Forecaster", "true"], ["Contact", "false"]]

    click(desk, f"{win('FX Forecaster')}.querySelector('.max')")
    assert box(desk, "FX Forecaster") == [0, 0, 1440, 870]   # everything but the taskbar
    click(desk, f"{win('FX Forecaster')}.querySelector('.max')")
    assert box(desk, "FX Forecaster") == shape
    click(desk, f"{win('FX Forecaster')}.querySelector('.min')")
    assert not desk.js(f"{win('FX Forecaster')}.checkVisibility({{visibilityProperty: true}})")
    assert desk.js(f"{win('Contact')}.classList.contains('active')")
    click(desk, "document.querySelector('.task')")
    assert box(desk, "FX Forecaster") == shape
    click(desk, f"{win('FX Forecaster')}.querySelector('.close')")
    assert titles(desk) == ["Contact"]
    assert desk.js("document.querySelectorAll('.task').length") == 1


def test_about_can_be_moved_closed_and_brought_back(desk):
    x, y, _, h = desk.js(RECT.format("document.querySelector('#about')"))
    drag(desk, x + 60, y + h - 6, -90, 200)
    assert desk.js(RECT.format("document.querySelector('#about')"))[:2] == [x - 90, y + 200]
    click(desk, "document.querySelector('#about .close')")
    assert not desk.js("document.querySelector('#about').checkVisibility()")
    menu(desk, "About me")
    assert desk.js("document.querySelector('#about').checkVisibility()")


def test_the_explorer_shows_the_desktop(desk):
    names = desk.js(f"{ICONS}.map(b => b.textContent)")
    click(desk, icon("Computer"), 2)
    files = "[...document.querySelectorAll('.files .item')]"
    assert desk.js("document.querySelector('.address').textContent") == "C:\\user\\altanbagana\\desktop\\"
    assert desk.js(f"{files}.map(b => b.textContent)") == names
    click(desk, f"{files}.find(b => b.textContent === 'Interests')", 2)
    assert titles(desk) == ["FX Forecaster", "Computer", "Interests"]
    desk.js(f"{win('Interests')}.querySelector('.close').click()")
    for _ in range(3):
        desk.js("document.querySelector('.tools .btn').click()")
    assert desk.js("document.querySelector('.address').textContent") == "C:\\"
    assert desk.js(f"[{files}[0].textContent, document.querySelector('.tools .btn').disabled]") == ["user", True]


CHOSEN = "[...document.querySelectorAll('.control input:checked')].map(i => i.parentElement.textContent)"


def test_settings_survive_a_reload(desk, site):  # noqa: F811
    assert desk.js("[document.documentElement.dataset.theme, localStorage.length]") == ["light", 0]
    menu(desk, "Settings")
    assert desk.js(CHOSEN) == ["Light", "Off"]
    click(desk, "[...document.querySelectorAll('.choice')].find(c => c.textContent === 'Dark')")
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


def open_tool(page, name):
    click(page, icon(name), 2)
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
    open_tool(desk, "Forecaster")
    inside = forecast(desk, INSIDE, prices)
    desk.js("inner.document.querySelector('#tools .back').click()")          # its way back closes the window
    assert titles(desk) == ["FX Forecaster"]
    desk.open("about:blank")
    desk.open(site)
    desk.js("sessionStorage.clear()")
    desk.open("about:blank")
    desk.open(site)
    assert forecast(desk, "window", prices) == inside
    assert re.search(r"\d\.\d{4}", inside)


def test_without_the_server_there_is_an_error_box(desk):
    desk.js("window.fetch = () => Promise.reject(new TypeError('Failed to fetch'))")
    click(desk, icon("Backtester"), 2)
    desk.until("document.querySelector('[role=alertdialog]')")
    assert "cannot reach its server" in desk.js("document.querySelector('[role=alertdialog]').textContent")
    assert desk.js("document.querySelectorAll('iframe').length") == 0
    desk.js("[...document.querySelectorAll('[role=alertdialog] .btn')].find(b => b.textContent === 'Cancel').click()")
    assert titles(desk) == ["FX Forecaster"]


def test_a_server_that_stops_later_is_noticed(desk):
    open_tool(desk, "Backtester")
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
    assert desk.js("made") == 0
    click(desk, "document.querySelector('#tray-sound')")
    assert desk.js("[made, localStorage.xp_sound, document.querySelector('#tray-sound').ariaLabel]") == [1, "on", "Sound is on"]


def test_the_game_from_start_to_win_and_lose(desk):
    assert "Layer Shift" not in desk.js(f"{ICONS}.map(b => b.textContent).join()")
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
    assert titles(phone) == []                               # nothing opens by itself
    tap(phone, icon("Contact"))
    phone.until("document.querySelector('.win')")
    x, y, w, h = box(phone, "Contact")
    assert (x, y, w, h) == (4, 4, 382, 792)
    assert phone.js(RECT.format("document.querySelector('#taskbar')")) == [0, 800, 390, 44]
    assert phone.js("document.documentElement.scrollWidth") == 390
    phone.js("document.querySelector('.win .close').click()")
    small = """[...document.querySelectorAll('button, input')].filter(e => e.checkVisibility() &&
        e.getBoundingClientRect().height < 36).map(e => e.textContent || e.name)"""
    wide = "[...document.querySelectorAll('.body, .read, .pane, .files')].filter(e => e.scrollWidth > e.clientWidth + 1).length"
    for name in phone.js(f"{ICONS}.map(b => b.textContent)"):
        if name not in ("CV_Altanbagana.pdf", "Forecaster", "Backtester", "About me"):
            tap(phone, icon(name))
            phone.until("document.querySelector('.win')")
            assert phone.js(small) == [], name
            assert phone.js(wide) == 0, name
            phone.js("document.querySelector('.win .close').click()")

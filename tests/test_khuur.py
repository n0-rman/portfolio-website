"""The rules of the morin khuur, played in a real browser: the songs can be played, and only by whoever keeps the time."""
import pytest

from tests.browser import CHROME, Chrome
from tests.test_page import site  # noqa: F401  (fixture)

pytestmark = [pytest.mark.browser, pytest.mark.skipif(not CHROME, reason="needs Google Chrome")]
PLAYER = """Promise.all(['rules', 'songs'].map(name =>
    import(`./desktop/games/khuur/${name}.js`))).then(([rules, {SONGS, read}]) => {
  /* Plays a whole song: every note `off(i)` seconds beside its time, long ones for `part` of their length. */
  const perform = (n, off = () => 0, part = 1) => {
    const state = rules.start(n), touches = state.notes.flatMap(({t, long, string, hold}, i) => {
      const from = t + off(i);
      return [[from, 'press', string], [from + (hold ? long * part - .15 : long / 3), 'lift', string]];
    }).sort((a, b) => a[0] - b[0]);
    while (!state.over) {
      const {now} = state;
      while (touches.length && touches[0][0] <= now + 1 / 60) {
        const [at, what, string] = touches.shift();
        rules[what](state, string, at);
      }
      rules.step(state, 1 / 60);
    }
    return state;
  };
  Object.assign(window, {rules, SONGS, read, perform});
})"""


@pytest.fixture
def khuur(site):  # noqa: F811
    browser = Chrome()
    browser.open(site.replace("forecast.html", "desktop.html"))
    browser.js(PLAYER)
    yield browser
    assert browser.errors() == []
    browser.close()


def test_every_song_can_be_played_to_the_last_note(khuur):
    songs = khuur.js("""SONGS.map((song, n) => {
      const {notes, ends} = read(song), state = perform(n), gap = [0, 1].flatMap(string => {
        const own = notes.filter(note => note.string === string);
        return own.slice(1).map((note, i) => note.t - own[i].t);
      });
      return {share: rules.share(state), longest: state.longest, notes: notes.length, ends, pace: notes.length / ends,
        gap: Math.min(...gap), both: new Set(notes.map(({string}) => string)).size,
        early: notes[0].t, late: notes.at(-1).t < ends};
    })""")
    assert len(songs) == 4 and [song["share"] for song in songs] == [100] * 4
    for song in songs:
        assert song["longest"] == song["notes"] and 40 < song["ends"] < 60 and song["both"] == 2
        assert song["early"] == 0 and song["late"]
        assert song["gap"] > .19                                 # two strokes on one string are never closer than that
    paces = [song["pace"] for song in songs]
    assert paces == sorted(paces) and paces[3] > 4 * paces[0]     # each song asks for more than the one before


def test_time_counts(khuur):
    seen = khuur.js("""SONGS.map((_, n) => {
      const mad = rules.start(n), mute = rules.start(n);
      while (!mad.over) {
        rules.step(mad, .05);
        for (const string of [0, 1]) { rules.press(mad, string); rules.lift(mad, string); }
      }
      while (!mute.over) rules.step(mute, .05);
      const loose = perform(n, i => i % 2 ? .05 : -.05), short = perform(n, () => 0, .4);
      const shares = [loose, perform(n, () => .1), perform(n, () => .3), short, mad];
      return [...shares.map(rules.share), [rules.share(mute), mute.mood, mute.tally.missed === mute.notes.length]];
    })""")
    for clean, late, wrong, short, mash, silent in seen:
        assert clean == 100 and 50 <= late < 70 and wrong < 40 and short < 100
        assert mash < 5 and silent == [0, 0, True]                # who strikes all the time scratches more than they hit


def test_a_note_belongs_to_its_string_and_a_long_one_is_held(khuur):
    seen = khuur.js("""(() => {
      /* D, the thick string, long; before the song one may try the strings */
      const state = rules.start(0), [first] = state.notes, kinds = [rules.press(state, 0).free];
      rules.step(state, 3.4);
      kinds.push(rules.press(state, 1).type, rules.press(state, 0).type, state.points);
      rules.step(state, .3);
      kinds.push(rules.lift(state, 0).type, rules.lift(state, 0) ?? null);
      kinds.push(state.points, state.tally.let, first.hold);
      const other = rules.start(0);
      rules.step(other, 3.4); rules.press(other, 0);
      for (let n = 0; n < 110; n++) for (const {type} of rules.step(other, 1 / 60)) kinds.push(type);
      return [...kinds, other.points];
    })()""")
    assert seen == [True, "scratch", "hit", 2, "let", None, 2, 1, True, "held", "miss", 4]


def test_hooves_and_tones_come_once_each(khuur):
    """However the time is cut into pictures, nothing sounds twice and nothing is left out."""
    seen = khuur.js("""SONGS.map((song, n) => {
      const {ends} = read(song), whole = rules.beats(n, -3.4, ends + 1), cut = [];
      for (let t = -3.4; t < ends + 1; t += .017) cut.push(...rules.beats(n, t, Math.min(ends + 1, t + .017)));
      return [whole.length, cut.length, whole.filter(([name]) => name === 'tick').length, whole.every(([, t]) => t < ends)];
    })""")
    for whole, cut, count, inside in seen:
        assert whole == cut and count == 4 and inside


def test_after_a_rest_the_song_goes_on_a_little_earlier(khuur):
    seen = khuur.js("""(() => {
      const state = rules.start(1);
      rules.step(state, 3.4); rules.press(state, 0); rules.step(state, 2);
      const {points, now} = state, missed = state.tally.missed;
      rules.resume(state);
      const back = now - state.now;
      rules.step(state, .5);
      return [Math.round(back * 10) / 10, state.points === points, state.tally.missed === missed, state.held];
    })()""")
    assert seen == [1.6, True, True, [None, None]]

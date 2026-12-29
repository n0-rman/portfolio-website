"""The rules of Build a Ger, played in a real browser but without a picture: every ger can be built, and only so that it holds."""
import pytest

from tests.browser import CHROME, Chrome
from tests.test_page import site  # noqa: F401  (fixture)

pytestmark = [pytest.mark.browser, pytest.mark.skipif(not CHROME, reason="needs Google Chrome")]
BUILDER = """import('./desktop/games/build/rules.js').then(rules => {
  const {KINDS, back, build, full, left, places, start} = rules;
  /* Every way to lay all pieces of a kind that holds, each as the ger that comes of it; no more than `most`. */
  const ways = (state, kind, most = 1e3) => {
    const found = new Map();
    (function go() {
      if (found.size >= most) return;
      const lies = state.set.map(({id, at}) => id + at).sort().join();
      if (full(state, kind)) return void found.set(lies, structuredClone(state));
      for (const piece of left(state)) if (piece.kind === kind) for (const at of places(state, piece)) {
        if (!build(state, piece.id, at)) { go(); back(state); }
      }
    })();
    return [...found.values()];
  };
  /* A ger that is built until `last` comes. */
  const upto = (n, last) => {
    let state = start(n);
    for (const kind of Object.keys(KINDS)) {
      if (kind === last) break;
      if (kind in rules.FILLS) [state] = ways(state, kind, 1); else build(state, kind + '-0');
    }
    state.moves = state.set.length;
    return state;
  };
  Object.assign(window, {rules, ways, upto});
})"""


@pytest.fixture
def ger(site):  # noqa: F811
    browser = Chrome()
    browser.open(site.replace("forecast.html", "desktop.html"))
    browser.js(BUILDER)
    yield browser
    assert browser.errors() == []
    browser.close()


def test_every_ger_can_be_built_in_the_fewest_moves(ger):
    """Whichever way the walls are closed, poles and felt can follow: nobody is led into a ring that has no end."""
    seen = ger.js("""rules.LEVELS.map((level, n) => {
      const rings = ways(upto(n, 'walls'), 'walls'), open = rings.map(state => {
        for (const kind of ['girth', 'crown']) rules.build(state, kind + '-0');
        const [poles] = ways(state, 'poles', 1);
        return poles ? ways(poles, 'felt').length : 0;
      });
      const state = upto(n); return {rings: rings.length, open, done: rules.done(state), moves: state.moves, few: level.few};
    })""")
    assert len(seen) == 4
    for level in seen:
        assert level["rings"] >= 1 and all(level["open"]) and level["done"] is True
        assert level["moves"] == level["few"]
    assert [level["few"] for level in seen] == sorted(level["few"] for level in seen)


def test_what_comes_too_early_does_not_hold(ger):
    seen = ger.js("""Object.keys(rules.KINDS).slice(1).map(kind => {
      const {after, early} = rules.KINDS[kind], state = upto(1, after), before = state.set.length;
      const piece = rules.left(state).find(p => p.kind === kind);
      const said = rules.build(state, piece.id, rules.places(state, piece)[0]);
      return [said === early, state.set.length === before, state.moves === before + 1];
    })""")
    assert seen == [[True, True, True]] * 10


def test_walls_poles_felt_and_pattern_each_have_their_rule(ger):
    seen = ger.js("""(() => {
      const say = {}, put = (state, id, at) => rules.build(state, id, at) ?? 'holds';
      let s = upto(0, 'walls');                                     /* 0: red to door, 1: door to blue, 2: blue to red */
      say.walls = [[0, 1], [1, 1], [0, 5], [2, 5], [0, 8]].map(([n, at]) => put(s, 'walls-' + n, at));
      say.closed = rules.full(s, 'walls');
      s = upto(0, 'poles');
      say.poles = [put(s, 'poles-0', 11), put(s, 'poles-1', 2), put(s, 'poles-1', 5)];
      say.level = Math.hypot(...Object.values(rules.tilt(s))) < .001;
      s = upto(0, 'felt');                                          /* the walls are tied at 5 and 8 */
      say.felt = [rules.joints(s, 'walls').sort(), put(s, 'felt-1', 1), put(s, 'felt-0', 7)];
      s = upto(0, 'band');
      say.band = [put(s, 'band-1', 0), put(s, 'band-1', 11), put(s, 'band-0', 2), put(s, 'band-2', 9), rules.done(s)];
      s = upto(1, 'band');
      say.twins = [put(s, 'band-0', 2), put(s, 'band-1', 10), put(s, 'band-4', 9)];
      return say;
    })()""")
    assert ["plain end" in said or said for said in seen["walls"]] == [True, "holds", True, "holds", "holds"]
    assert seen["closed"] is True
    assert seen["poles"] == ["holds", "The crown tips over! Too much lies on one side.", "holds"] and seen["level"]
    assert seen["felt"] == [[5, 8], "holds", "holds"]
    assert "in the middle" in seen["band"][0] and seen["band"][1:4] == ["holds"] * 3
    assert seen["twins"][0] == "holds" and "looks different" in seen["twins"][1] and seen["twins"][2] == "holds"
    tied, said = ger.js("(s => [rules.joints(s, 'walls').includes(3), rules.build(s, 'felt-1', 1)])(upto(2, 'felt'))")
    assert tied and "seam lies on a joint" in said


def test_the_last_piece_can_be_taken_back_but_the_move_is_spent(ger):
    seen = ger.js("""(() => {
      const s = upto(1, 'poles'), first = rules.loose(s);
      rules.build(s, 'poles-0', 0); const moves = s.moves, taken = rules.back(s).id;
      return [first, taken, s.moves === moves, rules.back(s) ?? null, rules.left(s).some(p => p.id === 'poles-0')];
    })()""")
    assert seen == [False, "poles-0", True, None, True]     # the crown stays: it is not one of several

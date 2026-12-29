"""The rules of Steppe Explorer, played in a real browser: all can be found, and the river holds back who walks."""
import pytest

from tests.browser import CHROME, Chrome
from tests.test_page import site  # noqa: F401  (fixture)

pytestmark = [pytest.mark.browser, pytest.mark.skipif(not CHROME, reason="needs Google Chrome")]
WALKER = """Promise.all(['rules', 'land', 'world'].map(name =>
    import(`./desktop/games/steppe/${name}.js`))).then(([rules, land, world]) => {
  const GRID = 12, key = (a, b) => a + ' ' + b, {SPOTS} = land;
  /* Every point of a grid to which one can walk from here, each with the one before it.
     The search ends where `there(state)` is so. */
  const reach = (state, there = () => false) => {
    const from = [Math.round(state.x / GRID), Math.round(state.y / GRID)], open = [from];
    const before = new Map([[key(...from), null]]);
    let end;
    for (const [a, b] of open) {
      if (there({...state, x: a * GRID, y: b * GRID})) { end = [a, b]; break; }
      for (const [c, d] of [[a + 1, b], [a - 1, b], [a, b + 1], [a, b - 1]]) {
        if (before.has(key(c, d)) || !rules.free(state, c * GRID, d * GRID)) continue;
        before.set(key(c, d), [a, b]);
        open.push([c, d]);
      }
    }
    return {before, open, end};
  };
  const go = (state, x, y, events) => {
    for (let n = 0; n < 60; n++) {
      const seen = rules.step(state, {goal: [x, y]}, 1 / 60);
      events.push(...seen);
      if (seen.some(({type}) => type === 'there')) return;
    }
  };
  /* Walks step by step to the nearest point from which `there(state)` is so. Returns all that happened. */
  const walk = (state, there) => {
    const {before, end} = reach(state, there), events = [], way = [];
    if (!end) throw Error('no way there');
    for (let at = end; at; at = before.get(key(...at))) way.unshift(at);
    for (const [a, b] of way) go(state, a * GRID, b * GRID, events);
    return events;
  };
  const close = (id, now) => [[-4, 0], [4, 0], [0, -4], [0, 4]].every(
    ([x, y]) => rules.near({...now, x: now.x + x, y: now.y + y})?.id === id);
  const visit = (state, id) => { walk(state, now => close(id, now)); return rules.act(state); };
  const pass = (state, [x, y]) => walk(state, now => Math.hypot(now.x - x, now.y - y) < 18);
  const round = (state, times, way = 1) => {
    const events = [];
    for (let turn = 0; turn <= times * 360 + 8; turn += 2) {
      const a = way * turn / 180 * Math.PI, goal = [SPOTS.ovoo[0] + 130 * Math.cos(a), SPOTS.ovoo[1] - 10 + 75 * Math.sin(a)];
      for (let n = 0; n < 8; n++) events.push(...rules.step(state, {goal}, 1 / 60));
    }
    return events.map(({type}) => type).filter(type => type === 'round' || type === 'place');
  };
  Object.assign(window, {rules, land, world, reach, visit, pass, round});
})"""


@pytest.fixture
def steppe(site):  # noqa: F811
    browser = Chrome()
    browser.open(site.replace("forecast.html", "desktop.html"))
    browser.js(WALKER)
    yield browser
    assert browser.errors() == []
    browser.close()


def test_the_whole_land_can_be_found(steppe):
    """One walk from the first word of grandma to her last, in an order that a visitor could take."""
    seen = steppe.js("""(() => {
      const {SPOTS, KIDS, BONES} = land, state = rules.start(), tell = {}, places = ids => ids.map(id => visit(state, id).place);
      tell.first = visit(state, 'grandma').words[0];
      visit(state, 'girl');
      visit(state, 'herder');
      tell.led = KIDS.flatMap(at => pass(state, at)).filter(({type}) => type === 'kid').length;
      pass(state, [SPOTS.herder[0], SPOTS.herder[1] + 60]);
      for (let n = 0; n < 200; n++) rules.step(state, {}, 1 / 60);
      tell.kids = state.kids.map(kid => kid.home);
      visit(state, 'herder');
      tell.rides = rules.rides(state);
      tell.places = places(['spring', 'reindeer', 'buryat', 'tuva', 'oirat', 'rocks', 'hunter', 'deer', 'man', 'takhi',
                            'eggs', 'inner', 'uyghur', 'kyrgyz', 'dunes']);
      tell.early = visit(state, 'cameleer').place ?? null;
      pass(state, [SPOTS.ovoo[0] + 130, SPOTS.ovoo[1] - 10]);
      tell.rounds = round(state, 3);
      tell.tea = visit(state, 'grandma').tea;
      tell.again = visit(state, 'grandma').tea ?? null;
      tell.song = ['stallion', 'musician', 'stallion'].map(id => visit(state, id).news);
      tell.plays = places(['musician', 'cameleer']);
      tell.secrets = ['leopard', 'bin', 'sign'].map(id => visit(state, id).secret);
      BONES.forEach(at => pass(state, at));
      const wild = rules.ANIMAL_IDS.map(id => visit(state, id).animal);
      tell.animals = [wild.length, wild.every(({status, note, home, where, many, threat}) =>
        world.DANGER[status] && note && home && where && many && threat)];
      tell.girl = visit(state, 'girl').news;
      tell.feast = visit(state, 'grandma').tea;
      tell.left = rules.IDS.filter(id => !state.seen.has(id));
      tell.goal = rules.goal(state);
      return tell;
    })()""")
    assert seen["first"].startswith("You have sat") and seen["led"] == 3 and seen["kids"] == [True] * 3 and seen["rides"] is True
    assert seen["places"] == ["spring", "reindeer", "buryat", "tuva", "oirat", "rocks", "eagle", "deer", "man", "takhi",
                              "eggs", "inner", "uyghur", "kyrgyz", "dunes"]
    assert seen["early"] is None and seen["rounds"] == ["round", "round", "place"]
    assert [seen["tea"], seen["again"], seen["feast"]] == ["tea", None, "feast"]
    assert seen["song"] == [[], ["strings"], ["hair"]] and seen["plays"] == ["khuur", "camels"]
    assert seen["secrets"] == [True] * 3 and seen["girl"] == ["told"]
    assert seen["animals"] == [10, True]
    assert seen["left"] == [] and seen["goal"] == "You have seen all 18 places and all the animals."


def test_only_a_horse_crosses_the_river_and_only_at_the_ford(steppe):
    seen = steppe.js("""(() => {
      const [a, b] = land.SPOTS.musician, [x, y] = land.FORDS[1];
      const east = state => reach(state).open.some(([c, d]) => Math.hypot(c * 12 - a, d * 12 - b) < 60);
      const cross = (seen, at) => {
        const state = Object.assign(rules.start(seen), {x: at, y: y - 80}), kinds = [];
        for (let n = 0; n < 240; n++) kinds.push(...rules.step(state, {x: 0, y: 1}, 1 / 60).map(({type}) => type));
        return [state.y > y + 60, kinds];
      };
      /* A rider without a plan, for eleven minutes. */
      const state = rules.start(['horse']);
      let deep = 0, way;
      for (let n = 0; n < 40000; n++) {
        if (n % 60 === 0) { const turn = Math.sin(n * n) * 1e4; way = {x: Math.cos(turn), y: Math.sin(turn)}; }
        rules.step(state, way, 1 / 60);
        deep += rules.water(state.x, state.y) === 'deep';
      }
      return {foot: east(rules.start()), horse: east(rules.start(['horse'])), deep, walks: cross([], x),
        rides: [-30, 0, 30].map(off => cross(['horse'], x + off)), beside: cross(['horse'], x - 220)};
    })()""")
    assert [seen["foot"], seen["horse"], seen["deep"]] == [False, True, 0]
    assert seen["walks"][0] is False and "deep" in seen["walks"][1] and seen["rides"] == [[True, ["ford"]]] * 3
    assert seen["beside"][0] is False and "deep" in seen["beside"][1]


def test_nobody_leaves_the_land_and_the_ridge_is_narrow(steppe):
    seen = steppe.js("""(() => {
      const inside = (x, y) => land.EDGE.reduce((odd, line) => line.reduce((odd, [bx, by], i) => {
        const [ax, ay] = line.at(i - 1);
        return (ay > y) !== (by > y) && x < (bx - ax) * (y - ay) / (by - ay) + ax ? !odd : odd;
      }, odd), false);
      const all = reach(rules.start(['horse'])).open.map(([a, b]) => [a * 12, b * 12]);
      const snow = all.filter(([x, y]) => x > 0 && y < -130 && y > -720);
      /* Whoever rides on without a look stays inside all the same. */
      const state = rules.start(['horse']);
      let out = 0, way;
      for (let n = 0; n < 20000; n++) {
        if (n % 90 === 0) { const turn = Math.sin(n + 1) * 1e4; way = {x: Math.cos(turn), y: Math.sin(turn)}; }
        rules.step(state, way, 1 / 60);
        const far = ([x, y]) => Math.hypot(x - state.x, y - state.y);
        if (!inside(state.x, state.y)) out = Math.max(out, Math.min(...land.EDGE.flat().map(far)));
      }
      return {outside: all.filter(([x, y]) => !inside(x, y)).length, snow: snow.length,
        narrow: [40, 80, 120].map(line => { const xs = all.filter(([x, y]) => x > 0 && y === line - line % 12).map(([x]) => x);
          return Math.max(...xs) - Math.min(...xs); }), out};
    })()""")
    assert seen["snow"] > 1500 and seen["outside"] < 150 and max(seen["narrow"]) < 130 and seen["out"] < 60


def test_round_the_ovoo_counts_only_the_way_of_the_sun(steppe):
    seen = steppe.js("""(() => {
      const at = () => Object.assign(rules.start(), {x: land.SPOTS.ovoo[0] + 130, y: land.SPOTS.ovoo[1] - 10});
      const back = at(), half = at();
      return [round(back, 3, -1), back.seen.size, round(half, 1), round(half, 1, -1), rules.act(half).words.length];
    })()""")
    assert seen == [[], 0, ["round"], [], 1]


def test_what_was_found_is_there_again(steppe):
    kept = ["hello", "asked", "kid-0", "kid-1", "kid-2", "horse", "khuur", "south", "bone-3", "spring"]
    seen = steppe.js(f"""(() => {{
      const kept = {kept}, state = rules.start(kept);
      return [[...state.seen], state.kids.map(kid => kid.home), rules.rides(state), rules.places(state), rules.bones(state),
        rules.where(state, 'musician')[1] > 1500, kept.every(id => rules.IDS.includes(id)), rules.goal(state)];
    }})()""")
    assert seen[:7] == [kept, [True] * 3, True, 2, 1, True, True] and "camel" in seen[7]


def test_everybody_has_words_and_every_picture_is_there(steppe):
    seen = steppe.js("""(() => {
      const state = rules.start(), {NAMES, PLACES} = world;
      const mute = Object.keys(NAMES).filter(id => {
        [state.x, state.y] = rules.where(state, id);
        return rules.near(state)?.id !== id;
      });
      return {mute, missing: land.STAND.filter(([name]) => !(name in land.THINGS) && !(name + '-0' in land.THINGS)).length,
              many: rules.PLACE_IDS.length,
        told: Object.values(PLACES).every(({area, name, hint, words}) => area && name && hint && words.length === 2)};
    })()""")
    assert seen == {"mute": [], "missing": 0, "many": 18, "told": True}

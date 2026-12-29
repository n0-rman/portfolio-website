"""The rules of the horse race, ridden in a real browser but without a picture: they are fair, and nothing is left to chance."""
import pytest

from tests.browser import CHROME, Chrome
from tests.test_page import site  # noqa: F401  (fixture)

pytestmark = [pytest.mark.browser, pytest.mark.skipif(not CHROME, reason="needs Google Chrome")]
RIDERS = """import('./desktop/games/race/rules.js').then(rules => {
  const trips = kind => kind === 'hole' || kind === 'stone', gallop = {gallop: true, lane: 0}, rest = {gallop: false, lane: 0};
  /* Rides for some seconds, or until the player is in; says what happened to the player. */
  const ride = (state, input, seconds) => {
    const told = [], until = state.time + seconds;
    while (seconds ? state.time < until : !state.over) {
      const press = typeof input === 'function' ? input(state) : input;
      for (const {type, horse} of rules.step(state, press, 1 / 60)) if (!horse) told.push(type);
    }
    return told;
  };
  /* Level ground without anybody else and with only these things on it, so that what happens has one cause. */
  const alone = (things = [], ground = []) => {
    const state = rules.start(0, 1), horses = [state.horses[0]];
    return Object.assign(state, {time: 0, waves: [], horses, ground, things: things.map(thing => ({lane: 1, ...thing}))});
  };
  /* Sees as far as the window shows, takes a moment to see it, and goes to the nearest lane where nothing is in the way. */
  const steer = (state, moment) => {
    const me = state.horses[0], end = me.x + 530 - me.v * moment, bad = [0, 1, 2].map(lane => Math.abs(lane - me.lane));
    const avoid = (x, lane) => { bad[lane] += 1e4 / Math.max(40, x - me.x); };
    for (const {kind, x, lane} of state.things) if (trips(kind) && x > me.x + 40 && x < end) avoid(x, lane);
    for (const {kind, x, to, lanes} of state.ground)
      if (kind !== 'stream' && to > me.x && x < end) lanes.forEach(lane => avoid(x, lane));
    return Math.sign(bad.indexOf(Math.min(...bad)) - me.lane);
  };
  /* An average player: gallops from 80 down to 15, and at the end as long as it lasts. */
  const average = () => {
    let tired = false;
    return state => {
      const {x, stamina} = state.horses[0];
      tired = stamina < 15 || tired && stamina < 80;
      return {gallop: !tired || state.length - x < 1600, lane: steer(state, .35)};
    };
  };
  Object.assign(window, {rules, trips, gallop, rest, ride, alone, steer, average});
})"""


@pytest.fixture(scope="module")
def race(site):  # noqa: F811
    chrome = Chrome()
    chrome.open(site.replace("forecast.html", "desktop.html"))
    chrome.js(RIDERS)
    yield chrome
    chrome.close()


def test_the_same_seed_and_the_same_keys_give_the_same_race(race):
    same, other = race.js("""(() => {
      const whole = seed => { const state = rules.start(3, seed); return JSON.stringify([ride(state, average()), state]); };
      const {random} = Math, {now} = Date;
      Math.random = Date.now = () => { throw new Error('the rules may not ask for chance or for the clock'); };
      try { const first = whole(11); return [whole(11) === first, whole(12) === first]; }
      finally { Math.random = random; Date.now = now; }
    })()""")
    assert same
    assert not other


@pytest.mark.parametrize("n", range(5))
def test_there_is_always_a_way_through(race, n):
    found = race.js("""(n => {
      const worst = {free: 3, first: 1e9, last: 1e9, room: 1e9, steep: 0, uneven: 0, sorted: true};
      const least = (key, value) => { worst[key] = Math.min(worst[key], value); };
      for (let seed = 0; seed < 150; seed++) {
        const state = rules.start(n, seed), {things, ground, length} = state, rows = [];
        const trouble = things.filter(({kind}) => trips(kind)).map(({x, lane}) => ({x, to: x, lanes: [lane]}));
        trouble.push(...ground.map(({kind, x, to, lanes}) => ({x, to, lanes: kind === 'stream' ? [] : lanes})));
        /* What lies closer together than a horse is long is one row. */
        for (const {x, to, lanes} of trouble.sort((a, b) => a.x - b.x)) {
          if (!rows.length || x - rows.at(-1).to > 100) rows.push({x, to, lanes: new Set()});
          rows.at(-1).to = Math.max(rows.at(-1).to, to);
          lanes.forEach(lane => rows.at(-1).lanes.add(lane));
        }
        least('first', rows[0].x);
        least('last', length - rows.at(-1).to);
        rows.forEach((row, i) => { least('free', 3 - row.lanes.size); if (i) least('room', row.x - rows[i - 1].to); });
        for (let x = -300; x < length + 1000; x += 15) {
          const slope = Math.abs(rules.slope(state, x));
          worst.steep = Math.max(worst.steep, slope);
          if (x < 300 || x > length - 300) worst.uneven = Math.max(worst.uneven, slope, Math.abs(rules.height(state, x)));
        }
        worst.sorted &&= [things, ground].every(list => list.every(({x}, i) => !i || x >= list[i - 1].x));
      }
      return worst;
    })(N)""".replace("N", str(n)))
    assert found["free"] >= 1 and found["sorted"]
    assert found["first"] >= 900 and found["last"] >= 900
    assert found["room"] >= 420 * (.5 + .45)                # at a gallop: half a second to see it, and over two lanes
    assert .04 < found["steep"] <= .2 and found["uneven"] < .01


def test_even_a_gallop_all_the_way_can_be_steered(race):
    """Whoever needs half a second to see something still gets past everything, downhill too."""
    stumbles = race.js("""[0, 1, 2, 3, 4].map(n => {
      const tireless = state => { state.horses[0].stamina = 100; return {gallop: true, lane: steer(state, .5)}; }, told = [];
      for (let seed = 1; seed <= 8; seed++) told.push(...ride(rules.start(n, seed), tireless));
      return told.filter(type => type === 'trip').length;
    })""")
    assert stumbles == [0] * 5


def test_strength_runs_out_and_comes_back(race):
    seen = race.js("""(() => {
      const state = alone(), me = state.horses[0];
      /* How long a spent horse needs, with these keys; it is tried on a copy. */
      const wait = keys => {
        const other = structuredClone(state), from = other.time;
        while (other.horses[0].spent) ride(other, keys, .02);
        return other.time - from;
      };
      ride(state, gallop, 5);
      const left = me.stamina, told = ride(state, gallop, 5);
      const spent = [me.spent, me.gallop, me.v], waits = [wait(rest), wait(gallop)];
      while (me.spent) ride(state, rest, .02);
      const ready = me.stamina;
      ride(state, rest, 3);
      const canter = [me.v, me.stamina - ready];
      ride(state, gallop, 1.5);
      return {left, told, spent, waits, ready, canter, again: [me.gallop, me.v], READY: rules.READY};
    })()""")
    assert 25 < seen["left"] < 50 and seen["told"] == ["spent"]
    assert seen["spent"][:2] == [True, False] and seen["spent"][2] < 200
    assert 2 < seen["waits"][0] < seen["waits"][1] - 1      # it recovers faster when it is let alone
    assert seen["READY"] <= seen["ready"] < seen["READY"] + 1
    assert 240 < seen["canter"][0] < 260 and 15 < seen["canter"][1] < 40
    assert seen["again"][0] and seen["again"][1] > 400


def test_what_lies_in_the_way_does_what_it_should(race):
    """Each thing alone, 1000 units ahead of a horse at a gallop, against the same ride without it."""
    seen = race.js("""(() => {
      const run = (things, ground) => {
        const state = alone(things, ground), me = state.horses[0], speeds = [];
        const told = ride(state, () => { if (me.x > 1000 && me.x < 1400) speeds.push(me.v); return gallop; }, 4.5);
        const {x, stamina} = me, {khadags} = state, slow = Math.min(...speeds), fast = Math.max(...speeds);
        return {told, x, stamina, slow, fast, khadags, taken: state.things[0]?.taken};
      };
      const thing = (kind, lane = 1) => run([{kind, x: 1000, lane}]);
      const patch = (kind, long, ...lanes) => run([], [{kind, x: 1000, to: 1000 + long, lanes}]);
      return {
        plain: run(), hole: thing('hole'), stone: thing('stone'), beside: thing('stone', 2), airag: thing('airag'),
        khadag: run([{kind: 'khadag', x: 1000}, {kind: 'stone', x: 1300}]), stream: patch('stream', 150, 0, 1, 2),
        marsh: patch('marsh', 420, 1), round: patch('marsh', 420, 0, 2), sand: patch('sand', 420, 1),
      };
    })()""")
    plain, airag, khadag, marsh, sand, stream = (seen[k] for k in ("plain", "airag", "khadag", "marsh", "sand", "stream"))
    assert plain["told"] == [] and plain["fast"] - plain["slow"] < 1
    for kind in ("hole", "stone"):
        assert seen[kind]["told"] == ["trip"] and seen[kind]["slow"] < 150
        assert seen[kind]["x"] < plain["x"] - 200 and seen[kind]["stamina"] < plain["stamina"]
    for nothing in ("beside", "round"):
        assert seen[nothing]["told"] == [] and seen[nothing]["x"] == plain["x"]
    assert airag["told"] == ["airag"] and airag["taken"] and airag["stamina"] > plain["stamina"] + 15
    assert khadag["told"] == ["khadag"] and khadag["khadags"] == 1                  # and it flies over the stone
    assert 5 < khadag["fast"] - plain["fast"] < 60 and khadag["stamina"] > plain["stamina"] + 15
    assert marsh["slow"] < 220 and marsh["x"] < plain["x"] - 200
    assert sand["fast"] - plain["fast"] < 1 and sand["stamina"] < plain["stamina"] - 10
    assert stream["told"] == ["splash"] and stream["slow"] < 260 and stream["fast"] > 400


def test_hills_and_the_lee_of_another_horse(race):
    """A tenth of a second at a gallop, on a slope that stays the same: how fast, and what it costs."""
    up, down, level, behind, beside = race.js("""(() => {
      const gallops = (tilt, lane) => {
        const state = alone(), me = state.horses[0];
        Object.assign(state, {length: 1e6, waves: [[tilt * 1e5, 1e5, 0]]});
        Object.assign(me, {x: 4000, v: 420});
        if (lane) state.horses.push({...me, x: 4300, lane, y: lane, late: 1e9});
        ride(state, gallop, .3);
        const before = me.stamina;
        ride(state, gallop, .1);
        return {v: me.v, cost: before - me.stamina, lee: me.lee};
      };
      return [gallops(.1), gallops(-.1), gallops(0), gallops(0, 1), gallops(0, 2)];
    })()""")
    assert up["v"] < level["v"] - 20 and up["cost"] > 1.3 * level["cost"]
    assert down["v"] > level["v"] + 20 and down["cost"] < .7 * level["cost"]
    assert behind["lee"] and behind["cost"] < .8 * level["cost"]
    assert not beside["lee"] and beside["cost"] == pytest.approx(level["cost"])


def test_riding_well_pays_and_holding_space_does_not(race):
    rides = race.js("""[0, 1, 2, 3, 4].map(n => [average, () => gallop].map(rider => {
      const times = [], places = [];
      for (let seed = 1; seed <= 8; seed++) {
        const state = rules.start(n, seed);
        ride(state, rider());
        times.push(state.horses[0].done);
        places.push(rules.order(state).indexOf(0) + 1);
      }
      return [times.reduce((a, b) => a + b) / 8, places];
    }))""")
    times = [time for (time, _), _ in rides]
    assert times == sorted(times) and 40 < times[0] < 50 and 68 < times[4] < 85
    for (time, places), (slow, last) in rides:
        assert slow > 1.15 * time and min(last) >= 8 and sum(places) < sum(last)
    first, fifth = rides[0][0][1], rides[4][0][1]
    assert sum(place <= 5 for place in first) >= 6          # whoever steers and rests may ride on after the first race
    assert sum(fifth) > sum(first) + 8                      # the last one is another matter


def test_the_order_is_right_before_and_after_the_line(race):
    half, home, end, told, v = race.js("""(() => {
      const state = rules.start(1, 5), {horses, length} = state, told = [];
      const all = key => horses.map(h => h[key]);
      const look = () => ({order: rules.order(state), x: all('x').map(x => x - length), done: all('done'), over: state.over});
      ride(state, average(), 20);
      const half = look();
      ride(state, average());
      const home = look();
      for (let i = 0; i < 60 * 25; i++)
        for (const {type, horse} of rules.step(state, gallop, 1 / 60)) if (type === 'finish') told.push(horse);
      return [half, home, look(), told, horses[0].v];
    })()""")
    assert not half["over"] and half["order"] == sorted(range(10), key=lambda i: -half["x"][i])
    assert home["over"] and 0 <= home["x"][0] < 20
    early = sorted((i for i in range(10) if home["done"][i] is not None), key=lambda i: home["done"][i])
    assert 0 in early and home["order"][:len(early)] == early
    assert all(end["done"]) and end["order"] == sorted(range(10), key=lambda i: end["done"][i])     # all get home
    assert end["order"][:len(early)] == early and end["done"][0] == home["done"][0]                 # what is ridden is ridden
    assert set(told) == set(range(10)) - set(early) and 0 < v < 260 and end["x"][0] > 500

"""The rules of the archery, shot in a real browser but without a picture: the arrow obeys the air, nothing is chance."""
import pytest

from tests.browser import CHROME, Chrome
from tests.test_page import site  # noqa: F401  (fixture)

pytestmark = [pytest.mark.browser, pytest.mark.skipif(not CHROME, reason="needs Google Chrome")]
ARCHERS = """import('./desktop/games/archery/rules.js').then(rules => {
  const {ROUNDS, SUR, step} = rules, TICK = 1 / 60;
  /* Goes on with the same hands for some seconds; says what happened. */
  const go = (state, input, seconds) => {
    const told = [], end = state.time + seconds;
    while (state.time < end - TICK / 2) told.push(...step(state, input, TICK));
    return told;
  };
  /* One arrow, drawn at once and let go: `aim` in radians. Returns what was told, and leaves the state when all is quiet. */
  const shoot = (state, aim, power, wait = TICK) => {
    const told = go(state, {pull: {x: -aim / .1, power}, draw: true}, wait);
    told.push(...step(state, {}, TICK));
    while (state.phase === 'fly') told.push(...step(state, {}, TICK));
    return told;
  };
  const next = state => { while (state.phase === 'judge') step(state, {}, TICK); };
  /* What happens in a round in which the wind does not blow. */
  const still = (n, act) => {
    const own = ROUNDS[n], kept = {...own};
    Object.assign(own, {wind: [0, 0], gust: 0});
    try { return act(rules.start(n, 1)); } finally { Object.assign(own, kept); }
  };
  /* The draw that carries to the middle of the row when nothing blows. */
  const right = ROUNDS.map((_, n) => still(n, () => {
    const good = [];
    for (let power = .2; power <= 1; power += .005) {
      const state = rules.start(n, 1);
      shoot(state, 0, power);
      if (state.shots[0].hits) good.push(power);
    }
    return {low: good[0], high: good.at(-1), middle: (good[0] + good.at(-1)) / 2};
  }));
  /* Chance for the players: normal, and the same for the same seed. */
  const dice = seed => {
    let s = seed * 48271 % 2147483647 || 1;
    const one = () => (s = s * 16807 % 2147483647) / 2147483647;
    return {one, bell: wide => wide * Math.sqrt(-2 * Math.log(one())) * Math.cos(2 * Math.PI * one())};
  };
  /* Someone who learns by looking. `guess`: how far the first draw is off, `hand`: how unsteady the hand is, in the draw and
     to the side (radians), `learns`: how much of a mistake is made good, `reads`: how much of the wind is seen first. */
  const player = ({guess, hand, learns, reads}) => (n, seed) => {
    const state = rules.start(n, seed), {bell} = dice(seed + 1), {distance} = state, per = (right[n].high - right[n].low) / 6;
    let power = right[n].middle + bell(guess), aim = 0;
    const lean = () => reads * rules.wind(state).x * .0042 * (distance / 60);
    while (state.phase !== 'over') {
      const was = lean();
      shoot(state, aim - was + bell(hand[1]), Math.max(.2, power + bell(hand[0])), 1.5);
      const {x, z, miss, by} = state.shots.at(-1), off = miss === 'short' ? by + 1.5 : miss === 'over' ? -2.5 - by * 3 : 0;
      power += learns * off * per;
      aim -= learns * (Math.abs(x) > .3 ? x / Math.max(20, z) : 0) * (reads ? .6 : 1);
      next(state);
    }
    return state;
  };
  const beginner = player({guess: .09, hand: [.02, .008], learns: .7, reads: 0});
  const practised = player({guess: .02, hand: [.012, .0035], learns: .8, reads: .8});
  const random = (n, seed) => {
    const state = rules.start(n, seed), {one} = dice(seed + 1);
    while (state.phase !== 'over') { shoot(state, one() * .2 - .1, .15 + one() * .85); next(state); }
    return state;
  };
  Object.assign(window, {rules, TICK, go, shoot, next, still, right, beginner, practised, random});
})"""


@pytest.fixture(scope="module")
def bow(site):  # noqa: F811
    chrome = Chrome()
    chrome.open(site.replace("forecast.html", "desktop.html"))
    chrome.js(ARCHERS)
    yield chrome
    chrome.close()


def test_the_same_seed_and_the_same_hands_give_the_same_round(bow):
    same, other = bow.js("""(() => {
      const whole = seed => JSON.stringify(practised(2, seed)), {random} = Math, {now} = Date;
      Math.random = Date.now = () => { throw new Error('the rules may not ask for chance or for the clock'); };
      try { const first = whole(11); return [whole(11) === first, whole(12) === first]; }
      finally { Math.random = random; Date.now = now; }
    })()""")
    assert same
    assert not other


def test_the_arrow_flies_as_the_dotted_line_says_and_as_the_air_allows(bow):
    """Without wind it follows the line exactly; the air takes a little of what it would reach in empty space, and it falls."""
    seen = bow.js("""still(2, state => {
      rules.step(state, {pull: {x: -.2, power: .8}, draw: true}, TICK);
      const line = rules.path(state), way = [];
      rules.step(state, {}, TICK);
      const {vx, vy, vz} = state.flight, fast = Math.hypot(vx, vy, vz);
      while (!state.flight.slides) { rules.step(state, {}, TICK); way.push({...state.flight}); }
      const far = line.slice(1).map((p, i) => Math.hypot(p.x - way[i * 2 + 1].x, p.y - way[i * 2 + 1].y, p.z - way[i * 2 + 1].z));
      const long = (vy + Math.sqrt(vy * vy + 2 * 9.81 * 1.5)) / 9.81;
      const part = line.length * 2 / way.length, reach = way.at(-1).z / (vz * long), high = Math.max(...way.map(p => p.y));
      return {off: Math.max(...far), points: line.length, part, reach, aim: Math.atan2(vx, vz), fast, high};
    })""")
    assert seen["off"] < .05 and seen["points"] > 10 and .3 < seen["part"] < .5
    assert .7 < seen["reach"] < .92
    assert seen["aim"] == pytest.approx(.02) and seen["fast"] == pytest.approx(44)
    assert 4 < seen["high"] < 8


def test_wind_carries_the_arrow_and_more_so_the_farther_it_flies(bow):
    side, near, back, front = bow.js("""(() => {
      const lands = (n, x, z) => {
        /* the rules read the wind from the round, so here it is found by its seed: a real one that blows about like this */
        let best, least = 1e9;
        for (let seed = 0; seed < 400; seed++) {
          const blows = rules.wind(rules.start(n, seed)), off = Math.hypot(blows.x - x, blows.z - z);
          if (off < least) [best, least] = [seed, off];
        }
        return shoot(rules.start(n, best), 0, right[2].middle - .12).find(e => e.type === 'land');
      };
      return [[lands(2, 5, 0), lands(2, -5, 0)], lands(0, 1.5, 0), lands(2, 2, -2.5), lands(2, 2, 2.5)];
    })()""")
    assert .5 < side[0]["x"] < 2.5 and -2.5 < side[1]["x"] < -.5
    assert 0 < near["x"] < side[0]["x"] / 2
    assert back["z"] < front["z"] - 1


def test_the_wind_is_stronger_in_each_round_and_never_jumps(bow):
    rounds = bow.js("""[0, 1, 2].map(n => {
      const strong = [], turns = [], jumps = [];
      for (let seed = 0; seed < 80; seed++) {
        const state = rules.start(n, seed), blows = [];
        for (state.time = 0; state.time < 90; state.time += .1) blows.push(rules.wind(state));
        const speeds = blows.map(({x, z}) => Math.hypot(x, z));
        strong.push(speeds.reduce((a, b) => a + b) / speeds.length);
        turns.push(Math.max(...speeds.slice(0, 80)) - Math.min(...speeds.slice(0, 80)));
        jumps.push(Math.max(...blows.slice(1).map(({x, z}, i) => Math.hypot(x - blows[i].x, z - blows[i].z))));
      }
      const mean = list => list.reduce((a, b) => a + b) / list.length;
      const both = new Set(strong.map((_, seed) => rules.wind(rules.start(n, seed)).x > 0)).size;
      return {strong: mean(strong), changes: mean(turns), jump: Math.max(...jumps), both};
    })""")
    strong, changes = ([r[k] for r in rounds] for k in ("strong", "changes"))
    assert strong == sorted(strong) and strong[0] < 2 and 3 < strong[2] < 6
    assert changes == sorted(changes) and changes[0] < .8 and changes[2] > 2
    assert all(r["jump"] < .5 and r["both"] == 2 for r in rounds)


def test_an_arrow_that_lands_short_slides_into_the_row(bow):
    seen = bow.js("""still(0, () => {
      const {low, high} = right[0], fall = power => {
        const state = rules.start(0, 1), told = shoot(state, 0, power);
        return {told: told.map(e => e.type), landed: told.find(e => e.type === 'land')?.z, shot: state.shots[0]};
      };
      return {short: fall(low - .06), slid: fall(low + .005), flew: fall(high - .005), over: fall(high + .06)};
    })""")
    short, slid, flew, over = (seen[k] for k in ("short", "slid", "flew", "over"))
    assert short["told"] == ["draw", "loose", "land", "miss"] and short["shot"]["miss"] == "short"
    assert 2 < short["shot"]["z"] - short["landed"] < 8                        # it slides a few metres
    assert short["shot"]["by"] == pytest.approx(40 - .105 - short["shot"]["z"])
    assert slid["told"] == ["draw", "loose", "land", "hit"] and slid["landed"] < 39 and slid["shot"]["points"] == 5
    assert flew["told"] == ["draw", "loose", "hit"]
    assert over["shot"]["miss"] == "over" and over["shot"]["by"] > 0 and over["shot"]["z"] > 40


def test_every_place_of_the_row(bow):
    """Thirty surs; the two dombo in the middle are red and worth most, the neck at both ends least."""
    row, hits = bow.js("""(() => {
      const {surs} = rules.start(1, 3), wide = rules.SUR.wide;
      const at = i => still(1, () => {
        const state = rules.start(1, 3), x = (i - 8.5) * wide;
        shoot(state, Math.asin(x / 60), right[1].middle);
        const {points, hits, miss} = state.shots[0];
        return {points, hits, miss, fallen: state.surs.filter(s => s.down).length};
      });
      return [surs, Array.from({length: 22}, (_, i) => at(i - 2))];
    })()""")
    assert len(row) == 30 and sum(s["red"] for s in row) == 4 and sum(s["across"] for s in row) == 6
    assert [s["y"] > 0 for s in row].count(True) == 12 and all(s["z"] == 60 for s in row)
    assert sum(s["x"] for s in row) == pytest.approx(0)
    points = [h["points"] for h in hits]
    assert points == points[::-1]
    assert points[2:11] == [1, 1, 1, 2, 3, 3, 4, 4, 5]
    assert [h["miss"] for h in hits[:2] + hits[-2:]] == ["left", "left", "right", "right"]
    assert all(h["hits"] and h["fallen"] >= h["hits"] for h in hits[2:-2])


def test_what_is_struck_jumps_and_rolls_and_the_row_is_set_up_again(bow):
    seen = bow.js("""still(0, state => {
      const before = JSON.stringify(state.surs);
      shoot(state, 0, right[0].middle);
      const struck = state.surs.filter(s => s.down), high = struck.map(s => s.y);
      const told = [];
      while (state.phase === 'judge' && state.since < 2.4) {
        told.push(...rules.step(state, {pull: {x: 0, power: 1}, draw: true}, TICK));
        struck.forEach((s, i) => { high[i] = Math.max(high[i], s.y); });
      }
      const last = struck.map(({x, y, z, vx, vz}) => ({x, y, z, speed: Math.hypot(vx, vz)}));
      rules.step(state, {}, .2);
      const {arrow, phase, surs} = state;
      return {many: struck.length, high, last, told, arrow, phase, fresh: JSON.stringify(surs) === before};
    })""")
    assert seen["many"] >= 2 and max(seen["high"]) > .4
    assert all(s["y"] == 0 and s["speed"] < .2 for s in seen["last"]) and max(s["z"] for s in seen["last"]) > 40.5
    assert seen["told"] == []                                                  # nobody shoots while the judges look
    assert seen["arrow"] == 1 and seen["phase"] == "aim" and seen["fresh"]


def test_who_holds_too_long_trembles_but_not_in_the_first_round(bow):
    held = bow.js("""[0, 1, 2].map(n => {
      const state = rules.start(n, 2), keys = {draw: true}, tells = [], lines = [];
      for (let t = 0; t < 8; t += .5) { go(state, keys, .5); tells.push(state.tremble); lines.push(rules.path(state)[9].x); }
      return {tells, wide: Math.max(...lines) - Math.min(...lines), power: state.power, aim: state.aim};
    })""")
    for n, h in enumerate(held):
        assert h["power"] == 1 and h["aim"] == 0 and h["tells"] == sorted(h["tells"]) and h["tells"][3] == 0
        assert (h["tells"][-1] == 0 and h["wide"] == 0) if not n else (h["tells"][-1] == 1 and h["wide"] > .05)
    assert held[1]["tells"].count(0) > held[2]["tells"].count(0)


def test_keys_draw_aim_and_let_the_string_down(bow):
    seen = bow.js("""(() => {
      const state = rules.start(0, 1), all = [];
      go(state, {aim: 1}, .1); const little = state.aim;
      go(state, {}, .1); go(state, {aim: 1}, 1); const far = state.aim - little;
      go(state, {aim: -1}, 10); const end = state.aim;
      all.push(...go(state, {draw: true}, .7)); const half = state.power;
      all.push(...go(state, {draw: true}, .8)); const full = state.power;
      all.push(...go(state, {draw: true, cancel: true}, TICK)); const down = state.power;
      all.push(...go(state, {draw: true}, 1)); const stays = state.power;       // the key is still held
      all.push(...go(state, {}, .1)); const phase = state.phase;
      all.push(...go(state, {draw: true}, .1), ...go(state, {}, .1)); const weak = state.phase;
      all.push(...go(state, {draw: true}, .5), ...go(state, {}, TICK));
      return {little, far, end, half, full, down, stays, phase, weak, last: state.phase, told: all.map(e => e.type)};
    })()""")
    assert 0 < seen["little"] < .003 and seen["far"] > .02 and seen["end"] == -.1
    assert seen["half"] == pytest.approx(.5) and seen["full"] == 1 and seen["down"] == seen["stays"] == 0
    assert seen["phase"] == seen["weak"] == "aim" and seen["last"] == "fly"
    assert seen["told"] == ["draw", "draw", "draw", "loose"]


def test_shooting_well_pays_and_shooting_wildly_does_not(bow):
    """Forty rounds each: someone new who corrects by what he saw, someone practised who also reads the wind, and chance."""
    players = bow.js("""[beginner, practised, random].map(player => [0, 1, 2].map(n => {
      const rounds = Array.from({length: 40}, (_, seed) => player(n, seed)), points = rounds.map(state => state.points);
      const shots = rounds.flatMap(state => state.shots), arrows = shots.length / 40;
      const hits = shots.filter(s => s.hits).length / 320;
      const passed = points.filter(p => p >= rules.PASS).length / 40, long = rounds.reduce((sum, s) => sum + s.time, 0) / 40;
      return {passed, hits, long, arrows, most: Math.max(...points)};
    }))""")
    beginner, practised, random = players
    assert .35 <= beginner[0]["passed"] <= .65 and beginner[0]["passed"] > beginner[1]["passed"] >= beginner[2]["passed"]
    assert practised[0]["passed"] >= .9 and .3 <= practised[2]["passed"] <= .75
    assert all(r["hits"] < .06 and r["passed"] == 0 for r in random)
    assert all(r["arrows"] == 8 and r["most"] <= 40 and 30 < r["long"] < 80 for p in players for r in p)

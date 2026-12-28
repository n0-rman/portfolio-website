/* The clock in the tray, and the window Date and Time behind it. It never touches the visitor's own clock: what is set here
   counts for this desktop only. */
import {keep, kept, settings} from './settings.js';
import {make} from './windows.js';

const HERE = () => Intl.DateTimeFormat().resolvedOptions().timeZone;
/* Tells the time zone of the address that asks. It sees the visitor's IP address, so it is asked only after they switched it on. */
const LOOKUP = 'https://get.geojs.io/v1/ip/geo.json';

/* {auto, zone, shift}: `shift` in ms is how far the visitor has moved the clock; no zone means the one of their computer. */
let set = {auto: false, zone: null, shift: 0};
try { set = {...set, ...JSON.parse(kept('xp_clock'))}; } catch { /* nothing kept, or nothing useful */ }

const known = zone => { try { return !!new Intl.DateTimeFormat('en', {timeZone: zone}); } catch { return false; } };
async function lookUp() {
  const {timezone, city} = await fetch(LOOKUP, {referrerPolicy: 'no-referrer'}).then(r => r.json());
  if (!timezone || !known(timezone)) throw new Error('no time zone in the answer');
  return {timezone, city};
}

/* ---------- time in another zone ---------- */
const parts = (at, timeZone) => Object.fromEntries(new Intl.DateTimeFormat('en', {timeZone, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric'})
  .formatToParts(at).map(({type, value}) => [type, +value]));
const asUtc = p => Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second);
const ahead = (at, zone) => asUtc(parts(at, zone)) - Math.floor(at / 1000) * 1000;
/* The moment at which a clock in `zone` shows `p`. Twice, because the zone may change its hour in between. */
function moment(p, zone) {
  const wanted = asUtc(p), first = wanted - ahead(wanted, zone);
  return wanted - ahead(first, zone);
}
const two = n => String(n).padStart(2, '0');
const utc = ms => `UTC${ms < 0 ? '\u2212' : '+'}${two(Math.floor(Math.abs(ms) / 36e5))}:${two(Math.abs(ms) / 6e4 % 60)}`;

/* The hour on the clock in the tray. */
export const hour = () => parts(Date.now() + set.shift, set.zone ?? HERE()).hour;
/* When the sky of the desktop turns, if Settings leaves it to the clock. desktop.html has the same hours for the first moment. */
const isNight = hour => hour < 6 || hour >= 20;

/* ---------- tray ---------- */
export function tray(button) {
  const [time, date] = button.querySelectorAll('span');
  const tick = () => {
    const now = Date.now() + set.shift, timeZone = set.zone ?? undefined, clock = new Date(now).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit', timeZone});
    const day = new Date(now).toLocaleDateString([], {timeZone});
    if (settings.look === 'clock') settings.turn(isNight(hour()));
    if (time.textContent === clock && date.textContent === day) return;
    time.textContent = clock;
    date.textContent = day;
    button.title = new Date(now).toLocaleDateString([], {dateStyle: 'full', timeZone});
    button.ariaLabel = `${clock}, ${button.title}. Change date and time`;
  };
  tick();
  setInterval(tick, 1000);
  document.addEventListener('clock', tick);
  if (set.auto) lookUp().then(({timezone}) => { set.zone = timezone; tick(); }).catch(() => 0);      /* the zone found last time stays */
}

/* ---------- the window ---------- */
const MONTHS = Array.from({length: 12}, (_, i) => new Date(2024, i, 1).toLocaleDateString('en', {month: 'long'}));
const hand = (angle, long, wide) => `<path d="M50 50L50 ${50 - long}" stroke-width="${wide}" transform="rotate(${angle} 50 50)"/>`;
const FACE = Array.from({length: 60}, (_, i) => `<path d="M50 ${i % 5 ? 7 : 6}v${i % 5 ? 1 : 5}" stroke-width="${i % 5 ? 1 : 2.4}" transform="rotate(${i * 6} 50 50)"/>`).join('');

export function dateAndTime(win) {
  let draft = {...set, zone: set.zone ?? HERE()}, drawn;
  const now = () => Date.now() + draft.shift, group = (title, ...inside) => make('fieldset', {}, make('legend', {textContent: title}), ...inside);
  const month = make('select', {ariaLabel: 'Month'}, ...MONTHS.map((name, i) => new Option(name, i + 1))), year = make('input', {type: 'number', min: 1980, max: 2099, ariaLabel: 'Year'});
  const days = make('div', {className: 'days'}), dial = make('div', {className: 'dial'}), time = make('input', {type: 'time', step: 1, ariaLabel: 'Time'});
  const auto = make('input', {type: 'checkbox', checked: draft.auto}), said = make('p', {className: 'note', role: 'status'});
  const names = [...new Set([...Intl.supportedValuesOf('timeZone'), 'UTC', draft.zone])].map(zone => [zone, ahead(Date.now(), zone)]).sort((a, b) => a[1] - b[1] || a[0].localeCompare(b[0]));
  const zone = make('select', {ariaLabel: 'Time zone'}, ...names.map(([id, ms]) => new Option(`(${utc(ms)}) ${id.replaceAll('_', ' ')}`, id)));

  /* moves the clock so that it shows these parts now */
  function move(change) {
    const p = {...parts(now(), draft.zone), ...change};
    p.day = Math.min(p.day, new Date(p.year, p.month, 0).getDate());
    draft.shift = moment(p, draft.zone) - Math.floor(Date.now() / 1000) * 1000;
    show();
  }
  function show() {
    const p = parts(now(), draft.zone), month1 = `${p.year}-${p.month}-${p.day}-${draft.auto}`, busy = document.activeElement;
    dial.innerHTML = `<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="48"/>${FACE}<g>${hand(p.hour * 30 + p.minute / 2, 25, 5)}${hand(p.minute * 6, 36, 3.4)}</g>${hand(p.second * 6, 39, 1)}<circle cx="50" cy="50" r="2.5"/></svg>`;
    if (busy !== time) time.value = `${two(p.hour)}:${two(p.minute)}:${two(p.second)}`;
    if (month1 === drawn) return;
    drawn = month1;
    month.value = p.month;
    if (busy !== year) year.value = p.year;
    zone.value = draft.zone;
    for (const el of [month, year, time, zone]) el.disabled = draft.auto;
    const first = (new Date(p.year, p.month - 1, 1).getDay() + 6) % 7, focused = days.contains(busy);
    days.replaceChildren(...['M', 'T', 'W', 'T', 'F', 'S', 'S'].map(d => make('b', {textContent: d})), ...Array.from({length: first}, () => make('i')),
      ...Array.from({length: new Date(p.year, p.month, 0).getDate()}, (_, i) => {
        const day = make('button', {type: 'button', textContent: i + 1, disabled: draft.auto, onclick: () => move({day: i + 1})});
        day.setAttribute('aria-pressed', i + 1 === p.day);
        return day;
      }));
    if (focused) days.querySelector('[aria-pressed=true]').focus();
  }
  const explain = () => { said.textContent = draft.auto ? '' : 'Automatic asks geojs.io where your internet address (IP) is, so that company sees your address. It is asked only while this is on.'; };

  month.onchange = () => move({month: +month.value});
  year.onchange = () => { if (year.checkValidity() && year.value) move({year: +year.value}); };
  time.oninput = () => { if (time.value) { const [hour, minute, second = 0] = time.value.split(':').map(Number); move({hour, minute, second}); } };
  zone.onchange = () => { draft.zone = zone.value; show(); };
  auto.onchange = async () => {
    draft.auto = auto.checked;
    if (!draft.auto) { explain(); return show(); }
    draft.shift = 0;
    show();
    said.textContent = 'Looking up your address ...';
    try {
      const {timezone, city} = await lookUp();
      if (!draft.auto) return;
      draft.zone = timezone;
      said.textContent = `Found ${city ? city + ', ' : ''}${timezone.replaceAll('_', ' ')}.`;
    } catch {
      draft = {...draft, auto: auto.checked = false, zone: HERE()};
      said.textContent = 'The address could not be looked up. This is the time zone your computer is set to.';
    }
    drawn = null;
    show();
  };
  function apply() {
    set = {...draft};
    keep('xp_clock', JSON.stringify(set));
    document.dispatchEvent(new Event('clock'));
  }
  const press = (label, act) => make('button', {type: 'button', className: 'btn', textContent: label, onclick: act});
  win.body.classList.add('control', 'clock');
  win.body.append(
    make('div', {className: 'pair'}, group('Date', month, year, days), group('Time', dial, time)),
    group('Time zone', make('label', {className: 'choice'}, auto, 'Set automatically from my internet address (IP)'), zone, said),
    make('div', {className: 'buttons'}, press('OK', () => { apply(); win.close(); }), press('Cancel', () => win.close()), press('Apply', apply)));
  explain();
  show();
  const beat = setInterval(show, 1000);
  win.onclose = () => clearInterval(beat);
}

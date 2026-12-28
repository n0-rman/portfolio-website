/* What only the owner knows: address, own words, CV. Kept in desktop/details.json, written by the window "My details". */
import {make} from './windows.js';

export const details = await fetch('desktop/details.json').then(r => r.ok ? r.json() : {}).catch(() => ({}));
/* The window to write in exists only on the computer that runs the local server. */
export const mine = ['localhost', '127.0.0.1'].includes(location.hostname);

/* What was filled in, or a [placeholder]; for the owner that is a button that leads to its field. */
export const say = (field, hint) => details[field] || (mine
  ? make('button', {className: 'blank', textContent: `[${hint}]`, onclick: () => document.dispatchEvent(new CustomEvent('fill-in', {detail: field}))}) : `[${hint}]`);

/* Draws a window now, and again when the details change while it is open. */
export function follow(win, draw) {
  draw();
  document.addEventListener('details', draw);
  win.onclose = () => document.removeEventListener('details', draw);
}

const LONG = true;
const FORM = {
  'Impressum and Datenschutz': [['name', 'Full name'], ['street', 'Street and house number'], ['town', 'Postcode and town'], ['country', 'Country'], ['email', 'Email address']],
  'Projects': [['project', 'FX Forecaster / Backtester: what I did, in your own words', LONG], ['desktop_project', 'This desktop: what I did, in your own words', LONG]],
  'CV': [['surname', 'Surname'], ['phone', 'Phone number (or leave it empty)'], ['lives', 'Town and country you live in'], ['cv_project', 'What you did in the project, and from when to when', LONG],
    ['education', 'Education: school, place, from - to, exam', LONG], ['experience', 'Experience: job, internship or volunteer work, place, from - to', LONG], ['skills', 'Skills: languages and tools you want to be asked about', LONG], ['languages', 'Languages, one per line: language, level', LONG]],
};

export function detailsForm(win) {
  const said = make('p', {className: 'note', role: 'status'}), save = make('button', {className: 'btn', textContent: 'Save'});
  const field = ([name, label, long]) => make('label', {}, label, Object.assign(make(long ? 'textarea' : 'input', {name, value: details[name] ?? '', autocomplete: 'off', maxLength: 3000}), long ? {rows: 3} : {}));
  const form = make('form', {}, ...Object.entries(FORM).map(([title, fields]) => make('fieldset', {}, make('legend', {textContent: title}), ...fields.map(field))));
  const empty = () => [...form.elements].filter(el => el.name && el.name !== 'phone' && !el.value.trim()).length;
  const report = words => { said.textContent = words + (empty() ? ` Still empty: ${empty()}.` : ' Nothing is missing.'); };
  form.onsubmit = async e => {
    e.preventDefault();
    save.disabled = true;
    said.textContent = 'Saving, and printing the CV ...';
    try {
      const reply = await fetch('api/details', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(Object.fromEntries(new FormData(form)))}), got = await reply.json();
      if (!reply.ok) throw new Error(got.error);
      for (const name in details) delete details[name];
      Object.assign(details, got.details);
      document.dispatchEvent(new Event('details'));
      report(got.cv ? 'Saved, and the CV is printed.' : 'Saved. The CV was not printed: that needs Google Chrome.');
    } catch (e) {
      said.textContent = `Not saved: ${e.message}. If the server is older than this window, stop it and start it again.`;
    }
    save.disabled = false;
  };
  win.body.classList.add('details');
  win.field = name => form.elements[name].focus();
  win.body.append(form, make('div', {className: 'foot'}, said, save));
  save.onclick = () => form.requestSubmit();
  report('Only you see this window. Everything you save is shown on the website.');
}

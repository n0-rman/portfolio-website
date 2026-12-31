/* What only the owner knows: address, own words, CV. Kept in desktop/details.json, written by the window "My details". */
import {make} from './windows.js';

const file = await fetch('desktop/details.json').catch(() => null);
export const details = file?.ok ? await file.json().catch(() => ({})) : {};
/* The window to write in is switched off, unless the local server was started with EDIT_DETAILS=1. */
export const mine = !!file?.ok && file.headers.has('X-Edit');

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
  'My Ger': [['journey', 'The way from Mongolia to Germany. One stop per line: year, place, what happened', LONG], ['shelf', 'On the bookshelf: mathematics, economics, what you read. One per line', LONG], ['music', 'Music you play or listen to, and what else belongs to it', LONG], ['photos', 'Photos of Mongolia. One per line: the file, then your caption. Take a line out and the photo is no longer shown', LONG]],
  'CV': [['surname', 'Surname'], ['phone', 'Phone number (or leave it empty)'], ['lives', 'Town and country you live in'], ['cv_project', 'What you did in the project, and from when to when', LONG],
    ['education', 'Education: school, place, from - to, exam', LONG], ['experience', 'Experience: job, internship or volunteer work, place, from - to', LONG], ['skills', 'Skills: languages and tools you want to be asked about', LONG], ['languages', 'Languages, one per line: language, level', LONG]],
};

/* Drawn again, at most 1600 wide or high: that also leaves behind what a camera writes into a file, such as the place. */
async function shrink(file) {
  const photo = await createImageBitmap(file), part = Math.min(1, 1600 / Math.max(photo.width, photo.height)), canvas = make('canvas', {width: Math.round(photo.width * part), height: Math.round(photo.height * part)});
  canvas.getContext('2d').drawImage(photo, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL('image/jpeg', .85).split(',')[1];
}
async function send(body) {
  const reply = await fetch('api/details', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)}), got = await reply.json();
  if (!reply.ok) throw new Error(got.error);
  return got;
}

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
      /* shortcut: sends every field, so a tab opened earlier writes over newer texts; send only the changed ones if this window stays switched on */
      const got = await send(Object.fromEntries(new FormData(form)));
      for (const name in details) delete details[name];
      Object.assign(details, got.details);
      document.dispatchEvent(new Event('details'));
      report(got.cv ? 'Saved, and the CV is printed.' : 'Saved, but the CV was not printed. That needs Google Chrome; the terminal of the server shows what went wrong.');
    } catch (e) {
      said.textContent = `Not saved: ${e.message}. If the server is older than this window, stop it and start it again.`;
    }
    save.disabled = false;
  };
  const pick = make('input', {type: 'file', accept: 'image/*', multiple: true, hidden: true}), add = make('button', {type: 'button', className: 'btn', textContent: 'Add photos ...', onclick: () => pick.click()});
  pick.onchange = async () => {
    const list = form.elements.photos;
    add.disabled = true;
    try {
      for (const file of pick.files) {
        said.textContent = `Adding ${file.name} ...`;
        const {photo} = await send({photo: await shrink(file)});
        list.value = [...list.value.split('\n').filter(line => line.trim() && !line.startsWith(photo)), photo + ' '].join('\n');
      }
      said.textContent = 'Added. Write a caption behind each file name, then save.';
      list.focus();
    } catch (e) {
      said.textContent = `Not added: ${e.message}. If the server is older than this window, stop it and start it again.`;
    }
    pick.value = '';
    add.disabled = false;
  };
  form.elements.photos.closest('fieldset').append(add, pick);
  win.body.classList.add('details');
  win.field = name => form.elements[name].focus();
  win.body.append(form, make('div', {className: 'foot'}, said, save));
  save.onclick = () => form.requestSubmit();
  report('Only you see this window. Everything you save is shown on the website.');
}

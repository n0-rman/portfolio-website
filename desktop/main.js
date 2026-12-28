import './scene.js';
import {openWindow, unfocus} from './windows.js';

document.querySelector('#desktop').onpointerdown = e => { if (!e.target.closest('button, a, #about')) unfocus(); };
Object.assign(window, {openWindow});

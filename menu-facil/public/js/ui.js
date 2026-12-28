// Componentes reutilizables: devuelven HTML como texto. Todo dato variable pasa por esc().
import { PAISES, paisesDe } from './ingredientes.js';
import { CREDITOS } from './creditos.js';
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const $ = (s, e = document) => e.querySelector(s);
const TRAZOS = {
  inicio: '<path d="M4 11.5 12 5l8 6.5V19a1 1 0 0 1-1 1h-4.5v-5h-5v5H5a1 1 0 0 1-1-1z"/>',
  despensa: '<path d="M6 3.5h12a1 1 0 0 1 1 1V20H5V4.5a1 1 0 0 1 1-1zM5 10h14M9 6v1.5M9 13v3"/>',
  menu: '<path d="M4.5 6.5h15V20h-15zM4.5 10.5h15M8.5 4v4M15.5 4v4"/>',
  mios: '<path d="M12 20S4.5 15.5 4.5 9.8A4 4 0 0 1 12 7.8a4 4 0 0 1 7.5 2C19.5 15.5 12 20 12 20z"/>',
  recetas: '<path d="M12 6.5C10 5 7 4.7 4 5v13.5c3-.3 6 0 8 1.5 2-1.5 5-1.8 8-1.5V5c-3-.3-6 0-8 1.5zM12 6.5V20"/>',
  compras: '<path d="M5 9h14l-1.2 10.2a1 1 0 0 1-1 .8H7.2a1 1 0 0 1-1-.8zM8.5 9 11 4M15.5 9 13 4"/>',
  ajustes: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
  corazon: '<path d="M12 20S4.5 15.5 4.5 9.8A4 4 0 0 1 12 7.8a4 4 0 0 1 7.5 2C19.5 15.5 12 20 12 20z"/>',
  cambio: '<path d="M5 9h12l-3-3.5M19 15H7l3 3.5"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>', mas: '<path d="M12 5v14M5 12h14"/>', menos: '<path d="M5 12h14"/>', cerrar: '<path d="m6 6 12 12M18 6 6 18"/>',
  izq: '<path d="m14.5 5-7 7 7 7"/>', der: '<path d="m9.5 5 7 7-7 7"/>', reloj: '<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>',
  basura: '<path d="M5 7h14M9.5 7V4.5h5V7M7 7l1 13h8l1-13"/>', chispa: '<path d="M12 4c.6 5 3 7.4 8 8-5 .6-7.4 3-8 8-.6-5-3-7.4-8-8 5-.6 7.4-3 8-8z"/>', buscar: '<circle cx="11" cy="11" r="6"/><path d="m15.5 15.5 4.5 4.5"/>', gente: '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.5-4 3.3-6 7-6s6.5 2 7 6"/>', lapiz: '<path d="M5 19l1-4L16.5 4.5l3 3L9 18z"/>',
};
export const ico = n => `<svg viewBox="0 0 24 24" aria-hidden="true">${TRAZOS[n]}</svg>`;
export const FOTOS = {}; // fotos propias: { receta: data URL }
export const foto = (r, mini) => `<img src="${FOTOS[r.id] ? esc(FOTOS[r.id]) : `img/${mini ? 't/' : ''}${esc(r.foto)}.webp`}" alt="" width="${mini ? 260 : 800}" height="${mini ? 260 : 600}" loading="lazy" decoding="async">`;
export const boton = (t, a, o = {}) => `<button type="button" class="btn ${o.c || ''}" data-a="${a}" ${datos(o.d)} ${o.off ? 'disabled' : ''}>${o.i ? ico(o.i) : ''}<span>${esc(t)}</span></button>`;
export const icoBtn = (i, t, a, d, c = '') => `<button type="button" class="ib ${c}" data-a="${a}" ${datos(d)} aria-label="${esc(t)}" title="${esc(t)}">${ico(i)}</button>`;
export const datos = d => Object.entries(d || {}).map(([k, v]) => `data-${k}="${esc(v)}"`).join(' ');
export const chip = (t, a, on, d) => `<button type="button" class="chip" data-a="${a}" ${datos(d)} aria-pressed="${!!on}">${on ? ico('check') : ''}${esc(t)}</button>`;
export const segmento = (nom, ops, val) => `<div class="seg" role="group" aria-label="${esc(nom)}">${ops.map(([v, t, a, d]) => `<button type="button" data-a="${a}" ${datos({ v, ...d })} aria-pressed="${String(v) === String(val)}">${esc(t)}</button>`).join('')}</div>`;
export const pasoNum = (nom, val, a, min = 1, max = 20) => `<div class="paso" role="group" aria-label="${esc(nom)}">${icoBtnOff('menos', 'Menos', a, -1, val <= min)}<b>${val}</b>${icoBtnOff('mas', 'Más', a, 1, val >= max)}</div>`;
const icoBtnOff = (i, t, a, v, off) => `<button type="button" class="ib" data-a="${a}" data-v="${v}" aria-label="${t}" ${off ? 'disabled' : ''}>${ico(i)}</button>`;
export const vacio = (t, d, acc = '') => `<div class="vacio"><h2>${esc(t)}</h2><p>${esc(d)}</p>${acc}</div>`;
export const tarjetaReceta = (r, extra = '', fav = false) => `<article class="receta"><a href="#receta-${esc(r.id)}">${foto(r)}<h3>${esc(r.n)}</h3></a><p>${r.min} min${paisesDe(r)[0] === 'otros' ? '' : ' · ' + paisesDe(r).map(p => PAISES[p]).slice(0, 2).join(' y ')}${r.tags.includes('sano') ? ' · Saludable' : ''}${extra}</p>${icoBtn('corazon', fav ? 'Quitar de favoritas' : 'Guardar en favoritas', 'fav', { id: r.id }, 'fav' + (fav ? ' on' : ''))}</article>`;
export function credito(r) {
  const c = CREDITOS[r.foto]; if (!c || FOTOS[r.id]) return '';
  return `<p class="nota">${c.ref || r.ia || r.foto !== r.id ? 'Foto de referencia: el plato puede verse distinto. ' : ''}Foto: <a href="${esc(c.u)}" target="_blank" rel="noopener">${esc(c.a)}</a>, <a href="${esc(c.lu)}" target="_blank" rel="noopener">${esc(c.l)}</a>, recortada.</p>`;
}
const hoja = () => $('#hoja');
export function abrirHoja(titulo, cuerpo, c = '') {
  const h = hoja(); h.className = c;
  h.innerHTML = `<div class="hoja-c"><header><h2 id="hoja-t">${esc(titulo)}</h2>${icoBtn('cerrar', 'Cerrar', 'cerrar')}</header><div class="hoja-b">${cuerpo}</div></div>`;
  if (!h.open) h.showModal();
}
export const cerrarHoja = () => hoja().open && hoja().close();
let tid;
let desde = 0;
// Al cambiar de pantalla se retira el aviso anterior, pero no el que acaba de salir.
export const quitarAviso = () => { if (Date.now() - desde > 500) $('#aviso').classList.remove('on'); };
export function aviso(t, deshacer) {
  const a = $('#aviso'); clearTimeout(tid);
  a.innerHTML = `<span>${esc(t)}</span>${deshacer ? '<button type="button" data-a="deshacer">Deshacer</button>' : ''}`; a.classList.add('on'); desde = Date.now();
  tid = setTimeout(() => a.classList.remove('on'), deshacer ? 8000 : 3800);
}

// Estado de la app y almacenamiento. Guarda siempre en este dispositivo;
// dentro de claude.ai sincroniza además con el espacio privado de la persona.
import { PREFS } from './gen.js';
import { preparar } from './recetas.js';
import { ING, registrar } from './ingredientes.js';
const VACIO = () => ({ misIng: {}, despensa: {}, prefs: { ...PREFS }, favs: [], menu: null, historial: [], misRecetas: {}, fotos: {} });
export const S = VACIO();
const CLAVES = Object.keys(S), P = 'menufacil:', T = {};
// Las fotos de la persona ocupan mucho: se quedan en el dispositivo.
const EN_NUBE = CLAVES.filter(k => k !== 'fotos');
export let guardado = 'dispositivo';

function normal(k, v) {
  if (k === 'prefs') return { ...PREFS, ...v };
  if (k === 'misIng') { registrar(v, true); return v || {}; }
  if (k === 'misRecetas') return Object.fromEntries(Object.entries(v || {}).filter(([, r]) => r.ing?.every(([i]) => ING[i])).map(([i, r]) => [i, preparar(r)]));
  return v ?? VACIO()[k];
}
for (const k of CLAVES) {
  try { const x = JSON.parse(localStorage.getItem(P + k)); if (x) { S[k] = normal(k, x.v); T[k] = x.t; } } catch { /* sin datos o sin permiso */ }
}
// Antes los ingredientes propios vivían dentro de la despensa. Ahora tienen su lugar y no se pierden al desmarcarlos.
function alDia() {
  for (const x of Object.values(S.despensa)) if (x.propio) { S.misIng[x.id] ||= { id: x.id, n: x.n, cat: x.cat, u: x.u, como: x.como }; S.despensa[x.id] = { id: x.id, q: x.q ?? null }; }
  registrar(S.misIng);
}
alDia();
const cola = {}, INICIO = Date.now(); let nube = null;
export function guardar(...ks) {
  let bien = true;
  for (const k of ks) {
    T[k] = Date.now();
    try { localStorage.setItem(P + k, JSON.stringify({ t: T[k], v: S[k] })); } catch { bien = false; if (k !== 'fotos') guardado = nube ? guardado : 'memoria'; }
    subir(k);
  }
  return bien;
}
function subir(k) {
  if (!nube || k === 'fotos') return;
  clearTimeout(cola[k]?.id);
  const c = cola[k] ||= {};
  c.id = setTimeout(async () => {
    if (c.activa) return subir(k);
    c.activa = true;
    try { await nube.doc(k).set({ t: T[k], v: JSON.stringify(S[k]) }); } catch { /* queda en el dispositivo; se reintenta al próximo cambio */ }
    c.activa = false;
  }, 500);
}
export async function conectarNube(alCambiar) {
  if (!window.claude?.use) return;
  try {
    const [db, user] = await Promise.all([window.claude.use('db'), window.claude.use('user')]);
    const id = db && user && await user.id(); if (!id) return;
    const col = db.collection('data/users/' + id);
    const snap = await Promise.all(EN_NUBE.map(k => col.doc(k).get()));
    nube = col; guardado = 'cuenta';
    let nuevo = false;
    EN_NUBE.forEach((k, i) => {
      const s = snap[i], x = s.exists ? s.data() : null;
      if (x && T[k] >= INICIO) { // editado aquí antes de conectar: une en vez de pisar lo de la cuenta
        const v = normal(k, JSON.parse(x.v));
        if (['misIng', 'despensa', 'misRecetas'].includes(k)) S[k] = { ...v, ...S[k] };
        if (k === 'favs') S.favs = [...new Set([...S.favs, ...v])];
        if (k === 'historial') S.historial = [...S.historial, ...v.filter(m => !S.historial.some(y => y.id === m.id))].slice(0, 12);
        guardar(k); nuevo = true;
      } else if (x && x.t > (T[k] || 0)) {
        S[k] = normal(k, JSON.parse(x.v)); T[k] = x.t; nuevo = true;
        try { localStorage.setItem(P + k, JSON.stringify({ t: x.t, v: S[k] })); } catch { /* ok */ }
      } else if (T[k] && !s.metadata?.fromCache && (!x || x.t < T[k])) subir(k);
    });
    alDia(); alCambiar(nuevo);
  } catch { /* sin nube: sigue en el dispositivo */ }
}
export const exportar = () => JSON.stringify({ app: 'menu-facil', v: 1, datos: S });
export function importar(t) {
  const j = JSON.parse(t);
  if (j.app !== 'menu-facil' || !j.datos) throw Error('formato');
  const n = {}; for (const k of CLAVES) n[k] = normal(k, j.datos[k]);
  Object.assign(S, n); alDia(); guardar(...CLAVES);
}
export function borrarTodo() { Object.assign(S, VACIO()); registrar({}); guardar(...CLAVES); }

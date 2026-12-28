// Motor local de menús. Funciones puras: sin pantalla, sin red, sin almacenamiento.
import { ING, DIETAS, PAISES, SUST, SUPUESTOS, SABOR, paisesDe } from './ingredientes.js';

export const MOM = { d: 'Desayuno', a: 'Almuerzo', c: 'Cena' };
export const MODOS = {
  normal: { n: 'Equilibrado', d: 'Variado, a tu gusto' },
  nococinar: { n: 'No quiero cocinar', d: 'Ensamblar o máximo 20 minutos' },
  barato: { n: 'Tengo poco dinero', d: 'Lo más económico y rendidor' },
  sano: { n: 'Quiero comer saludable', d: 'Vegetales, fibra y proteína magra' },
  rapido: { n: 'Tengo poco tiempo', d: 'Platos de 25 minutos o menos' },
  sorpresa: { n: 'Sorpréndeme', d: 'Platos que no esperabas' },
  aprovecha: { n: 'Aprovecha lo que tengo', d: 'Usar la mayor variedad de tu despensa' },
};
export const PREFS = { personas: 4, tiempo: 60, finde: true, dietas: [], excluir: [], noPlatos: [], paises: ['pr'], momentos: ['d', 'a', 'c'] };
// Cocina elegida: lista de países; vacía = todas mezcladas.
export const enCocina = (r, prefs) => r.mia || !prefs.paises.length || paisesDe(r).some(p => prefs.paises.includes(p));
export const nombreCocina = l => !l?.length ? 'Todos los países' : l.length > 3 ? `${l.length} países` : l.map(p => PAISES[p]).join(' + ');

export const isoLocal = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
export const aFecha = s => { const [a, m, d] = s.split('-').map(Number); return new Date(a, m - 1, d); };
export const masDias = (s, n) => { const d = aFecha(s); d.setDate(d.getDate() + n); return isoLocal(d); };

function azar(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// Despensa -> { ingrediente: cantidad }. Sin cantidad anotada = "tengo suficiente" (Infinity).
export function existencias(despensa) {
  const s = {};
  for (const x of Object.values(despensa)) {
    const id = ING[x.id] ? x.id : x.como;
    if (!ING[id]) continue;
    s[id] = (s[id] || 0) + (x.q == null ? Infinity : x.q);
  }
  return s;
}

export function permitida(r, prefs) {
  const veto = DIETAS.filter(d => prefs.dietas.includes(d.id)).map(d => d.m).join('');
  return !prefs.noPlatos?.includes(r.id) && ![...veto].some(m => r.marcas.includes(m)) && !r.ing.some(([i]) => prefs.excluir.includes(i));
}

/* Cómo se hace la receta con lo que queda en casa.
   usa: { ingrediente: cantidad }, partes: qué pasa con cada ingrediente, falta: lo imprescindible que no hay. */
export function plan(r, queda, esc, prefs = PREFS) {
  const usa = {}, falta = [];
  const vetada = i => prefs.excluir.includes(i) || DIETAS.some(d => prefs.dietas.includes(d.id) && [...d.m].some(m => ING[i].m.includes(m)));
  const partes = r.ing.map(([i, q]) => {
    for (const [j, f] of [[i, 1], ...(SUST[i] || [])]) {
      const n = q * esc * f, van = usa[j] || 0;
      if (j !== i && (vetada(j) || r.ing.some(x => x[0] === j) && !SUPUESTOS.includes(j))) continue;
      if (queda[j] > 0 && queda[j] - van >= n - 1e-6) { usa[j] = van + n; return { i, q: q * esc, j, n }; }
      if (SUPUESTOS.includes(j)) return { i, q: q * esc, j, n, sup: 1 };
    }
    if (r.omite.includes(i)) return { i, q: q * esc, sin: 1 };
    falta.push(i); return { i, q: q * esc, falta: 1 };
  });
  // Un guiso criollo necesita al menos algo que le dé sabor.
  if (!r.mia && !falta.length && r.ing.some(x => x[0] === 'sofrito')) {
    const s = partes.filter(p => SABOR.includes(p.i));
    if (s.length && s.every(p => p.sin)) { falta.push(s[0].i); s[0].falta = 1; delete s[0].sin; }
  }
  return { usa, partes, falta, ok: !falta.length };
}
const gasta = (queda, p) => { for (const i in p.usa) queda[i] = Math.max(0, queda[i] - p.usa[i]); };

export function cobertura(p) {
  const l = p.partes.filter(x => !SUPUESTOS.includes(x.i));
  return l.length ? l.reduce((t, x) => t + (x.sin || x.falta ? 0 : x.j === x.i ? 1 : .8), 0) / l.length : 1;
}

function contexto(o) {
  const prefs = { ...PREFS, ...o.prefs }, modo = o.modo || 'normal', esc = prefs.personas / 4;
  const queda = existencias(o.despensa || {}), memo = new Map();
  const rnd = azar(o.semilla ?? 1), todas = Object.values(o.recetas).filter(r => permitida(r, prefs));
  const c = { prefs, modo, esc, queda, rnd, todas, usados: new Set(), avisos: new Set(), favs: o.favs || [], recientes: o.recientes || [] };
  c.plan = r => { let p = memo.get(r.id); if (!p) memo.set(r.id, p = plan(r, queda, esc, prefs)); return p; };
  c.gasta = r => { const p = plan(r, queda, esc, prefs); gasta(queda, p); Object.keys(p.usa).forEach(i => c.usados.add(i)); memo.clear(); };
  return c;
}
// Descuenta los platos ya puestos que faltan por cocinar.
const reserva = (c, dias, recetas, hoy, salvo) => dias.forEach((d, k) => { for (const x of 'dac') if (d[x] && !d[x].ok && d.f >= hoy && !salvo?.(k, x) && recetas[d[x].r]) c.gasta(recetas[d[x].r]); });

function candidatas(c, mom, fecha) {
  let base = c.todas.filter(r => r.mom.includes(mom) && c.plan(r).ok);
  const local = base.filter(r => enCocina(r, c.prefs));
  if (local.length >= 3) base = local;
  else if (base.length > local.length) c.avisos.add('Con lo que tienes salen pocos platos de la cocina que escogiste, así que completé con otros países.');
  const dia = aFecha(fecha).getDay(), finde = dia === 0 || dia === 6;
  let max = c.prefs.tiempo && !(finde && c.prefs.finde) ? c.prefs.tiempo : 999;
  if (c.modo === 'rapido') max = Math.min(max, 25);
  if (c.modo === 'nococinar') max = Math.min(max, 20);
  let p = base.filter(r => r.min <= max);
  if (c.modo === 'sano') { const s = p.filter(r => r.tags.includes('sano')); if (s.length >= 3) p = s; else if (base.length) c.avisos.add('Con lo que tienes hay pocos platos saludables, así que completé con otros.'); }
  if (p.length < 3 && base.length > p.length) {
    c.avisos.add('Hay muy pocos platos dentro de tu límite de tiempo, así que incluí algunos un poco más largos.');
    p = [...base].sort((a, b) => a.min - b.min).slice(0, Math.max(6, p.length));
  }
  return p;
}

// dias: [{f, d, a, c}] con {r: id}. Puntúa la receta r para el día n y momento mom.
function puntuar(c, r, dias, n, mom, recetas) {
  const m = c.modo, principal = mom !== 'd';
  const p = c.plan(r);
  let s = cobertura(p) * (m === 'sorpresa' ? 2 : 4.5);
  if (m === 'aprovecha') s += Object.keys(p.usa).filter(i => !ING[i].b && !c.usados.has(i)).length * 2.5;
  const margen = principal ? 12 : 6;
  const quiero = c.prefs.paises.length ? c.prefs.paises : Object.keys(PAISES), van = {}; let tot = 0;
  dias.forEach((d, k) => {
    for (const x of 'dac') {
      const v = d[x]?.r && recetas[d[x].r];
      if (!v || (k === n && x === mom)) continue;
      const dist = Math.abs(k - n);
      if (v.id === r.id) s -= dist === 0 ? 100 : dist < margen ? 4 + 9 * (1 - dist / margen) : .5;
      if (principal === (x !== 'd')) {
        const l = paisesDe(v).filter(p => quiero.includes(p));
        tot++; l.forEach(p => van[p] = (van[p] || 0) + 1 / l.length);
      }
      if (principal && x !== 'd') {
        if (v.prot === r.prot) s -= dist === 0 ? 3 : dist === 1 ? 1 : 0;
      }
    }
  });
  // Fuera de la cocina elegida solo entra lo imprescindible; entre varias, reparte los platos.
  const mios = paisesDe(r).filter(p => quiero.includes(p));
  if (!mios.length) s -= r.mia ? 0 : 7;
  else if (quiero.length > 1 && tot) s += Math.max(...mios.map(p => 1 / quiero.length - (van[p] || 0) / tot)) * 8;
  if (r.min > 90) s -= 2.5;
  if (c.favs.includes(r.id)) s += m === 'sorpresa' ? -1 : 4;
  if (c.recientes.includes(r.id)) s -= m === 'sorpresa' ? 4 : 1.2;
  if (m === 'nococinar') s += r.tags.includes('nc') ? 4 : 0;
  if (m === 'barato') s += (r.tags.includes('eco') ? 2 : 0) - r.costo * .8;
  if (m === 'rapido' || m === 'nococinar') s -= r.min / 15;
  return s;
}

// Menú solo con lo que hay en la despensa. `previos` son días ya hechos: se respetan sus platos y se llenan los huecos.
export function generar(o) {
  const c = contexto(o), dias = o.previos ? o.previos.map(d => ({ ...d })) : Array.from({ length: o.dias }, (_, n) => ({ f: masDias(o.inicio, n) }));
  if (o.previos) reserva(c, dias, o.recetas, o.inicio);
  let huecos = 0;
  dias.forEach((dia, n) => {
    if (dia.f < o.inicio) return;
    for (const mom of 'dac') {
      if (dia[mom] || !c.prefs.momentos.includes(mom)) continue;
      const cand = candidatas(c, mom, dia.f);
      if (!cand.length) { huecos++; continue; }
      const j = c.modo === 'sorpresa' ? 5 : 1.6;
      let mejor, ms = -1e9;
      for (const r of cand) { const s = puntuar(c, r, dias, n, mom, o.recetas) + c.rnd() * j; if (s > ms) { ms = s; mejor = r; } }
      dia[mom] = { r: mejor.id }; c.gasta(mejor);
    }
  });
  if (huecos) c.avisos.add(`${huecos === 1 ? 'Una comida quedó' : `${huecos} comidas quedaron`} sin plato porque tu despensa no alcanza.`);
  const fuertes = dias.flatMap(d => [d.a?.r, d.c?.r]).filter(Boolean);
  if (fuertes.length > 5 && new Set(fuertes).size <= fuertes.length / 2) c.avisos.add('Repetí platos porque con lo que marcaste salen pocos distintos. Mientras más marques, más variado sale.');
  return { dias, huecos, avisos: [...c.avisos] };
}

// Platos pendientes que ya no se pueden hacer con la despensa: [[día, momento], ...]
export function imposibles(menu, o, hoy) {
  const c = contexto(o), malos = [];
  menu.dias.forEach((d, n) => { for (const x of 'dac') { const r = d[x] && !d[x].ok && d.f >= hoy && o.recetas[d[x].r]; if (r) c.plan(r).ok ? c.gasta(r) : malos.push([n, x]); } });
  return malos;
}

// Opciones para cambiar un solo plato, de mejor a peor. Solo las que se pueden hacer con lo que queda.
export function alternativas(o, dias, n, mom, hoy = '') {
  const c = contexto(o), actual = dias[n][mom]?.r;
  reserva(c, dias, o.recetas, hoy, (k, x) => k === n && x === mom);
  return c.todas.filter(r => r.mom.includes(mom) && r.id !== actual && c.plan(r).ok)
    .map(r => ({ r, s: puntuar(c, r, dias, n, mom, o.recetas) + c.rnd() * .5 - (enCocina(r, c.prefs) ? 0 : 30), sin: c.plan(r).partes.filter(p => p.sin).map(p => p.i) }))
    .sort((a, b) => b.s - a.s);
}

// Qué recetas salen ahora mismo con la despensa.
export const posibles = o => { const c = contexto(o); return c.todas.filter(r => c.plan(r).ok); };

// Ingredientes sin marcar que abrirían más platos. Sirve para preguntar "¿también tienes...?".
export function preguntas(o, max = 8) {
  const c = contexto(o), pts = {};
  for (const r of c.todas) { const f = c.plan(r).falta; for (const i of f) if (!(i in c.queda)) pts[i] = (pts[i] || 0) + (enCocina(r, c.prefs) ? 1 : .3) / f.length ** 2; }
  return Object.keys(pts).sort((a, b) => pts[b] - pts[a]).slice(0, max);
}

const FR = { .25: '¼', .33: '⅓', .5: '½', .67: '⅔', .75: '¾' };
export function num(q) {
  if (q >= 10) return String(Math.round(q));
  let e = Math.floor(q + 1e-6), f = q - e;
  const k = [0, .25, .33, .5, .67, .75, 1].reduce((a, b) => Math.abs(b - f) < Math.abs(a - f) ? b : a);
  if (k === 1) { e++; return String(e); }
  if (!k) return e ? String(e) : '⅛';
  return (e || '') + FR[k];
}
const PL = { ud: ['', ''], taza: ['taza', 'tazas'], lata: ['lata', 'latas'], lonja: ['lonja', 'lonjas'], rebanada: ['rebanada', 'rebanadas'], diente: ['diente', 'dientes'], sobre: ['sobre', 'sobres'], mazo: ['mazo', 'mazos'], paquete: ['paquete', 'paquetes'], botella: ['botella', 'botellas'] };
export const cant = (q, u) => { const n = num(q), p = PL[u]; return (n + ' ' + (p ? p[q > 1.01 ? 1 : 0] : u)).trim(); };

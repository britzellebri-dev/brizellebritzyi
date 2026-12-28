// Motor local de menús. Funciones puras: sin pantalla, sin red, sin almacenamiento.
import { ING, DIETAS, PAISES, paisesDe } from './ingredientes.js';

export const MOM = { d: 'Desayuno', a: 'Almuerzo', c: 'Cena' };
export const MODOS = {
  normal: { n: 'Equilibrado', d: 'Variado, con tus ingredientes y preferencias' },
  nococinar: { n: 'No quiero cocinar', d: 'Ensamblar o máximo 20 minutos' },
  barato: { n: 'Tengo poco dinero', d: 'Lo más económico y rendidor' },
  sano: { n: 'Quiero comer saludable', d: 'Vegetales, fibra y proteína magra' },
  rapido: { n: 'Tengo poco tiempo', d: 'Platos de 25 minutos o menos' },
  sorpresa: { n: 'Sorpréndeme', d: 'Platos que no esperabas' },
  aprovecha: { n: 'Aprovecha lo que tengo', d: 'Comprar lo mínimo posible' },
};
export const PREFS = { personas: 4, presup: 0, tiempo: 60, finde: true, dietas: [], excluir: [], paises: ['pr'], momentos: ['d', 'a', 'c'] };
// Cocina elegida: lista de países; vacía = todas mezcladas.
export const enCocina = (r, prefs) => !prefs.paises.length || paisesDe(r).some(p => prefs.paises.includes(p));
export const nombreCocina = l => !l?.length ? 'Todos los países' : l.length > 3 ? `${l.length} países` : l.map(p => PAISES[p]).join(' + ');

export const isoLocal = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
export const aFecha = s => { const [a, m, d] = s.split('-').map(Number); return new Date(a, m - 1, d); };
export const masDias = (s, n) => { const d = aFecha(s); d.setDate(d.getDate() + n); return isoLocal(d); };

function azar(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// Despensa -> { ingrediente: cantidad }. Sin cantidad anotada = "tengo suficiente" (Infinity).
export function existencias(despensa) {
  const s = {};
  for (const x of Object.values(despensa)) {
    const id = x.como || x.id;
    if (!ING[id]) continue;
    s[id] = (s[id] || 0) + (x.q == null ? Infinity : x.q);
  }
  return s;
}

export function permitida(r, prefs) {
  const veto = DIETAS.filter(d => prefs.dietas.includes(d.id)).map(d => d.m).join('');
  return ![...veto].some(m => r.marcas.includes(m)) && !r.ing.some(([i]) => prefs.excluir.includes(i));
}

const costoFalta = (id, falta) => falta > 1e-6 ? Math.ceil(falta / ING[id].q - 1e-6) * ING[id].p : 0;
const costoIng = (id, need, stock) => costoFalta(id, need - (stock[id] || 0));

export function cobertura(r, disponible, esc) {
  let w = 0, ok = 0;
  for (const [i, q] of r.ing) {
    if (ING[i].b) continue;
    const p = .6 + Math.min(3, q / ING[i].q * ING[i].p) * .5; w += p;
    ok += p * Math.min(1, disponible(i) / (q * esc));
  }
  return w ? ok / w : 1;
}

function contexto(o) {
  const prefs = { ...PREFS, ...o.prefs }, modo = o.modo || 'normal', esc = prefs.personas / 4;
  const stock = existencias(o.despensa || {}), need = {};
  const rnd = azar(o.semilla ?? 1), todas = Object.values(o.recetas).filter(r => permitida(r, prefs));
  const disponible = i => { const s = stock[i] || 0, n = need[i] || 0; if (s >= n) return s - n; return Math.ceil((n - s) / ING[i].q - 1e-6) * ING[i].q - (n - s); };
  const suma = (r, sg) => { for (const [i, q] of r.ing) need[i] = Math.max(0, (need[i] || 0) + sg * q * esc); };
  const extra = r => r.ing.reduce((t, [i, q]) => t + costoIng(i, (need[i] || 0) + q * esc, stock) - costoIng(i, need[i] || 0, stock), 0);
  return { prefs, modo, esc, stock, need, rnd, todas, disponible, suma, extra, avisos: new Set(), favs: o.favs || [], recientes: o.recientes || [] };
}

function candidatas(c, mom, fecha) {
  let base = c.todas.filter(r => r.mom.includes(mom));
  const local = base.filter(r => enCocina(r, c.prefs));
  if (local.length >= 3) base = local;
  else if (base.length > local.length) c.avisos.add(`Con tus restricciones hay muy pocos platos de ${MOM[mom].toLowerCase()} de la cocina que escogiste, así que completé con otros países.`);
  const dia = aFecha(fecha).getDay(), finde = dia === 0 || dia === 6;
  let max = c.prefs.tiempo && !(finde && c.prefs.finde) ? c.prefs.tiempo : 999;
  if (c.modo === 'rapido') max = Math.min(max, 25);
  if (c.modo === 'nococinar') max = Math.min(max, 20);
  let p = base.filter(r => r.min <= max);
  if (c.modo === 'sano') { const s = p.filter(r => r.tags.includes('sano')); if (s.length >= 3) p = s; else if (base.length) c.avisos.add('Con tus restricciones hay pocos platos saludables, así que completé con otros.'); }
  if (p.length < 3 && base.length > p.length) {
    c.avisos.add('Hay muy pocos platos dentro de tu límite de tiempo, así que incluí algunos un poco más largos.');
    p = [...base].sort((a, b) => a.min - b.min).slice(0, Math.max(6, p.length));
  }
  return p;
}

// dias: [{f, d, a, c}] con {r: id}. Puntúa la receta r para el día n y momento mom.
function puntuar(c, r, dias, n, mom, recetas) {
  const m = c.modo, principal = mom !== 'd';
  let s = cobertura(r, c.disponible, c.esc) * (m === 'aprovecha' ? 9 : m === 'sorpresa' ? 2 : 4.5);
  s -= c.extra(r) / Math.max(1, c.esc) * (m === 'barato' ? .55 : m === 'aprovecha' ? .4 : .13);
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
  if (!mios.length) s -= 30;
  else if (quiero.length > 1 && tot) s += Math.max(...mios.map(p => 1 / quiero.length - (van[p] || 0) / tot)) * 8;
  if (r.min > 90) s -= 2.5;
  if (c.favs.includes(r.id)) s += m === 'sorpresa' ? -1 : 1.2;
  if (c.recientes.includes(r.id)) s -= m === 'sorpresa' ? 4 : 1.2;
  if (m === 'nococinar') s += r.tags.includes('nc') ? 4 : 0;
  if (m === 'barato') s += (r.tags.includes('eco') ? 2 : 0) - r.costo * .8;
  if (m === 'rapido' || m === 'nococinar') s -= r.min / 15;
  return s;
}

export function generar(o) {
  const c = contexto(o), dias = [];
  for (let n = 0; n < o.dias; n++) {
    const dia = { f: masDias(o.inicio, n) }; dias.push(dia);
    for (const mom of 'dac') {
      if (!c.prefs.momentos.includes(mom)) continue;
      const cand = candidatas(c, mom, dia.f);
      if (!cand.length) { c.avisos.add(`No tengo recetas de ${MOM[mom].toLowerCase()} que cumplan todas tus restricciones.`); continue; }
      const j = c.modo === 'sorpresa' ? 5 : 1.6;
      let mejor, ms = -1e9;
      for (const r of cand) { const s = puntuar(c, r, dias, n, mom, o.recetas) + c.rnd() * j; if (s > ms) { ms = s; mejor = r; } }
      dia[mom] = { r: mejor.id }; c.suma(mejor, 1);
    }
  }
  const limite = c.prefs.presup ? c.prefs.presup * o.dias / 7 : 0;
  let costo = total(c);
  if (limite && costo > limite) costo = abaratar(c, dias, o.recetas, limite, costo);
  if (limite && costo > limite + .01) c.avisos.add(`Lo más bajo que logré es unos $${Math.round(costo)} en compras, por encima de tu presupuesto de $${Math.round(limite)}. Marca más ingredientes o prueba “Tengo poco dinero”.`);
  return { dias, costo, avisos: [...c.avisos] };
}
const total = c => Object.keys(c.need).reduce((t, i) => t + costoIng(i, c.need[i], c.stock), 0);

// Cambia platos caros por otros más económicos hasta entrar en el presupuesto.
function abaratar(c, dias, recetas, limite, costo) {
  for (let it = 0; it < 80 && costo > limite; it++) {
    let mejor = null, mv = -.05;
    dias.forEach((d, n) => {
      for (const mom of 'dac') {
        if (!d[mom]) continue;
        const viejo = recetas[d[mom].r], ec = c.extra(viejo);
        c.suma(viejo, -1); const base = c.extra(viejo);
        for (const r of candidatas(c, mom, d.f)) {
          if (r === viejo) continue;
          let rep = 0;
          dias.forEach((x, k) => { for (const y of 'dac') if (x[y]?.r === r.id) rep += k === n ? 99 : Math.abs(k - n) <= 3 ? 3 : .6; });
          const v = c.extra(r) - base + rep;
          if (v < mv) { mv = v; mejor = [d, mom, viejo, r]; }
        }
        c.suma(viejo, 1);
      }
    });
    if (!mejor) break;
    const [d, mom, v, r] = mejor;
    c.suma(v, -1); c.suma(r, 1); d[mom] = { r: r.id }; costo = total(c);
  }
  return costo;
}

// Opciones para cambiar un solo plato, de mejor a peor.
export function alternativas(o, dias, n, mom) {
  const c = contexto(o), actual = dias[n][mom]?.r;
  dias.forEach((d, k) => { for (const x of 'dac') if (d[x] && !d[x].ok && !(k === n && x === mom) && o.recetas[d[x].r]) c.suma(o.recetas[d[x].r], 1); });
  return c.todas.filter(r => r.mom.includes(mom) && r.id !== actual)
    .map(r => ({ r, s: puntuar(c, r, dias, n, mom, o.recetas) + c.rnd() * .5, cob: cobertura(r, c.disponible, c.esc) }))
    .sort((a, b) => b.s - a.s);
}

// Lista de compras: lo que falta para las comidas pendientes desde `hoy`.
export function compras(menu, recetas, despensa, hoy) {
  const stock = existencias(despensa), need = {}, usos = {};
  for (const d of menu.dias) {
    if (d.f < hoy) continue;
    for (const x of 'dac') {
      const r = d[x] && !d[x].ok && recetas[d[x].r]; if (!r) continue;
      for (const [i, q] of r.ing) { need[i] = (need[i] || 0) + q * menu.personas / 4; (usos[i] ||= new Set()).add(r.n); }
    }
  }
  const items = [];
  for (const i in need) {
    const falta = need[i] - (stock[i] || 0);
    if (falta <= 1e-6) continue;
    const paq = Math.ceil(falta / ING[i].q - 1e-6);
    items.push({ id: i, need: need[i], tengo: stock[i] || 0, falta, paq, precio: paq * ING[i].p, usos: [...usos[i]] });
  }
  return { items, total: items.reduce((t, x) => t + x.precio, 0), cubiertos: Object.keys(need).length - items.length };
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

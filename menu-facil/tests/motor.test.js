import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { RECETAS } from '../public/js/recetas.js';
import { ING, DIETAS, PAQUETES } from '../public/js/ingredientes.js';
import { CREDITOS } from '../public/js/creditos.js';
import { generar, alternativas, compras, MODOS, PREFS, num, cant, masDias } from '../public/js/gen.js';

const base = { recetas: RECETAS, inicio: '2026-12-28', despensa: {}, prefs: PREFS, semilla: 7 };
const desp = (...ids) => Object.fromEntries(ids.map(id => [id, { id, q: null }]));
const platos = m => m.dias.flatMap(d => ['d', 'a', 'c'].map(x => d[x]?.r).filter(Boolean));

test('datos: fotos, créditos, pasos e ingredientes', () => {
  for (const r of Object.values(RECETAS)) {
    assert.ok(existsSync(new URL(`../public/img/${r.foto}.webp`, import.meta.url)) && existsSync(new URL(`../public/img/t/${r.foto}.webp`, import.meta.url)), r.id);
    assert.ok(CREDITOS[r.foto]?.u, r.id); assert.ok(r.pasos.length >= 3 && r.min > 0 && r.ing.length > 2, r.id);
  }
  for (const p of PAQUETES) for (const i of p.ids) assert.ok(ING[i], i);
});
for (const dias of [7, 15, 30]) for (const modo of Object.keys(MODOS)) test(`menú completo ${dias} días, ${modo}`, () => {
  const m = generar({ ...base, dias, modo });
  assert.equal(m.dias.length, dias); assert.equal(platos(m).length, dias * 3);
  for (const d of m.dias) { assert.notEqual(d.a.r, d.c.r); assert.ok(RECETAS[d.d.r].mom.includes('d') && RECETAS[d.a.r].mom.includes('a') && RECETAS[d.c.r].mom.includes('c')); }
});
test('fechas consecutivas, incluso al cambiar de año', () => { assert.equal(masDias('2026-12-28', 4), '2027-01-01'); });
test('las dietas y exclusiones nunca se relajan', () => {
  for (const d of DIETAS) for (const modo of Object.keys(MODOS)) {
    const m = generar({ ...base, dias: 15, modo, prefs: { ...PREFS, dietas: [d.id], excluir: ['ajo'] } });
    for (const id of platos(m)) { assert.ok(![...d.m].some(x => RECETAS[id].marcas.includes(x)), d.id + id); assert.ok(!RECETAS[id].ing.some(i => i[0] === 'ajo')); }
  }
});
test('respeta el tiempo entre semana', () => {
  const m = generar({ ...base, dias: 7, prefs: { ...PREFS, tiempo: 30, finde: false } });
  for (const id of platos(m)) assert.ok(RECETAS[id].min <= 30);
});
test('aprovecha la despensa: usa más lo que hay y compra menos', () => {
  const d = desp('arroz', 'habichuelas', 'pollo', 'papas', 'huevos', 'pan', 'platanos', 'carne-molida', ...PAQUETES[0].ids);
  const a = generar({ ...base, dias: 7, modo: 'aprovecha', despensa: d }), b = generar({ ...base, dias: 7, modo: 'aprovecha' });
  assert.ok(a.costo < b.costo * .7, `${a.costo} ${b.costo}`);
});
test('presupuesto: ajusta el menú y avisa si no se puede', () => {
  const libre = generar({ ...base, dias: 7 }), tope = Math.round(libre.costo * .75);
  const m = generar({ ...base, dias: 7, prefs: { ...PREFS, presup: tope } });
  assert.ok(m.costo <= tope || m.avisos.length, m.costo + '');
  assert.ok(generar({ ...base, dias: 7, prefs: { ...PREFS, presup: 5 } }).avisos.some(a => a.includes('presupuesto')));
});
test('el costo del menú coincide con la lista de compras', () => {
  const d = { arroz: { id: 'arroz', q: 2 }, huevos: { id: 'huevos', q: 6 } };
  const m = generar({ ...base, dias: 15, despensa: d, prefs: { ...PREFS, personas: 3, presup: 100 } });
  assert.ok(Math.abs(compras({ ...m, personas: 3 }, RECETAS, d, base.inicio).total - m.costo) < .01);
});
test('compras: resta lo que hay, omite lo cocinado y los días pasados', () => {
  const menu = { personas: 8, dias: [{ f: '2026-12-27', a: { r: 'lasagna' } }, { f: '2026-12-28', a: { r: 'arroz-habichuelas' }, c: { r: 'pizza', ok: 1 } }] };
  const l = compras(menu, RECETAS, { arroz: { id: 'arroz', q: 1 }, x: { id: 'x', como: 'habichuelas', q: null } }, '2026-12-28').items;
  assert.equal(l.find(i => i.id === 'arroz').falta, 3);
  assert.ok(!l.some(i => ['habichuelas', 'masa-pizza', 'lasagna'].includes(i.id)));
});
test('alternativas: mismo momento, sin el plato actual', () => {
  const m = generar({ ...base, dias: 7 }), alt = alternativas(base, m.dias, 2, 'c');
  assert.ok(alt.length > 20); assert.ok(alt.every(a => a.r.id !== m.dias[2].c.r && a.r.mom.includes('c')));
});
test('variedad: 7 días sin repetir almuerzo ni cena', () => {
  for (let s = 1; s < 15; s++) { const p = generar({ ...base, dias: 7, semilla: s }).dias.flatMap(d => [d.a.r, d.c.r]); assert.equal(new Set(p).size, 14); }
});
test('proporción criolla según preferencia', () => {
  const f = c => generar({ ...base, dias: 7, prefs: { ...PREFS, criolla: c } }).dias.flatMap(d => [d.a.r, d.c.r]).filter(i => RECETAS[i].tags.includes('pr')).length;
  assert.ok(f('mucho') > f('balance') && f('balance') > f('poco'), [f('mucho'), f('balance'), f('poco')].join());
});
test('cantidades legibles', () => { assert.equal(num(1.5), '1½'); assert.equal(num(.98), '1'); assert.equal(cant(2, 'taza'), '2 tazas'); assert.equal(cant(3, 'ud'), '3'); });

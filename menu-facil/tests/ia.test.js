import test from 'node:test';
import assert from 'node:assert/strict';
import { construir, extraerJSON, leerReceta, leerMenu } from '../public/js/ia-prompts.js';
import { PREFS } from '../public/js/gen.js';
import { RECETAS } from '../public/js/recetas.js';
const hay = Object.fromEntries(['arroz', 'huevos'].map(id => [id, { id, q: null }]));
const base = { nombre: 'Arroz con huevo', descripcion: 'Rápido', minutos: 20, desayuno: false, almuerzo_o_cena: true, pais: 'pr', saludable: false, economica: true, ingredientes: [{ id: 'arroz', cantidad: 2 }, { id: 'huevos', cantidad: 4 }], pasos: ['Cocina el arroz.', 'Fríe los huevos.'], foto: 'no-existe' };
test('receta válida queda lista para usar', () => { const r = leerReceta(base, PREFS, hay); assert.equal(r.mom, 'ac'); assert.ok(r.tags.includes('pr')); assert.ok(RECETAS[r.foto]); assert.ok(r.costo > 0); });
test('no esconde ingredientes desconocidos', () => assert.throws(() => leerReceta({ ...base, ingredientes: [...base.ingredientes, { id: 'nueces-raras', cantidad: 1 }] }, PREFS, hay), /no reconozco/));
test('rechaza una receta que viola las restricciones', () => assert.throws(() => leerReceta(base, { ...PREFS, excluir: ['huevos'] }, hay), /restricciones/));
test('rechaza una receta con algo que no está en la despensa', () => assert.throws(() => leerReceta(base, PREFS, { arroz: hay.arroz }), /no tienes \(huevos\)/));
test('del menú de la IA solo quedan los platos que alcanzan con la despensa', () => {
  const b = [1, 2].map(n => ({ f: '2026-01-0' + n, a: { r: 'x' }, c: { r: 'x' } })), o = { recetas: RECETAS, prefs: PREFS, despensa: { arroz: { id: 'arroz', q: 3 }, huevos: hay.huevos } };
  const m = leerMenu({ dias: [{ almuerzo: 'arroz-huevo', cena: 'arroz-huevo' }, { almuerzo: 'inventado', cena: 'arroz-huevo' }] }, b, o);
  assert.equal(m.cambios, 3); assert.deepEqual(m.dias, [{ f: '2026-01-01', a: { r: 'arroz-huevo' } }, { f: '2026-01-02' }]);
});
test('la IA solo conoce lo que hay en casa', () => {
  const t = construir({ tipo: 'receta', prefs: PREFS, tengo: ['arroz', 'huevos'] }).texto; assert.ok(t.includes('arroz (taza)') && t.includes('sal (cdta)') && !t.includes('pollo (lb)'));
  const m = construir({ tipo: 'menu', dias: 7, prefs: PREFS, posibles: ['arroz-huevo'] }).texto; assert.ok(m.includes('arroz-huevo |') && !m.includes('mofongo-pollo |'));
});
test('el servidor solo acepta los dos tipos previstos', () => { assert.throws(() => construir({ tipo: 'otro' })); assert.ok(construir({ tipo: 'menu', dias: 7 }).texto.includes('7 días')); });
test('extrae JSON con texto alrededor', () => assert.deepEqual(extraerJSON('Aquí: {"a":1} listo'), { a: 1 }));
test('la IA solo ve platos de la cocina elegida', () => {
  const t = construir({ tipo: 'menu', dias: 7, prefs: { ...PREFS, paises: ['pr'] } }).texto;
  assert.ok(t.includes('Cocina preferida: Puerto Rico') && t.includes('mofongo-pollo |') && !t.includes('carbonara |'));
});

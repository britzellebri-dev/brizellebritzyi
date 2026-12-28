import test from 'node:test';
import assert from 'node:assert/strict';
import { construir, extraerJSON, leerReceta, leerMenu } from '../public/js/ia-prompts.js';
import { PREFS } from '../public/js/gen.js';
import { RECETAS } from '../public/js/recetas.js';
const base = { nombre: 'Arroz con huevo', descripcion: 'Rápido', minutos: 20, desayuno: false, almuerzo_o_cena: true, pais: 'pr', saludable: false, economica: true, ingredientes: [{ id: 'arroz', cantidad: 2 }, { id: 'huevos', cantidad: 4 }], pasos: ['Cocina el arroz.', 'Fríe los huevos.'], foto: 'no-existe' };
test('receta válida queda lista para usar', () => { const r = leerReceta(base, PREFS); assert.equal(r.mom, 'ac'); assert.ok(r.tags.includes('pr')); assert.ok(RECETAS[r.foto]); assert.ok(r.costo > 0); });
test('no esconde ingredientes desconocidos', () => assert.throws(() => leerReceta({ ...base, ingredientes: [...base.ingredientes, { id: 'nueces-raras', cantidad: 1 }] }, PREFS), /no reconozco/));
test('rechaza una receta que viola las restricciones', () => assert.throws(() => leerReceta(base, { ...PREFS, excluir: ['huevos'] }), /restricciones/));
test('el menú reemplaza elecciones inválidas', () => {
  const v = Object.values(RECETAS), d = v.find(r => r.mom.includes('d')).id, [a, c] = v.filter(r => r.mom.includes('ac')).map(r => r.id);
  const m = leerMenu({ dias: [{ desayuno: 'inventado', almuerzo: a, cena: a }] }, [{ f: '2026-01-01', d: { r: d }, a: { r: c }, c: { r: c } }], PREFS);
  assert.equal(m.cambios, 2); assert.deepEqual(m.dias[0], { f: '2026-01-01', d: { r: d }, a: { r: a }, c: { r: c } });
});
test('el servidor solo acepta los dos tipos previstos', () => { assert.throws(() => construir({ tipo: 'otro' })); assert.ok(construir({ tipo: 'menu', dias: 7 }).texto.includes('7 días')); });
test('extrae JSON con texto alrededor', () => assert.deepEqual(extraerJSON('Aquí: {"a":1} listo'), { a: 1 }));
test('la IA solo ve platos de la cocina elegida', () => {
  const t = construir({ tipo: 'menu', dias: 7, prefs: { ...PREFS, paises: ['pr'] } }).texto;
  assert.ok(t.includes('Cocina preferida: Puerto Rico') && t.includes('mofongo-pollo |') && !t.includes('carbonara |'));
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { RECETAS, } from '../public/js/recetas.js';
import { ING } from '../public/js/ingredientes.js';
const pr = Object.values(RECETAS).filter(r => r.tags.includes('pr'));
test('Puerto Rico tiene variedad saludable y de siempre, en desayuno y en almuerzo o cena', () => {
  for (const m of ['d', 'a']) for (const s of [true, false]) assert.ok(pr.filter(r => r.mom.includes(m) && r.tags.includes('sano') === s).length >= 12, m + s);
});
test('un plato criollo no se hace sin el ingrediente que lleva en el nombre', () => {
  const t = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  for (const r of pr) for (const i of r.omite) if (!ING[i].b && !r.id.startsWith('avena')) assert.ok(!t(r.n).includes(t(ING[i].n).split(' ')[0].replace(/s$/, '')), `${r.id}: ${i}`);
});

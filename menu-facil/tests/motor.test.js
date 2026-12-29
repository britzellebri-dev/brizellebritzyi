import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { RECETAS, preparar } from '../public/js/recetas.js';
import { ING, DIETAS, PAQUETES, SUPUESTOS, SUST, PAISES, paisesDe, registrar, buscaIng } from '../public/js/ingredientes.js';
import { CREDITOS } from '../public/js/creditos.js';
import { generar, alternativas, plan, existencias, imposibles, posibles, preguntas, MODOS, PREFS, num, cant, masDias } from '../public/js/gen.js';

const todo = Object.fromEntries(Object.keys(ING).map(id => [id, { id, q: null }]));
const base = { recetas: RECETAS, inicio: '2026-12-28', despensa: todo, prefs: PREFS, semilla: 7 };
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
// Comprueba el menú por fuera del motor: suma lo que gasta y lo compara con la despensa.
function revisa(m, despensa, prefs = PREFS) {
  const hay = existencias(despensa), queda = { ...hay };
  for (const id of platos(m)) {
    const r = RECETAS[id], p = plan(r, queda, prefs.personas / 4, prefs);
    for (const x of p.partes) {
      assert.ok(!x.falta, `${id} necesita ${x.i}`);
      if (x.sin) assert.ok(r.omite.includes(x.i));
      else assert.ok(x.j in hay || SUPUESTOS.includes(x.j), `${id} usa ${x.j}, que no está en la despensa`);
    }
    for (const i in p.usa) { queda[i] -= p.usa[i]; assert.ok(queda[i] > -1e-6, `${id} se pasa de ${i}`); }
  }
}
const chica = desp('arroz', 'huevos', 'habichuelas', 'pan', 'leche', 'pollo', 'papas', 'platanos', 'ajo', 'cebolla', 'sofrito');
test('sin comprar: con despensas al azar, ningún plato usa algo que no se marcó', () => {
  const ids = Object.keys(ING); let s = 5; const az = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (let k = 0; k < 120; k++) {
    const d = {}; for (const id of ids) if (az() < .15 + k / 200) d[id] = { id, q: az() < .4 ? +(az() * 12).toFixed(2) : null };
    const prefs = { ...PREFS, paises: k % 2 ? ['pr'] : [], personas: 1 + k % 6, dietas: k % 5 ? [] : ['sin-lacteos'] };
    revisa(generar({ ...base, dias: 7, modo: Object.keys(MODOS)[k % 7], despensa: d, prefs, semilla: k }), d, prefs);
  }
});
test('sin comprar: despensa pequeña llena la semana repitiendo', () => {
  const m = generar({ ...base, dias: 7, despensa: chica }); assert.equal(platos(m).length, 21); assert.equal(m.huecos, 0); revisa(m, chica);
  assert.ok(generar({ ...base, dias: 7, despensa: desp('arroz', 'huevos') }).dias.every(d => d.a && d.c && !d.d));
});
test('despensa vacía: no inventa platos', () => { const m = generar({ ...base, dias: 7, despensa: {} }); assert.equal(platos(m).length, 0); assert.equal(m.huecos, 21); });
test('respeta las cantidades anotadas', () => {
  const d = { arroz: { id: 'arroz', q: 4 }, huevos: { id: 'huevos', q: 16 } }, m = generar({ ...base, dias: 7, despensa: d });
  assert.equal(platos(m).length, 2); assert.equal(m.huecos, 19); revisa(m, d);
});
test('sustituye con lo que hay, sin violar una dieta', () => {
  const r = RECETAS['espagueti-pollo'], q = existencias(desp('macarrones', 'pechuga', 'tomate-triturado', 'ajo'));
  const p = plan(r, q, 1); assert.ok(p.ok); assert.equal(p.partes[0].j, 'macarrones');
  assert.ok(!plan(RECETAS['pan-huevo'], existencias(desp('pan', 'huevos', 'aceite')), 1, { ...PREFS, excluir: ['aceite'] }).partes.some(x => x.j === 'aceite'));
  for (const [k, l] of Object.entries(SUST)) for (const [i, f] of l) assert.ok(ING[k] && ING[i] && f > 0, k);
});
test('todos los omisibles y excepciones existen en su receta', () => { for (const r of Object.values(RECETAS)) { assert.ok(r.omite.length < r.ing.length, r.id); assert.ok(r.ing.some(([i]) => !r.omite.includes(i) && !SUPUESTOS.includes(i)), r.id); } });
test('si cambia la despensa, repara solo lo que ya no sale', () => {
  const m = generar({ ...base, dias: 7, despensa: chica }), d = { ...chica }; delete d.pollo;
  const o = { ...base, despensa: d }, malos = imposibles(m, o, base.inicio); assert.ok(malos.length);
  const dias = structuredClone(m.dias); malos.forEach(([n, x]) => delete dias[n][x]);
  const g = generar({ ...o, previos: dias }); revisa(g, d); assert.equal(g.huecos, 0);
  dias.forEach((x, n) => { for (const k of 'dac') if (x[k]) assert.equal(g.dias[n][k].r, x[k].r); });
});
test('no cuenta lo cocinado ni los días pasados', () => {
  const dias = [{ f: '2026-12-27', a: { r: 'lasagna' } }, { f: '2026-12-28', a: { r: 'pizza', ok: 1 }, c: { r: 'arroz-huevo' } }];
  assert.deepEqual(imposibles({ dias }, { ...base, despensa: desp('arroz') }, '2026-12-28'), [[1, 'c']]);
});
test('pregunta por ingredientes que abren más platos', () => {
  const o = { ...base, despensa: desp('arroz') }, l = preguntas(o); assert.ok(l.length && !l.includes('arroz'));
  assert.ok(posibles({ ...o, despensa: { ...o.despensa, ...desp(...l) } }).length > posibles(o).length);
});
test('alternativas: mismo momento, sin el plato actual', () => {
  const m = generar({ ...base, dias: 7 }), alt = alternativas(base, m.dias, 2, 'c');
  assert.ok(alt.length > 20); assert.ok(alt.every(a => a.r.id !== m.dias[2].c.r && a.r.mom.includes('c')));
});
test('variedad: 7 días sin repetir almuerzo ni cena', () => {
  for (let s = 1; s < 15; s++) { const p = generar({ ...base, dias: 7, semilla: s }).dias.flatMap(d => [d.a.r, d.c.r]); assert.equal(new Set(p).size, 14); }
});
const main = m => m.dias.flatMap(d => [d.a.r, d.c.r]);
for (const p of Object.keys(PAISES)) test(`solo ${PAISES[p]}: todos los platos son de ese país`, () => {
  for (const dias of [7, 30]) for (const semilla of [1, 2, 3]) {
    const m = generar({ ...base, dias, semilla, prefs: { ...PREFS, paises: [p] } });
    for (const id of p === 'otros' ? main(m) : platos(m)) assert.ok(paisesDe(RECETAS[id]).includes(p), id);
    if (dias === 7 && p !== 'otros') assert.ok(new Set(main(m)).size >= 10, `${p} ${new Set(main(m)).size}`);
  }
});
test('solo Puerto Rico se cumple en todos los modos', () => {
  for (const modo of Object.keys(MODOS)) for (const id of platos(generar({ ...base, dias: 7, modo, prefs: { ...PREFS, paises: ['pr'], tiempo: 30 } }))) assert.ok(paisesDe(RECETAS[id]).includes('pr'), modo + id);
});
test('mixto: reparte entre los países escogidos y no usa otros', () => {
  const m = generar({ ...base, dias: 7, prefs: { ...PREFS, paises: ['pr', 'mx'] } }), n = p => main(m).filter(i => paisesDe(RECETAS[i]).includes(p)).length;
  assert.equal(n('pr') + n('mx'), 14); assert.ok(n('pr') >= 5 && n('mx') >= 5, `${n('pr')} ${n('mx')}`);
  const t = generar({ ...base, dias: 7, prefs: { ...PREFS, paises: [] } });
  assert.ok(new Set(main(t).flatMap(i => paisesDe(RECETAS[i]))).size >= 6);
});
test('si la dieta deja muy pocos platos del país, completa y avisa', () => {
  const m = generar({ ...base, dias: 7, prefs: { ...PREFS, paises: ['it'], dietas: ['vegano'] } });
  assert.equal(platos(m).length, 21); assert.ok(m.avisos.some(a => a.includes('otros países')));
});
test('cambiar un plato ofrece primero la cocina elegida', () => {
  const o = { ...base, prefs: { ...PREFS, paises: ['mx'] } }, m = generar({ ...o, dias: 7 });
  for (const a of alternativas(o, m.dias, 1, 'c').slice(0, 5)) assert.ok(paisesDe(a.r).includes('mx'), a.r.id);
});
test('cantidades legibles', () => { assert.equal(num(1.5), '1½'); assert.equal(num(.98), '1'); assert.equal(cant(2, 'taza'), '2 tazas'); assert.equal(cant(3, 'ud'), '3'); });

test('reconoce ingredientes como se escriben', () => {
  for (const [t, id] of [['huevo', 'huevos'], ['Habichuelas', 'habichuelas'], ['pollo', 'pollo'], ['LIMÓN', 'limon'], ['Plátano maduro', 'maduros'], ['tomates', 'tomate'], ['aceite', 'aceite']]) assert.equal(buscaIng(t)?.id, id, t);
  assert.equal(buscaIng('apio'), null); assert.equal(buscaIng('  '), null);
});
test('ingrediente propio: sustituye a su equivalente, hereda alérgenos y se puede borrar', () => {
  registrar({ q: { id: 'mio-q', n: 'Queso de cabra', como: 'queso', cat: 'Otros' }, a: { id: 'mio-a', n: 'Apio', u: 'ud' } });
  const r = RECETAS.arepas, q = existencias(desp('masarepa', 'mio-q')); assert.ok(plan(r, q, 1).partes.some(x => x.j === 'mio-q'));
  assert.ok(!plan(r, q, 1, { ...PREFS, dietas: ['sin-lacteos'] }).partes.some(x => x.j === 'mio-q'));
  registrar({}); assert.ok(!ING['mio-q'] && !SUST.queso.some(([i]) => i === 'mio-q'));
});
test('receta propia: solo sale si están sus ingredientes, sin importar el país', () => {
  registrar({ a: { id: 'mio-a', n: 'Apio', u: 'ud' } });
  const mia = preparar({ id: 'mia-1', mia: 1, n: 'Arroz con apio', mom: 'ac', min: 20, tags: ['mx'], ing: [['arroz', 2], ['mio-a', 0], ['ajo', 1]], op: ['ajo'], pasos: [], foto: 'arroz-frito' });
  const o = { ...base, recetas: { ...RECETAS, 'mia-1': mia }, dias: 7, favs: ['mia-1'] };
  assert.ok(!platos(generar({ ...o, despensa: chica })).includes('mia-1'));
  assert.ok(platos(generar({ ...o, despensa: { ...chica, ...desp('mio-a') } })).includes('mia-1'));
  registrar({});
});
test('los platos que gustan salen más y los vetados nunca', () => {
  const cuenta = favs => [1, 2, 3, 4, 5, 6].reduce((t, semilla) => t + platos(generar({ ...base, dias: 7, semilla, favs })).filter(i => ['mofongo-pollo', 'pastelon', 'carne-guisada'].includes(i)).length, 0);
  assert.ok(cuenta(['mofongo-pollo', 'pastelon', 'carne-guisada']) > cuenta([]) + 5, `${cuenta(['mofongo-pollo', 'pastelon', 'carne-guisada'])} ${cuenta([])}`);
  const no = ['arroz-huevo', 'mamposteao']; for (const i of platos(generar({ ...base, dias: 15, despensa: chica, prefs: { ...PREFS, noPlatos: no } }))) assert.ok(!no.includes(i));
});

import { COMP, lleva } from '../public/js/complementos.js';
import { completar, incompletos, otrosLados, faltanA } from '../public/js/gen.js';
test('todos los almuerzos dicen qué partes traen', () => { for (const r of Object.values(RECETAS)) if (r.mom.includes('a')) assert.match(lleva(r), /^[pav]+$/, r.id); });
test('cada almuerzo y cena sale con proteína, acompañante y vegetal o vianda', () => {
  for (const modo of Object.keys(MODOS)) for (const paises of [['pr'], [], ['mx']]) {
    const o = { ...base, modo, dias: 15, semilla: 3, prefs: { ...PREFS, paises } }, g = generar(o);
    for (const d of g.dias) for (const x of 'ac') { const r = RECETAS[d[x].r]; assert.deepEqual(Object.keys(d[x].con).sort(), faltanA(r).sort(), `${modo} ${r.id}`); for (const [p, i] of Object.entries(d[x].con)) assert.ok(COMP[i].t.includes(p)); }
    for (const d of g.dias) if (d.d) assert.equal(d.d.con, undefined);
    assert.equal(incompletos(o, g.dias, base.inicio).length, 0);
  }
});
test('mamposteao se completa con proteína y vianda', () => {
  const dias = [{ f: base.inicio, a: { r: 'mamposteao' } }], o = { ...base, despensa: desp('arroz', 'habichuelas', 'sofrito', 'chuletas', 'platanos') };
  assert.equal(completar(o, dias, base.inicio).length, 0); assert.deepEqual(dias[0].a.con, { p: 'c-chuletas', v: 'c-tostones' });
});
test('los complementos respetan cantidades, dietas y lo que hay', () => {
  const d2 = { ...desp('arroz', 'habichuelas', 'sofrito', 'chuletas', 'platanos') }; d2.chuletas.q = 1.5;
  const dias = [0, 1].map(n => ({ f: masDias(base.inicio, n), a: { r: 'mamposteao' } })), f = completar({ ...base, despensa: d2 }, dias, base.inicio);
  assert.deepEqual(f, [{ n: 1, x: 'a', partes: ['p'] }]); assert.equal(dias[1].a.con.p, undefined);
  const prefs = { ...PREFS, paises: [], dietas: ['vegano'] }, g = generar({ ...base, dias: 7, prefs });
  for (const d of g.dias) for (const x of 'ac') for (const i of Object.values(d[x]?.con || {})) assert.ok(![...'cfmhla'].some(m => COMP[i].marcas.includes(m)), i);
});
test('cambiar un complemento ofrece solo los de esa parte que salen', () => {
  const o = { ...base, dias: 3 }, g = generar({ ...o, previos: [{ f: base.inicio, a: { r: 'mamposteao' } }] }), l = otrosLados(o, g.dias, 0, 'a', 'v', base.inicio);
  assert.ok(l.length > 3 && l.every(x => x.r.t.includes('v') && x.r.id !== g.dias[0].a.con.v));
});
test('un complemento no se hace con otro ingrediente que no sea el de su nombre', () => {
  const dias = [{ f: base.inicio, a: { r: 'mamposteao' } }]; completar({ ...base, despensa: desp('arroz', 'habichuelas', 'sofrito', 'yuca', 'queso-lonjas') }, dias, base.inicio);
  assert.deepEqual(dias[0].a.con, { v: 'c-yuca-hervida' });
});

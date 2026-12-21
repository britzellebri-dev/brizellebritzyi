// node regala-algo/tests/exchange.test.mjs
import assert from 'node:assert/strict';
import { assignRound, validAssignment } from '../js/exchange.js';
import { detectLanguage } from '../js/langdetect.js';

// Menos del mínimo: nadie recibe, todos pasan a la siguiente ronda
assert.equal(assignRound(['a', 'b'], { min: 3 }).status, 'carried');
assert.equal(assignRound([], { min: 3 }).status, 'carried');

// Muchas rondas aleatorias: reglas siempre cumplidas
for (let n = 3; n <= 60; n++) {
  const ids = Array.from({ length: n }, (_, i) => 'u' + i);
  for (let k = 0; k < 30; k++) {
    const r = assignRound(ids, { min: 3 });
    assert.equal(r.status, 'assigned');
    assert.ok(validAssignment(ids, r.pairs), 'asignación inválida');
    const set = new Set(r.pairs.map(p => `${p.giver}>${p.recipient}`));
    for (const p of r.pairs) assert.ok(!set.has(`${p.recipient}>${p.giver}`), 'intercambio mutuo');
  }
}
// Evita repetir parejas de rondas anteriores cuando es posible
const ids = ['a', 'b', 'c', 'd', 'e'];
const first = assignRound(ids);
const prev = new Set(first.pairs.map(p => `${p.giver}>${p.recipient}`));
const second = assignRound(ids, { previous: prev });
assert.equal(second.pairs.filter(p => prev.has(`${p.giver}>${p.recipient}`)).length, 0);
// Duplicados en la entrada no generan dos regalos para la misma persona
assert.ok(validAssignment(['a', 'b', 'c'], assignRound(['a', 'b', 'c', 'a']).pairs));

// Idiomas
const L = {
  es: 'Cuando era niña mi abuela me contaba historias del mar y de su pueblo.',
  en: 'When I was a child my grandmother told me stories about the sea and her village.',
  pt: 'Quando eu era criança a minha avó contava histórias do mar e da sua aldeia.',
  fr: 'Quand j’étais petite, ma grand-mère me racontait des histoires de la mer et de son village.',
  it: 'Quando ero bambina mia nonna mi raccontava storie del mare e del suo paese.',
  de: 'Als ich ein Kind war, hat mir meine Großmutter Geschichten über das Meer erzählt.',
  ja: '子どもの頃、祖母は海と村の話をしてくれました。',
  zh: '小时候，我的奶奶给我讲大海和她村子的故事。',
};
for (const [k, v] of Object.entries(L)) assert.equal(detectLanguage(v), k, `detección ${k}`);
assert.equal(detectLanguage('ok'), null);
console.log('ok: exchange + langdetect');

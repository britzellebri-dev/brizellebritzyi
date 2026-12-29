import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
globalThis.window = {}; const { telefono, bonito, activa } = await import('../public/js/cuenta.js'), { SUPABASE } = await import('../public/js/config.js');
test('teléfono: acepta 10 números con código de área y nada más', () => {
  for (const t of ['787 555 1234', '(787) 555-1234', '+1 787-555-1234', '17875551234']) assert.equal(telefono(t), '+17875551234');
  for (const t of ['', '555 1234', '087 555 1234', '+34 612 345 678', '78755512345']) assert.equal(telefono(t), null, t);
  assert.equal(bonito('17875551234'), '(787) 555-1234');
});
test('la clave publicada nunca es la secreta', () => { assert.ok(!/^sb_secret_/.test(SUPABASE.clave)); if (!SUPABASE.url) assert.equal(activa, false); });
test('la base de datos acepta justo lo que la app guarda', () => {
  const sql = readFileSync(new URL('../supabase/instalar.sql', import.meta.url), 'utf8'), est = readFileSync(new URL('../public/js/estado.js', import.meta.url), 'utf8');
  const claves = [...est.match(/const VACIO = \(\) => \(\{(.*)\}\);/)[1].matchAll(/(\w+): /g)].map(x => x[1]).filter(k => k !== 'fotos').sort();
  assert.deepEqual([...sql.match(/clave in \(([^)]*)\)/)[1].matchAll(/'(\w+)'/g)].map(x => x[1]).sort(), claves);
});

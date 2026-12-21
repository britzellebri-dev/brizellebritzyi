// Algoritmo de asignación de una ronda.
// La misma lógica está en SQL (supabase/schema.sql → close_round) para el servidor.
//
// Reglas:
//  - Solo participan quienes tienen un regalo aprobado en la ronda (regalar antes de recibir).
//  - Nadie recibe su propio regalo.
//  - Cada regalo va a una sola persona y cada persona recibe uno solo (sin duplicados).
//  - Se forma un único ciclo aleatorio A→B→C→…→A, así que con 3 o más
//    participantes tampoco hay intercambios mutuos (A↔B).
//  - Se intenta evitar repetir parejas de rondas anteriores.
//  - Si hay menos de `min` participantes no se asigna nada: todos pasan a la siguiente ronda.

export function shuffle(arr, rand = Math.random) {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/**
 * @param {string[]} participants ids de quienes regalan (uno por persona)
 * @param {{min?:number, previous?:Set<string>, rand?:()=>number, tries?:number}} opts
 *        previous: parejas ya usadas, como 'giver>recipient'
 * @returns {{status:'assigned', pairs:{giver:string,recipient:string}[]} | {status:'carried', reason:string}}
 */
export function assignRound(participants, opts = {}) {
  const { min = 3, previous = new Set(), rand = Math.random, tries = 200 } = opts;
  const ids = [...new Set(participants)];
  if (ids.length < Math.max(2, min)) return { status: 'carried', reason: 'not_enough_participants' };

  let best = null, bestRepeats = Infinity;
  for (let k = 0; k < tries; k++) {
    const order = shuffle(ids, rand);
    const pairs = order.map((giver, i) => ({ giver, recipient: order[(i + 1) % order.length] }));
    const repeats = pairs.filter(p => previous.has(`${p.giver}>${p.recipient}`)).length;
    if (repeats < bestRepeats) { best = pairs; bestRepeats = repeats; }
    if (repeats === 0) break;
  }
  return { status: 'assigned', pairs: best };
}

/** Comprueba que una asignación cumple las reglas (se usa en tests y en el modo demo). */
export function validAssignment(participants, pairs) {
  const ids = new Set(participants);
  const givers = new Set(), recipients = new Set();
  for (const { giver, recipient } of pairs) {
    if (giver === recipient) return false;
    if (!ids.has(giver) || !ids.has(recipient)) return false;
    if (givers.has(giver) || recipients.has(recipient)) return false;
    givers.add(giver); recipients.add(recipient);
  }
  return givers.size === ids.size && recipients.size === ids.size;
}

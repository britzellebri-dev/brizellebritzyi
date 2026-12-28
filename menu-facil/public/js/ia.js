// Conexión con la IA. Dos vías reales: Claude dentro de claude.ai, o la función /api/ia con tu clave.
// Si ninguna responde, `estado().via` queda en null y la app usa el motor local.
import { construir, extraerJSON } from './ia-prompts.js';
let via = null, muestra = null, listo = false;
export const estado = () => ({ via, listo });

export async function detectar() {
  if (window.claude?.use) {
    try { muestra = await window.claude.use('sample'); if (muestra) via = 'claude'; } catch { /* sin IA en esta vista */ }
  } else {
    try {
      const r = await fetch('api/ia', { signal: AbortSignal.timeout(5000) });
      if (r.ok && (await r.json()).activa === true) via = 'servidor';
    } catch { /* sin servidor */ }
  }
  listo = true; return via;
}

export async function pedir(datos) {
  if (via === 'claude') {
    const { sistema, texto, esquema } = construir(datos);
    try {
      const r = await muestra(`${sistema}\n\n${texto}\n\nResponde solo con un objeto JSON válido, sin texto adicional, con este esquema:\n${JSON.stringify(esquema)}`);
      if (r.truncated) throw Error('La respuesta llegó cortada. Prueba otra vez.');
      return extraerJSON(r.text);
    } catch (e) {
      if (e.code === 'not_granted') throw Error('No diste permiso para usar la IA. El motor local sigue disponible.');
      if (e.code === 'rate_limited') throw Error('La IA llegó a su límite por ahora. Prueba más tarde.');
      throw e instanceof SyntaxError ? Error('La IA respondió en un formato que no pude leer. Prueba otra vez.') : Error(e.message || 'La IA no respondió.');
    }
  }
  if (via === 'servidor') {
    const r = await fetch('api/ia', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(datos), signal: AbortSignal.timeout(60000) })
      .catch(() => { throw Error('No pude conectar con la IA.'); });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw Error(j.error || 'La IA no respondió.');
    return j.datos;
  }
  throw Error('La IA no está configurada.');
}

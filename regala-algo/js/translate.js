// Traducción. Solo traduce si hay un servicio conectado (CONFIG.TRANSLATE_URL).
// Sin servicio devuelve null y la interfaz muestra el original: nunca se simula una traducción.
import { CONFIG } from './config.js';

export const translationAvailable = () => !!CONFIG.TRANSLATE_URL;
const cache = new Map();

/** @returns {Promise<{texts:string[], detected?:string}|null>} */
export async function translate(texts, target, giftId) {
  if (!translationAvailable()) return null;
  const key = `${giftId}:${target}`;
  if (cache.has(key)) return cache.get(key);
  const headers = { 'Content-Type': 'application/json' };
  if (CONFIG.SUPABASE_ANON_KEY) headers.apikey = CONFIG.SUPABASE_ANON_KEY;
  // Con Supabase, la función verifica la sesión del usuario (JWT).
  try {
    const raw = Object.keys(localStorage).find(k => /^sb-.*-auth-token$/.test(k));
    const tok = raw && JSON.parse(localStorage.getItem(raw))?.access_token;
    if (tok) headers.Authorization = `Bearer ${tok}`;
  } catch {}
  const r = await fetch(CONFIG.TRANSLATE_URL, { method: 'POST', headers, body: JSON.stringify({ texts, target, gift_id: giftId }) });
  if (!r.ok) throw new Error('translate');
  const out = await r.json();
  cache.set(key, out);
  return out;
}

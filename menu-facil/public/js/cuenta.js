// Cuentas con número de teléfono y código por mensaje (Supabase Auth). La sesión se queda en este dispositivo.
import { SUPABASE } from './config.js';
const K = 'menufacil:sesion', base = SUPABASE.url.replace(/\/+$/, '');
export const activa = !!(base && SUPABASE.clave) && !window.claude;
export const sesion = () => { if (!activa) return null; try { return JSON.parse(localStorage.getItem(K)); } catch { return null; } };
const poner = j => localStorage.setItem(K, JSON.stringify({ a: j.access_token, r: j.refresh_token, vence: Date.now() + (j.expires_in || 3600) * 1000, id: j.user.id, tel: j.user.phone }));
export const olvidar = () => localStorage.removeItem(K);

// Solo números de Puerto Rico, Estados Unidos y República Dominicana (+1). Evita mensajes caros a otros países.
export function telefono(t) {
  const d = t.replace(/\D/g, '').replace(/^1(?=\d{10}$)/, '');
  return /^[2-9]\d{2}[2-9]\d{6}$/.test(d) ? '+1' + d : null;
}
export const bonito = t => String(t || '').replace(/\D/g, '').replace(/^1?(\d{3})(\d{3})(\d{4})$/, '($1) $2-$3');

async function api(ruta, cuerpo, { token, metodo = 'POST', extra } = {}) {
  let r; try {
    r = await fetch(base + ruta, { method: metodo, headers: { apikey: SUPABASE.clave, 'content-type': 'application/json', ...(token && { authorization: 'Bearer ' + token }), ...extra }, body: cuerpo && JSON.stringify(cuerpo), signal: AbortSignal.timeout(20000) });
  } catch { throw Object.assign(Error('No hay conexión. Revisa tu internet y prueba otra vez.'), { red: 1 }); }
  const t = await r.text(); let j = null; try { j = t && JSON.parse(t); } catch { /* respuesta sin JSON */ }
  if (!r.ok) throw Object.assign(Error(r.status === 429 ? 'Pediste demasiados códigos. Espera un momento y prueba otra vez.' : 'No se pudo completar. Prueba otra vez en un rato.'), { estado: r.status });
  return j;
}
export const pedirCodigo = tel => api('/auth/v1/otp', { phone: tel, create_user: true });
export async function entrar(tel, codigo) {
  try { const j = await api('/auth/v1/verify', { type: 'sms', phone: tel, token: codigo }); poner(j); return j.user.id; }
  catch (e) { if ([400, 401, 403, 422].includes(e.estado)) e.message = 'Ese código no es correcto o ya venció.'; throw e; }
}
let renovando = null;
async function token() {
  const s = sesion(); if (!s) throw Error('sin sesión');
  if (s.vence - Date.now() > 60000) return s.a;
  return renovando ||= api('/auth/v1/token?grant_type=refresh_token', { refresh_token: s.r }).then(j => { poner(j); return j.access_token; }, e => {
    // Otra pestaña pudo haberla renovado ya.
    const n = sesion(); if (n && n.r !== s.r) return n.a;
    if ([400, 401, 403].includes(e.estado)) { olvidar(); dispatchEvent(new Event('sesion-vencida')); }
    throw e;
  }).finally(() => { renovando = null; });
}
// Misma forma que la nube de claude.ai: doc(k).get() y doc(k).set().
export function coleccion() {
  let todo;
  const leer = () => todo ||= token().then(t => api('/rest/v1/datos?select=clave,t,v', null, { token: t, metodo: 'GET' }));
  return { doc: k => ({
    get: async () => { const x = (await leer()).find(d => d.clave === k); return { exists: !!x, data: () => x }; },
    set: async ({ t, v }) => api('/rest/v1/datos?on_conflict=usuario,clave', { usuario: sesion().id, clave: k, t, v }, { token: await token(), extra: { prefer: 'resolution=merge-duplicates,return=minimal' } }),
  }) };
}
export async function salir() { try { await api('/auth/v1/logout?scope=local', null, { token: await token() }); } catch { /* sin conexión: se cierra aquí igual */ } olvidar(); }
export async function eliminar() { await api('/rest/v1/rpc/borrar_cuenta', {}, { token: await token() }); olvidar(); }

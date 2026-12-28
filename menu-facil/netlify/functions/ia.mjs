// GET  /api/ia  -> { activa } según haya clave configurada
// POST /api/ia  -> { datos } receta o menú generado con la API de Claude
import Anthropic from '@anthropic-ai/sdk';
import { construir } from '../../public/js/ia-prompts.js';

const json = (o, status = 200) => Response.json(o, { status, headers: { 'cache-control': 'no-store' } });

export default async function ia(req) {
  const clave = process.env.ANTHROPIC_API_KEY;
  if (req.method === 'GET') return json({ activa: Boolean(clave) });
  if (req.method !== 'POST') return json({ error: 'Método no permitido.' }, 405);
  if (!clave) return json({ error: 'La IA no está configurada en el servidor.' }, 503);
  const origen = req.headers.get('origin');
  if (origen && new URL(origen).host !== new URL(req.url).host) return json({ error: 'Origen no permitido.' }, 403);

  let p;
  try {
    const cuerpo = await req.text();
    if (cuerpo.length > 20000) return json({ error: 'Petición demasiado grande.' }, 413);
    p = construir(JSON.parse(cuerpo));
  } catch { return json({ error: 'Petición no válida.' }, 400); }

  try {
    const client = new Anthropic({ apiKey: clave, timeout: 55_000, maxRetries: 0 });
    const r = await client.beta.messages.create({
      model: process.env.ANTHROPIC_MODEL || 'claude-opus-5-6',
      max_tokens: 16000,
      betas: ['server-side-fallback-2026-07-01'],
      fallbacks: 'default',
      system: p.sistema,
      messages: [{ role: 'user', content: p.texto }],
      output_config: { effort: 'low', format: { type: 'json_schema', schema: p.esquema } },
    });
    if (r.stop_reason !== 'end_turn') return json({ error: 'La IA no pudo completar la petición. Prueba otra vez.' }, 502);
    return json({ datos: JSON.parse(r.content.filter(b => b.type === 'text').map(b => b.text).join('')) });
  } catch (e) {
    console.error('ia:', e?.status, e?.message);
    if (e instanceof Anthropic.AuthenticationError) return json({ error: 'La clave de la IA no es válida.' }, 502);
    if (e instanceof Anthropic.RateLimitError) return json({ error: 'La IA está ocupada. Prueba en un minuto.' }, 429);
    if (e instanceof Anthropic.APIConnectionError) return json({ error: 'La IA tardó demasiado. Prueba otra vez.' }, 504);
    return json({ error: 'La IA no respondió. Prueba otra vez.' }, 502);
  }
}

export const config = { path: '/api/ia', rateLimit: { windowLimit: 10, windowSize: 60, aggregateBy: ['ip', 'domain'] } };

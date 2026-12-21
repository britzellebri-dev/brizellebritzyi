// Edge Function de traducción (Supabase + DeepL). No probada todavía: ver README.
// Desplegar:  supabase functions deploy translate
// Secreto:    supabase secrets set DEEPL_API_KEY=...   (clave de https://www.deepl.com/pro-api)
// La función exige un usuario con sesión (JWT de Supabase, verificado por defecto).
// Devuelve { texts: string[], detected: string }. El original nunca se modifica en la base de datos.

const TARGET: Record<string, string> = { es: 'ES', en: 'EN-GB', pt: 'PT-PT', fr: 'FR', it: 'IT', de: 'DE', ja: 'JA', zh: 'ZH' };
const cors = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, apikey, content-type',
};

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  try {
    const { texts, target } = await req.json();
    if (!Array.isArray(texts) || !texts.length || texts.length > 6 || !TARGET[target]) {
      return new Response(JSON.stringify({ error: 'bad_request' }), { status: 400, headers: cors });
    }
    const key = Deno.env.get('DEEPL_API_KEY');
    if (!key) return new Response(JSON.stringify({ error: 'not_configured' }), { status: 501, headers: cors });
    const host = key.endsWith(':fx') ? 'api-free.deepl.com' : 'api.deepl.com';
    const r = await fetch(`https://${host}/v2/translate`, {
      method: 'POST',
      headers: { Authorization: `DeepL-Auth-Key ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: texts.map((t: string) => String(t).slice(0, 5000)), target_lang: TARGET[target] }),
    });
    if (!r.ok) return new Response(JSON.stringify({ error: 'upstream', status: r.status }), { status: 502, headers: cors });
    const data = await r.json();
    return new Response(JSON.stringify({
      texts: data.translations.map((t: { text: string }) => t.text),
      detected: (data.translations[0]?.detected_source_language || '').toLowerCase(),
    }), { headers: { ...cors, 'Content-Type': 'application/json' } });
  } catch (_e) {
    return new Response(JSON.stringify({ error: 'server' }), { status: 500, headers: cors });
  }
});

// Configuración de REGALA ALGO ESTA NAVIDAD
//
// Sin SUPABASE_URL la web funciona en «modo demo»: todo se guarda solo en este
// navegador (localStorage + IndexedDB). Sirve para probar el recorrido completo,
// pero no hay intercambio real con otras personas ni contador real.
// Para ponerla en marcha de verdad, sigue el README (supabase/schema.sql).
export const CONFIG = {
  SUPABASE_URL: '',        // p. ej. 'https://abcd1234.supabase.co'
  SUPABASE_ANON_KEY: '',   // clave «anon public» del proyecto

  // Traducción: URL de la Edge Function `translate` (supabase/functions/translate).
  // Vacío = no hay traducción automática; se muestra siempre el original.
  TRANSLATE_URL: '',       // p. ej. 'https://abcd1234.supabase.co/functions/v1/translate'

  // Ronda de lanzamiento. Con Supabase, las rondas reales vienen de la tabla `rounds`;
  // esto solo se usa en modo demo.
  DEMO_ROUND: {
    id: 'navidad-2026',
    name: 'Navidad 2026',
    closes_at: '2026-12-24T20:00:00Z',
    min_participants: 3,
  },

  // Límites de archivos (se aplican también en el bucket de Storage).
  LIMITS: {
    photos: 4,
    photoMB: 8,          // cada foto se reduce en el navegador a ~1600 px antes de subirla
    videoSeconds: 60,
    videoMB: 60,
    audioSeconds: 180,
    audioMB: 15,
    titleChars: 80,
    descChars: 280,
    bodyChars: 4000,
  },
};

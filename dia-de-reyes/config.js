// Configuración del buzón de Reyes · Tambor Media
// Sin SUPABASE_URL la página funciona en «modo demo»: los regalos se guardan
// solo en este navegador. Para compartir de verdad por WhatsApp, crea un
// proyecto gratuito en Supabase, ejecuta supabase.sql y rellena estas dos líneas.
window.REYES_CONFIG = {
  SUPABASE_URL: '',        // p. ej. 'https://abcd1234.supabase.co'
  SUPABASE_ANON_KEY: '',   // la clave «anon public» del proyecto

  // Momento en que se pueden abrir los regalos (hora peninsular española).
  // Si lo cambias, cambia también fecha_apertura() en supabase.sql.
  APERTURA: '2027-01-06T00:00:00+01:00',
};

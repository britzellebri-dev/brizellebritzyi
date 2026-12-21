// Capa de datos. La interfaz es la misma en modo demo y con Supabase:
//   session, signUp, signIn, signOut, updateProfile, deleteAccount,
//   currentRound, myGift, submitGift, received, thank, toggleSave, report, stats
// En modo demo, además: demoSimulate, demoReset.
import { CONFIG } from './config.js';
import { assignRound, validAssignment } from './exchange.js';
import { detectLanguage } from './langdetect.js';

export const MODE = CONFIG.SUPABASE_URL ? 'supabase' : 'demo';
export const api = MODE === 'supabase' ? await supabaseApi() : demoApi();

/* =====================================================================
 * MODO DEMO — localStorage para datos, IndexedDB para archivos.
 * Nada sale de este navegador.
 * ===================================================================*/
function demoApi() {
  const KEY = 'ra-demo-v1';
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || null; } catch { return null; } };
  const fresh = () => ({ users: {}, sessionId: null, gifts: {}, exchanges: [], reports: [] });
  let db = load() || fresh();
  const save = () => localStorage.setItem(KEY, JSON.stringify(db));
  const id = () => crypto.randomUUID();
  const me = () => db.sessionId && db.users[db.sessionId];
  const round = CONFIG.DEMO_ROUND;

  // IndexedDB mínimo para fotos, video y audio
  const idb = new Promise((res, rej) => {
    const r = indexedDB.open('ra-demo-media', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('m');
    r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error);
  });
  const tx = async (mode, fn) => { const d = await idb; return new Promise((res, rej) => {
    const t = d.transaction('m', mode); const out = fn(t.objectStore('m'));
    t.oncomplete = () => res(out && out.result); t.onerror = () => rej(t.error);
  }); };
  const putBlob = (k, b) => tx('readwrite', s => s.put(b, k));
  const getBlob = (k) => tx('readonly', s => s.get(k));
  const urls = new Map();
  async function withUrls(media = []) {
    return Promise.all(media.map(async m => {
      if (m.url) return m;
      if (!urls.has(m.key)) { const b = await getBlob(m.key); if (b) urls.set(m.key, URL.createObjectURL(b)); }
      return { ...m, url: urls.get(m.key) };
    }));
  }
  async function hash(pw) {
    const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('ra-demo:' + pw));
    return Array.from(new Uint8Array(d), b => b.toString(16).padStart(2, '0')).join('');
  }
  const publicUser = (u) => u && ({ id: u.id, name: u.name, email: u.email, country: u.country, lang: u.lang, show_country: u.show_country });
  const myGiftRaw = () => { const u = me(); return u && Object.values(db.gifts).find(g => g.author === u.id && !g.example); };

  return {
    mode: 'demo',
    async session() { return publicUser(me()); },
    async signUp({ name, email, password, country, lang, adult }) {
      if (!adult) throw new Error('adult');
      email = email.trim().toLowerCase();
      if (Object.values(db.users).some(u => u.email === email)) throw new Error('exists');
      const u = { id: id(), name: name.trim(), email, pw: await hash(password), country, lang, show_country: true, adult: true, accepted_at: new Date().toISOString() };
      db.users[u.id] = u; db.sessionId = u.id; save();
      return { user: publicUser(u) };
    },
    async signIn(email, password) {
      email = email.trim().toLowerCase();
      const u = Object.values(db.users).find(x => x.email === email && !x.example);
      if (!u || u.pw !== await hash(password)) throw new Error('login');
      db.sessionId = u.id; save(); return publicUser(u);
    },
    async signOut() { db.sessionId = null; save(); },
    async updateProfile(patch) {
      const u = me(); if (!u) throw new Error('auth');
      for (const k of ['name', 'country', 'lang', 'show_country']) if (k in patch) u[k] = patch[k];
      save(); return publicUser(u);
    },
    async deleteAccount() { await this.demoReset(); },

    async currentRound() {
      const n = Object.values(db.gifts).filter(g => g.round_id === round.id && ['approved', 'matched'].includes(g.status)).length;
      const closed = db.exchanges.some(e => e.round_id === round.id);
      return { ...round, status: closed ? 'closed' : 'open', participants: n };
    },
    async myGift() {
      const g = myGiftRaw(); if (!g) return null;
      const thanks = db.exchanges.filter(e => e.gift_id === g.id && e.thanked_at).length;
      return { ...g, media: await withUrls(g.media), thanks_count: thanks };
    },
    async submitGift(d) {
      const u = me(); if (!u) throw new Error('auth');
      if (myGiftRaw()) throw new Error('already');
      const gid = id(), media = [];
      for (const [i, f] of (d.photos || []).entries()) { const k = `${gid}/photo-${i}`; await putBlob(k, f); media.push({ kind: 'photo', key: k, type: f.type }); }
      if (d.video) { const k = `${gid}/video`; await putBlob(k, d.video); media.push({ kind: 'video', key: k, type: d.video.type }); }
      if (d.audio) { const k = `${gid}/audio`; await putBlob(k, d.audio); media.push({ kind: 'audio', key: k, type: d.audio.type }); }
      db.gifts[gid] = {
        id: gid, author: u.id, round_id: round.id, category: d.category, title: d.title, description: d.description,
        body: d.body, note: d.note, show_country: d.show_country, lang: detectLanguage([d.title, d.description, d.body, d.note].join(' ')),
        // Sin equipo de moderación en la demo: el regalo entra directo en la ronda.
        status: 'approved', created_at: new Date().toISOString(), media,
      };
      save(); return this.myGift();
    },
    async received() {
      const u = me(); if (!u) return [];
      const list = db.exchanges.filter(e => e.recipient === u.id && !e.hidden);
      return Promise.all(list.map(async e => {
        const g = db.gifts[e.gift_id], a = db.users[g.author];
        return {
          exchange_id: e.id, round_id: e.round_id, gift_id: g.id, category: g.category, title: g.title, description: g.description,
          body: g.body, note: g.note, lang: g.lang, media: await withUrls(g.media),
          from_name: a.name, from_country: g.show_country ? a.country : null,
          opened: !!e.opened_at, saved: !!e.saved, thanked: !!e.thanked_at, example: !!g.example,
        };
      }));
    },
    async markOpened(exId) { const e = db.exchanges.find(x => x.id === exId); if (e && !e.opened_at) { e.opened_at = new Date().toISOString(); save(); } },
    async thank(exId, message) { const e = db.exchanges.find(x => x.id === exId); if (e) { e.thanked_at = new Date().toISOString(); e.thank_message = message || null; save(); } },
    async toggleSave(exId) { const e = db.exchanges.find(x => x.id === exId); if (e) { e.saved = !e.saved; save(); return e.saved; } },
    async report(giftId, reason, details) {
      const u = me(); db.reports.push({ id: id(), gift_id: giftId, reporter: u && u.id, reason, details, created_at: new Date().toISOString() });
      db.exchanges.filter(e => e.gift_id === giftId && u && e.recipient === u.id).forEach(e => e.hidden = true);
      save();
    },
    // En demo no hay datos reales que contar: la portada lo dice en lugar de inventar un número.
    async stats() { return null; },

    // ---- Solo demo ----
    async demoSimulate() {
      const u = me(); const mine = myGiftRaw();
      if (!u || !mine) throw new Error('need_gift');
      if (db.exchanges.some(e => e.round_id === round.id)) return { status: 'already' };
      for (const ex of EXAMPLES) {
        if (db.users[ex.user.id]) continue;
        db.users[ex.user.id] = { ...ex.user, example: true };
        db.gifts[ex.gift.id] = { ...ex.gift, author: ex.user.id, round_id: round.id, status: 'approved', example: true, media: [], lang: detectLanguage(ex.gift.body), created_at: new Date().toISOString() };
      }
      const pool = Object.values(db.gifts).filter(g => g.round_id === round.id && g.status === 'approved');
      const giftByAuthor = Object.fromEntries(pool.map(g => [g.author, g]));
      const result = assignRound(Object.keys(giftByAuthor), { min: round.min_participants });
      if (result.status !== 'assigned') { mine.status = 'carried'; save(); return result; }
      if (!validAssignment(Object.keys(giftByAuthor), result.pairs)) throw new Error('assignment');
      for (const p of result.pairs) {
        const g = giftByAuthor[p.giver];
        db.exchanges.push({ id: id(), round_id: round.id, gift_id: g.id, recipient: p.recipient, created_at: new Date().toISOString() });
        g.status = 'matched';
      }
      save(); return result;
    },
    async demoReset() {
      localStorage.removeItem(KEY); db = fresh();
      const d = await idb; d.close(); indexedDB.deleteDatabase('ra-demo-media');
    },
  };
}

// Participantes de EJEMPLO para la demo. La interfaz los marca siempre como ejemplo.
const EXAMPLES = [
  { user: { id: 'ex-lis', name: 'Marta', country: 'PT', lang: 'pt', show_country: true },
    gift: { id: 'ex-g-lis', category: 'recipe', show_country: true, title: 'O arroz-doce da minha avó',
      description: 'A receita que a minha avó fazia em todos os Natais, escrita como ela a dizia.',
      body: 'Ferve um litro de leite com a casca de um limão e um pau de canela. Junta uma chávena de arroz e deixa cozinhar devagar, sempre a mexer, enquanto conversas com quem está na cozinha. No fim, açúcar a gosto e duas gemas. A minha avó dizia que o segredo não era a receita: era nunca cozinhar sozinha. Espero que um dia o faças com alguém de quem gostas.',
      note: 'Feliz Natal, de Lisboa.' } },
  { user: { id: 'ex-osa', name: 'Haruto', country: 'JP', lang: 'ja', show_country: true },
    gift: { id: 'ex-g-osa', category: 'childhood', show_country: true, title: '冬の朝の駅',
      description: '子どもの頃、父と一緒に始発電車を待った朝のこと。',
      body: '冬の朝、まだ暗いうちに父と駅のホームに立っていました。自動販売機で温かいココアを買ってくれて、二人で白い息を見ながら電車を待ちました。何を話したかは覚えていません。でも、あの温かさは今でも覚えています。大切なのは言葉ではなく、隣に誰かがいることだと思います。',
      note: '大阪より、よいお年を。' } },
  { user: { id: 'ex-dak', name: 'Awa', country: 'SN', lang: 'fr', show_country: false },
    gift: { id: 'ex-g-dak', category: 'hope', show_country: false, title: 'Ce que la mer m’a appris',
      description: 'Une petite leçon que je garde depuis des années.',
      body: 'Quand j’étais triste, ma mère m’emmenait voir la mer. Elle disait : regarde, les vagues reviennent toujours. Les mauvais jours aussi passent, et les bons reviennent. Je ne sais pas qui tu es, mais je te souhaite des vagues douces cette année.',
      note: 'Avec tendresse.' } },
];

/* =====================================================================
 * SUPABASE — Auth, Postgres (RLS + funciones), Storage.
 * Requiere haber ejecutado supabase/schema.sql. Ver README.
 * ===================================================================*/
async function supabaseApi() {
  const { createClient } = await import('https://esm.sh/@supabase/supabase-js@2');
  const sb = createClient(CONFIG.SUPABASE_URL, CONFIG.SUPABASE_ANON_KEY);
  const ok = ({ data, error }) => { if (error) throw mapErr(error); return data; };
  const mapErr = (e) => {
    const m = (e.message || '').toLowerCase();
    if (m.includes('already registered')) return new Error('exists');
    if (m.includes('invalid login')) return new Error('login');
    if (m.includes('fetch')) return new Error('network');
    return new Error(e.message || 'generic');
  };
  const uid = async () => (await sb.auth.getUser()).data.user?.id;
  const signed = async (media = []) => Promise.all(media.map(async m => {
    const { data } = await sb.storage.from('gifts').createSignedUrl(m.path, 3600);
    return { ...m, url: data?.signedUrl };
  }));
  const ext = (b) => (b.type.split('/')[1] || 'bin').split(';')[0];

  return {
    mode: 'supabase',
    async session() {
      const id = await uid(); if (!id) return null;
      const p = ok(await sb.from('profiles').select('id, display_name, country, lang, show_country').eq('id', id).maybeSingle());
      const { data: { user } } = await sb.auth.getUser();
      return p && { id, name: p.display_name, email: user.email, country: p.country, lang: p.lang, show_country: p.show_country };
    },
    async signUp({ name, email, password, country, lang, adult }) {
      // El perfil lo crea el trigger handle_new_user con estos metadatos.
      const data = ok(await sb.auth.signUp({ email, password, options: { data: { display_name: name, country, lang, is_adult: adult, accepted_terms: true } } }));
      if (!data.session) return { needsConfirm: true };
      return { user: await this.session() };
    },
    async signIn(email, password) { ok(await sb.auth.signInWithPassword({ email, password })); return this.session(); },
    async signOut() { await sb.auth.signOut(); },
    async updateProfile(patch) {
      const row = {}; if ('name' in patch) row.display_name = patch.name;
      for (const k of ['country', 'lang', 'show_country']) if (k in patch) row[k] = patch[k];
      ok(await sb.from('profiles').update(row).eq('id', await uid())); return this.session();
    },
    async deleteAccount() { ok(await sb.rpc('delete_my_account')); await sb.auth.signOut(); },

    async currentRound() { return ok(await sb.rpc('current_round')); },
    async myGift() {
      const g = ok(await sb.rpc('my_gift')); if (!g) return null;
      return { ...g, media: await signed(g.media) };
    },
    async submitGift(d) {
      const round = await this.currentRound(); if (!round) throw new Error('no_round');
      const lang = detectLanguage([d.title, d.description, d.body, d.note].join(' '));
      const gift = ok(await sb.from('gifts').insert({
        round_id: round.id, category: d.category, title: d.title, description: d.description || null,
        body: d.body || null, note: d.note || null, show_country: d.show_country, lang, consent_at: new Date().toISOString(),
      }).select('id').single());
      const me = await uid(), files = [];
      (d.photos || []).forEach((f, i) => files.push(['photo', f, `photo-${i}.${ext(f)}`]));
      if (d.video) files.push(['video', d.video, `video.${ext(d.video)}`]);
      if (d.audio) files.push(['audio', d.audio, `audio.${ext(d.audio)}`]);
      for (const [kind, blob, name] of files) {
        const path = `${me}/${gift.id}/${name}`;
        ok(await sb.storage.from('gifts').upload(path, blob, { contentType: blob.type, upsert: false }));
        ok(await sb.from('gift_media').insert({ gift_id: gift.id, kind, path, mime: blob.type, bytes: blob.size }));
      }
      ok(await sb.rpc('submit_gift', { p_gift: gift.id })); // pasa a «pending_review»
      return this.myGift();
    },
    async received() {
      const rows = ok(await sb.rpc('my_received')) || [];
      return Promise.all(rows.map(async r => ({ ...r, media: await signed(r.media) })));
    },
    async markOpened(exId) { ok(await sb.rpc('mark_opened', { p_exchange: exId })); },
    async thank(exId, message) { ok(await sb.rpc('thank_gift', { p_exchange: exId, p_message: message || null })); },
    async toggleSave(exId) { return ok(await sb.rpc('toggle_save', { p_exchange: exId })); },
    async report(giftId, reason, details) { ok(await sb.rpc('report_gift', { p_gift: giftId, p_reason: reason, p_details: details || null })); },
    async stats() { return ok(await sb.rpc('public_stats')); },
  };
}

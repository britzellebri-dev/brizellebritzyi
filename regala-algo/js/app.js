// REGALA ALGO ESTA NAVIDAD — aplicación (rutas y pantallas)
import { CONFIG } from './config.js';
import { api, MODE } from './data.js';
import { t, setLang, getLang, initialLang, LANGS } from './i18n.js';
import { icon, CATEGORIES, PRIMARY } from './icons.js';
import { countryList, countryName, CENTROIDS } from './countries.js';
import { MAP } from './mapdots.js';
import { translate, translationAvailable } from './translate.js';
import { detectLanguage } from './langdetect.js';

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const nl2p = (s) => esc(s).split(/\n{2,}/).map(p => `<p>${p.replace(/\n/g, '<br>')}</p>`).join('');
const L = CONFIG.LIMITS;
const langLabel = (code, inLang = getLang()) => { try { return new Intl.DisplayNames([inLang], { type: 'language' }).of(code); } catch { return code; } };
const fmtDate = (iso) => new Intl.DateTimeFormat(getLang(), { dateStyle: 'long', timeStyle: 'short' }).format(new Date(iso));

let user = null;
const app = $('#app');


/* ---------------- Router ---------------- */
const ROUTES = {
  '': landing, 'inicio': landing, 'registro': register, 'entrar': login, 'panel': panel, 'crear': create,
  'intercambio': status, 'descubrir': discover, 'privacidad': legal, 'terminos': legal, 'reglas': legal, 'sobre': legal, 'contacto': legal,
};
const PRIVATE = new Set(['panel', 'crear', 'intercambio', 'descubrir']);

async function route() {
  if (location.hash === '#main') return; // enlace «Saltar al contenido»
  // Rutas con nombre simple: #registro, #crear-story, #descubrir-<id>
  const h = decodeURIComponent(location.hash.replace(/^#\/?/, '').replace('/', '-'));
  let path = Object.keys(ROUTES).find(k => k && (h === k || h.startsWith(k + '-'))) || '';
  const arg = path ? h.slice(path.length + 1) || undefined : undefined;
  if (path === 'inicio') path = '';
  const view = ROUTES[path] || landing;
  if (PRIVATE.has(path) && !user) { location.hash = '#registro'; return; }
  document.body.dataset.view = path || 'home';
  app.innerHTML = shell(`<main id="main" class="view view-${path || 'home'}" tabindex="-1"><div class="loading" aria-hidden="true"></div></main>`);
  bindShell();
  const main = $('#main');
  try { await view(main, arg, path); }
  catch (e) { console.error(e); main.innerHTML = `<section class="wrap narrow pad"><p class="alert">${esc(t(errKey(e)))}</p></section>`; }
  window.scrollTo({ top: 0, behavior: 'instant' });
  reveal();
}
const go = (h) => { if (location.hash === h) route(); else location.hash = h; };
const errKey = (e) => ({ exists: 'err.exists', login: 'err.login', network: 'err.network', adult: 'err.adult', already: 'create.already' }[e?.message] || 'err.generic');

/* ---------------- Marco: cabecera y pie ---------------- */
function logo() {
  return `<a class="logo" href="#inicio" aria-label="Regala algo esta Navidad">
    <svg class="logo-mark" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="17" fill="none" stroke="currentColor" stroke-width="1.4"/>
      <path d="M3 20h34M20 3c5 4.6 7.5 10.3 7.5 17S25 32.4 20 37c-5-4.6-7.5-10.3-7.5-17S15 7.6 20 3z" fill="none" stroke="currentColor" stroke-width="1.1" opacity=".55"/>
      <path d="M20 13c-2.2-4-7-4.6-7-1.6S17.6 13 20 13zm0 0c2.2-4 7-4.6 7-1.6S22.4 13 20 13z" fill="none" stroke="var(--gold)" stroke-width="1.5"/></svg>
    <span class="logo-type"><b>Regala algo</b><small>esta Navidad</small></span></a>`;
}
function langSelect(id = 'lang') {
  return `<label class="lang"><span class="sr">${t('nav.lang')}</span>${icon('globe')}
    <select id="${id}" data-lang>${LANGS.map(l => `<option value="${l.code}" ${l.code === getLang() ? 'selected' : ''}>${l.name}</option>`).join('')}</select></label>`;
}
function shell(inner) {
  const authLinks = user
    ? `<a href="#panel" class="nav-link">${t('nav.panel')}</a><button class="nav-link" data-logout>${t('nav.logout')}</button>`
    : `<a href="#entrar" class="nav-link">${t('nav.login')}</a>`;
  return `
  ${MODE === 'demo' ? `<div class="demo-bar" role="note"><span>${t('demo.banner')}</span></div>` : ''}
  <header class="top">
    <div class="wrap top-in">
      ${logo()}
      <nav class="nav" id="nav" aria-label="${t('nav.menu')}">
        <a href="#inicio" data-scroll="como" class="nav-link">${t('nav.how')}</a>
        <a href="#inicio" data-scroll="categorias" class="nav-link">${t('nav.cats')}</a>
        <a href="#inicio" data-scroll="preguntas" class="nav-link">${t('nav.faq')}</a>
        ${authLinks}
        ${langSelect('lang-m')}
      </nav>
      <div class="top-actions">
        ${langSelect()}
        <a class="btn btn-sm btn-gold" href="${user ? '#crear' : '#registro'}">${t('nav.give')}</a>
        <button class="burger" aria-expanded="false" aria-controls="nav" data-burger><span class="sr">${t('nav.menu')}</span>${icon('menu')}</button>
      </div>
    </div>
  </header>
  ${inner}
  ${footer()}`;
}
function footer() {
  return `<footer class="foot">
    <div class="wrap foot-in">
      <div class="foot-brand">${logo()}<p>${t('footer.tag')}</p></div>
      <nav class="foot-links" aria-label="Footer">
        <a href="#sobre">${t('footer.about')}</a><a href="#privacidad">${t('footer.privacy')}</a>
        <a href="#terminos">${t('footer.terms')}</a><a href="#reglas">${t('footer.rules')}</a><a href="#contacto">${t('footer.contact')}</a>
      </nav>
    </div>
    <div class="wrap foot-sign"><span>${t('footer.sign')}</span><span>© ${new Date().getFullYear()}</span></div>
  </footer>`;
}
function bindShell() {
  $$('[data-lang]').forEach(s => s.addEventListener('change', async e => {
    setLang(e.target.value);
    if (user) { try { user = await api.updateProfile({ lang: e.target.value }); } catch {} }
    route();
  }));
  $$('[data-logout]').forEach(b => b.addEventListener('click', async () => { await api.signOut(); user = null; go('#inicio'); }));
  const burger = $('[data-burger]');
  burger?.addEventListener('click', () => {
    const open = document.body.classList.toggle('menu-open');
    burger.setAttribute('aria-expanded', open);
  });
  $$('[data-scroll]').forEach(a => a.addEventListener('click', e => {
    e.preventDefault(); document.body.classList.remove('menu-open');
    const id = a.dataset.scroll;
    const doScroll = () => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    if (document.body.dataset.view === 'home') doScroll();
    else { location.hash = '#inicio'; setTimeout(doScroll, 120); }
  }));
}
function reveal() {
  const els = $$('.rv');
  if (!('IntersectionObserver' in window)) { els.forEach(e => e.classList.add('in')); return; }
  const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }), { threshold: .12 });
  els.forEach(e => io.observe(e));
}

/* =====================================================================
 * 1. PORTADA
 * ===================================================================*/
async function landing(main) {
  const words = ['Gracias', 'Thank you', 'Obrigado', 'Merci', 'Grazie', 'Danke', 'ありがとう', '谢谢'];
  main.innerHTML = `
  <section class="hero">
    <div class="wrap hero-in">
      <div class="hero-copy">
        <p class="kicker rv">${t('hero.kicker')}</p>
        <h1 class="display rv">${t('hero.title')}</h1>
        <p class="hero-sub rv">${t('hero.sub')}</p>
        <p class="lead rv">${t('hero.lead')}</p>
        <div class="cta-row rv">
          <a class="btn btn-primary" href="${user ? '#crear' : '#registro'}">${t('hero.cta')} ${icon('arrow')}</a>
          <a class="btn btn-ghost" href="#inicio" data-scroll="como">${t('hero.how')}</a>
        </div>
      </div>
      <div class="hero-art rv" aria-hidden="true">${heroArt(words)}</div>
    </div>
    <div class="wrap"><p class="claim rv">${t('hero.claim')}</p></div>
  </section>

  <section class="sec" id="como">
    <div class="wrap">
      <header class="sec-head rv"><p class="kicker">${t('steps.kicker')}</p><h2 class="h2">${t('steps.title')}</h2></header>
      <ol class="steps">
        ${[1, 2, 3].map(n => `<li class="step rv" style="--d:${n * 90}ms">
          <span class="step-n">0${n}</span>${icon(['gift', 'globe', 'open'][n - 1], 'step-ico')}
          <h3>${t(`steps.${n}t`)}</h3><p>${t(`steps.${n}d`)}</p></li>`).join('')}
      </ol>
    </div>
  </section>

  <section class="sec sec-cats" id="categorias">
    <div class="wrap">
      <header class="sec-head rv"><p class="kicker">${t('cats.kicker')}</p><h2 class="h2">${t('cats.title')}</h2><p class="muted">${t('cats.sub')}</p></header>
      <ul class="cats">${CATEGORIES.map((c, i) => `<li class="cat rv" style="--d:${(i % 5) * 50}ms">
        <a href="${user ? `#crear-${c}` : '#registro'}">${icon(c)}<span>${t('cat.' + c)}</span></a></li>`).join('')}</ul>
    </div>
  </section>

  <section class="sec manifesto">
    <div class="wrap narrow rv">
      <p class="kicker light">${t('manifesto.kicker')}</p>
      <blockquote class="quote">«${t('manifesto.quote').replace(/^«|»$/g, '')}»</blockquote>
      <p class="manifesto-body">${t('manifesto.body')}</p>
    </div>
  </section>

  <section class="sec" id="comunidad">
    <div class="wrap">
      <header class="sec-head rv"><p class="kicker">${t('map.kicker')}</p><h2 class="h2">${t('map.title')}</h2></header>
      <div class="map-card rv">
        <div class="map" id="map">${worldMap([])}</div>
        <div class="counter" id="counter">
          <span class="counter-n" aria-live="polite">—</span>
          <span class="counter-l">${t('counter.label')}</span>
          <p class="counter-note muted" id="map-note">${t('counter.pending')}</p>
        </div>
      </div>
      <p class="map-cap muted rv" id="map-cap">${t('map.demo')}</p>
    </div>
  </section>

  <section class="sec" id="preguntas">
    <div class="wrap narrow">
      <header class="sec-head rv"><p class="kicker">${t('faq.kicker')}</p><h2 class="h2">${t('faq.title')}</h2></header>
      <div class="faq">${[1, 2, 3, 4, 5, 6].map(n => `<details class="rv"><summary>${t(`faq.q${n}`)}${icon('plus')}</summary><p>${t(`faq.a${n}`)}</p></details>`).join('')}</div>
    </div>
  </section>

  <section class="sec cta-band">
    <div class="wrap narrow rv">
      <h2 class="h2">${t('hero.claim')}</h2>
      <a class="btn btn-gold" href="${user ? '#crear' : '#registro'}">${t('hero.cta')} ${icon('arrow')}</a>
    </div>
  </section>`;
  bindShell();

  // Contador y mapa: solo datos reales. En demo, stats() devuelve null y se deja «—».
  try {
    const s = await api.stats();
    if (s) {
      countUp($('.counter-n'), s.gifts || 0);
      $('#map').innerHTML = worldMap(s.countries || []);
      $('#map-note').textContent = `${(s.countries || []).length} ${t('counter.countries')}`;
      $('#map-cap').textContent = t('map.live');
    }
  } catch { /* sin conexión: se queda el estado neutro */ }
}

function heroArt(words) {
  return `
  <div class="parcel-scene">
    <div class="orbit">${words.map((w, i) => `<span style="--i:${i};--n:${words.length}">${w}</span>`).join('')}</div>
    <div class="parcel">
      <svg viewBox="0 0 320 240" class="parcel-svg">
        <defs>
          <linearGradient id="pg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#EADFCB"/><stop offset="1" stop-color="#DCCDB2"/></linearGradient>
          <pattern id="fib" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M0 6L6 0" stroke="#C9B795" stroke-width=".4" opacity=".5"/></pattern>
        </defs>
        <rect x="10" y="16" width="300" height="210" rx="6" fill="url(#pg)"/>
        <rect x="10" y="16" width="300" height="210" rx="6" fill="url(#fib)"/>
        <path d="M10 112h300M150 16v210" stroke="#234333" stroke-width="5" opacity=".9"/>
        <path d="M10 117h300M155 16v210" stroke="#1A3326" stroke-width="1" opacity=".35"/>
        <g transform="translate(152 113)">
          <path d="M0 0c-18-26-52-30-50-10S-16 2 0 0zm0 0c18-26 52-30 50-10S16 2 0 0z" fill="none" stroke="#234333" stroke-width="5" stroke-linecap="round"/>
          <path d="M0 0c-8 18-20 34-30 44M0 0c8 18 20 34 30 44" fill="none" stroke="#234333" stroke-width="5" stroke-linecap="round"/>
          <circle r="9" fill="#C2A16B"/><circle r="9" fill="none" stroke="#A8864F" stroke-width="1.5"/>
        </g>
        <g transform="translate(212 30)">
          <rect width="78" height="62" rx="2" fill="#F4EFE5" stroke="#C2A16B" stroke-dasharray="3 2.5"/>
          <rect x="6" y="6" width="66" height="50" fill="#D8B7A9"/>
          <circle cx="50" cy="22" r="8" fill="#F4EFE5" opacity=".8"/>
          <path d="M6 56l20-20 12 10 14-16 20 26z" fill="#234333"/>
        </g>
        <g transform="translate(30 168)" fill="none" stroke="#333B36" opacity=".55">
          <circle cx="30" cy="22" r="22"/><circle cx="30" cy="22" r="16"/>
          <path d="M60 10c10 6 20 6 30 0s20-6 30 0M60 22c10 6 20 6 30 0s20-6 30 0M60 34c10 6 20 6 30 0s20-6 30 0"/>
        </g>
        <text x="30" y="46" font-family="Inter, sans-serif" font-size="10" letter-spacing="3" fill="#333B36" opacity=".7">PAR AVION · BY AIR · POR AVIÓN</text>
      </svg>
      <span class="stamp-label">${t('hero.stamp')}</span>
    </div>
    <div class="glow"></div>
  </div>`;
}

function worldMap(countries) {
  const { W, H, dots, latTop, latSpan } = MAP;
  const cell = 10, r = 2.9;
  const lit = new Set();
  for (const c of countries) {
    const p = CENTROIDS[c]; if (!p) continue;
    const x = Math.floor((p[0] + 180) / 360 * W), y = Math.floor((latTop - p[1]) / latSpan * H);
    lit.add(x + y * W);
  }
  const circles = dots.map(i => {
    const x = (i % W) * cell + cell / 2, y = Math.floor(i / W) * cell + cell / 2;
    return `<circle cx="${x}" cy="${y}" r="${r}"/>`;
  }).join('');
  const hot = [...lit].map(i => {
    const x = (i % W) * cell + cell / 2, y = Math.floor(i / W) * cell + cell / 2;
    return `<g class="hot" transform="translate(${x} ${y})"><circle r="9" class="pulse"/><circle r="4"/></g>`;
  }).join('');
  return `<svg viewBox="0 0 ${W * cell} ${H * cell}" role="img" aria-label="${esc(t('map.title'))}"><g class="land">${circles}</g>${hot}</svg>`;
}
function countUp(el, n) {
  const start = performance.now(), dur = 1400, fmt = new Intl.NumberFormat(getLang());
  const tick = (now) => { const p = Math.min(1, (now - start) / dur); el.textContent = fmt.format(Math.round(n * (1 - Math.pow(1 - p, 3)))); if (p < 1) requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
}

/* =====================================================================
 * 2. REGISTRO Y ACCESO
 * ===================================================================*/
async function register(main) {
  if (user) return go('#panel');
  const lang = getLang();
  main.innerHTML = `
  <section class="auth">
    <div class="auth-card rv">
      <p class="kicker">${t('nav.give')}</p>
      <h1 class="h2">${t('auth.register')}</h1>
      <p class="muted">${t('auth.registerSub')}</p>
      <form id="f" novalidate>
        ${field('name', t('auth.name'), `<input id="name" name="name" autocomplete="nickname" maxlength="40" required>`, t('auth.nameHint'))}
        ${field('email', t('auth.email'), `<input id="email" name="email" type="email" autocomplete="email" required>`)}
        ${field('password', t('auth.password'), `<input id="password" name="password" type="password" autocomplete="new-password" minlength="8" required>`, t('auth.passwordHint'))}
        <div class="grid2">
          ${field('country', t('auth.country'), `<select id="country" name="country" required><option value="">${t('auth.countryPick')}</option>${countryList(lang).map(c => `<option value="${c.code}">${esc(c.name)}</option>`).join('')}</select>`)}
          ${field('lang', t('auth.lang'), `<select id="lang" name="lang">${LANGS.map(l => `<option value="${l.code}" ${l.code === lang ? 'selected' : ''}>${l.name}</option>`).join('')}</select>`)}
        </div>
        <label class="check"><input type="checkbox" name="adult" required><span>${t('auth.adult')}</span></label>
        <label class="check"><input type="checkbox" name="accept" required><span>${t('auth.accept', {
          terms: `<a href="#terminos">${t('auth.terms')}</a>`,
          privacy: `<a href="#privacidad">${t('auth.privacyL')}</a>`,
          rules: `<a href="#reglas">${t('auth.rules')}</a>` })}</span></label>
        <p class="alert" role="alert" hidden></p>
        <button class="btn btn-primary btn-block" type="submit">${t('auth.submit')}</button>
      </form>
      <p class="auth-alt">${t('auth.have')} <a href="#entrar">${t('auth.login')}</a></p>
    </div>
  </section>`;
  // País sugerido según el idioma del navegador (solo como valor inicial)
  const guess = (navigator.language || '').split('-')[1]; if (guess) $('#country').value = guess.toUpperCase();
  $('#f').addEventListener('submit', async e => {
    e.preventDefault();
    const f = e.target, fd = Object.fromEntries(new FormData(f));
    const alert = $('.alert', f);
    const err = (k, fieldName) => { alert.textContent = t(k); alert.hidden = false; if (fieldName) f[fieldName]?.focus(); };
    $$('.field', f).forEach(x => x.classList.remove('bad'));
    const bad = ['name', 'email', 'country'].filter(k => !String(fd[k] || '').trim());
    if (bad.length) { bad.forEach(k => $(`#fld-${k}`).classList.add('bad')); return err('err.required', bad[0]); }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(fd.email)) { $('#fld-email').classList.add('bad'); return err('err.email', 'email'); }
    if ((fd.password || '').length < 8) { $('#fld-password').classList.add('bad'); return err('err.password', 'password'); }
    if (!fd.adult) return err('err.adult');
    if (!fd.accept) return err('err.accept');
    const btn = $('button[type=submit]', f); btn.disabled = true;
    try {
      const r = await api.signUp({ name: fd.name, email: fd.email, password: fd.password, country: fd.country, lang: fd.lang, adult: true });
      if (r.needsConfirm) { main.querySelector('.auth-card').innerHTML = `<h1 class="h2">${t('auth.register')}</h1><p class="lead">${t('auth.checkEmail')}</p><a class="btn btn-ghost" href="#entrar">${t('auth.login')}</a>`; return; }
      user = r.user; setLang(user.lang); go('#crear');
    } catch (ex) { err(errKey(ex)); btn.disabled = false; }
  });
}
function field(id, label, control, hint) {
  return `<div class="field" id="fld-${id}"><label for="${id}">${label}</label>${control}${hint ? `<small>${hint}</small>` : ''}</div>`;
}
async function login(main) {
  if (user) return go('#panel');
  main.innerHTML = `
  <section class="auth">
    <div class="auth-card rv">
      <h1 class="h2">${t('auth.loginTitle')}</h1>
      <p class="muted">${t('auth.loginSub')}</p>
      <form id="f" novalidate>
        ${field('email', t('auth.email'), `<input id="email" name="email" type="email" autocomplete="email" required>`)}
        ${field('password', t('auth.password'), `<input id="password" name="password" type="password" autocomplete="current-password" required>`)}
        <p class="alert" role="alert" hidden></p>
        <button class="btn btn-primary btn-block" type="submit">${t('auth.loginSubmit')}</button>
      </form>
      <p class="auth-alt">${t('auth.noAccount')} <a href="#registro">${t('auth.create')}</a></p>
    </div>
  </section>`;
  $('#f').addEventListener('submit', async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target)), alert = $('.alert', e.target);
    try { user = await api.signIn(fd.email, fd.password); if (user?.lang) setLang(user.lang); go('#panel'); }
    catch (ex) { alert.textContent = t(errKey(ex)); alert.hidden = false; }
  });
}

/* =====================================================================
 * 3. PANEL PERSONAL
 * ===================================================================*/
async function panel(main) {
  const [gift, received, round] = await Promise.all([api.myGift(), api.received(), api.currentRound()]);
  const savedList = received.filter(r => r.saved);
  const st = gift ? gift.status : 'none';
  main.innerHTML = `
  <section class="wrap pad">
    <header class="panel-head rv">
      <p class="kicker">${t('nav.panel')}</p>
      <h1 class="h2">${t('panel.hello', { name: esc(user.name) })}</h1>
      <p class="muted">${t('panel.sub')}</p>
    </header>
    <div class="panel-grid">
      <article class="card card-status rv">
        <h2 class="card-t">${t('panel.status')}</h2>
        ${statusBadge(st)}
        <p>${t(`status.${st}D`)}</p>
        ${round ? `<p class="muted small">${t('wait.round', { name: esc(round.name) })} · ${round.status === 'open' ? t('wait.closes', { date: fmtDate(round.closes_at) }) : t('wait.closed')}</p>` : ''}
        <div class="card-actions">${!gift || st === 'rejected' ? `<a class="btn btn-primary" href="#crear">${t('panel.create')}</a>` : `<a class="btn btn-ghost" href="#intercambio">${t('panel.view')}</a>`}</div>
      </article>

      <article class="card rv">
        <h2 class="card-t">${t('panel.received')}</h2>
        ${received.length ? received.map(r => miniGift(r)).join('') : `<p class="empty">${t('panel.noneReceived')}</p>`}
      </article>

      <article class="card rv">
        <h2 class="card-t">${t('panel.sent')}</h2>
        ${gift ? `<div class="mini"><span class="mini-ico">${icon(gift.category)}</span><div><b>${esc(gift.title)}</b><small>${t('cat.' + gift.category)}</small></div></div>
          ${gift.thanks_count ? `<p class="thanks-got">${icon('heart')} ${t('panel.thanksGot', { n: gift.thanks_count })}</p>` : ''}`
          : `<p class="empty">${t('panel.noneSent')}</p>`}
      </article>

      <article class="card rv">
        <h2 class="card-t">${t('panel.saved')}</h2>
        ${savedList.length ? savedList.map(r => miniGift(r)).join('') : `<p class="empty">${t('panel.noneSaved')}</p>`}
      </article>

      <article class="card card-wide rv">
        <h2 class="card-t">${t('panel.profile')}</h2>
        <form id="pf" class="grid2">
          ${field('p-name', t('auth.name'), `<input id="p-name" name="name" value="${esc(user.name)}" maxlength="40">`)}
          ${field('p-country', t('auth.country'), `<select id="p-country" name="country">${countryList(getLang()).map(c => `<option value="${c.code}" ${c.code === user.country ? 'selected' : ''}>${esc(c.name)}</option>`).join('')}</select>`)}
          ${field('p-lang', t('panel.lang'), `<select id="p-lang" name="lang">${LANGS.map(l => `<option value="${l.code}" ${l.code === getLang() ? 'selected' : ''}>${l.name}</option>`).join('')}</select>`)}
          <div class="field"><span class="label">${t('panel.privacy')}</span>
            <label class="check"><input type="checkbox" name="show_country" ${user.show_country ? 'checked' : ''}><span>${t('panel.showCountry')}</span></label>
            <small>${icon('lock')} ${t('panel.privacyNote')}</small></div>
          <div class="span2 row-between">
            <button class="btn btn-primary" type="submit">${t('panel.saveBtn')}</button>
            <button class="link-danger" type="button" data-delete>${t('panel.delete')}</button>
          </div>
          <p class="ok span2" role="status" hidden>${t('panel.savedOk')}</p>
        </form>
      </article>
    </div>
    ${MODE === 'demo' && round?.status === 'open' ? demoTools() : ''}
  </section>`;
  $('#pf').addEventListener('submit', async e => {
    e.preventDefault();
    const fd = new FormData(e.target);
    user = await api.updateProfile({ name: fd.get('name').trim() || user.name, country: fd.get('country'), lang: fd.get('lang'), show_country: !!fd.get('show_country') });
    if (user.lang !== getLang()) { setLang(user.lang); return route(); }
    $('.ok', e.target).hidden = false;
  });
  $('[data-delete]').addEventListener('click', async () => {
    if (!await ask(t('panel.deleteConfirm'))) return;
    await api.deleteAccount(); user = null; go('#inicio');
  });
  bindDemoTools();
}
function statusBadge(st) {
  const idx = { none: 0, pending_review: 1, approved: 2, carried: 2, matched: 4, rejected: 1 }[st] ?? 0;
  return `<p class="badge badge-${st}">${t(`status.${st}`)}</p>
  <ol class="timeline" aria-hidden="true">${[1, 2, 3, 4].map(n => `<li class="${n <= idx ? 'done' : ''}"><span></span>${t(`wait.timeline${n}`)}</li>`).join('')}</ol>`;
}
function miniGift(r) {
  return `<a class="mini mini-link" href="#descubrir-${r.exchange_id}"><span class="mini-ico">${icon(r.category)}</span>
    <div><b>${r.opened ? esc(r.title) : t('discover.ready')}</b><small>${r.from_country ? t('discover.from', { country: countryName(r.from_country, getLang()) }) : t('discover.fromUnknown')}${r.example ? ' · ' + t('discover.example') : ''}</small></div>${icon('arrow')}</a>`;
}
function demoTools() {
  return `<aside class="demo-tools rv">
    <div><b>${t('demo.simulate')}</b><p class="small">${t('demo.simulateD')}</p></div>
    <div class="demo-actions"><button class="btn btn-sm btn-ghost" data-sim>${t('demo.simulate')}</button>
    <button class="link-danger" data-reset>${t('demo.reset')}</button></div>
    <p class="small demo-out" role="status"></p></aside>`;
}
function bindDemoTools() {
  $('[data-sim]')?.addEventListener('click', async () => {
    const out = $('.demo-out');
    try {
      const r = await api.demoSimulate();
      if (r.status === 'carried') { out.textContent = t('demo.notEnough'); return; }
      route();
    } catch (e) { out.textContent = e.message === 'need_gift' ? t('status.noneD') : t('err.generic'); }
  });
  $('[data-reset]')?.addEventListener('click', async () => {
    if (!await ask(t('demo.resetConfirm'))) return;
    await api.demoReset(); user = null; go('#inicio');
  });
}

/* =====================================================================
 * 4. CREAR MI REGALO
 * ===================================================================*/
async function create(main, preset) {
  const existing = await api.myGift();
  if (existing && existing.status !== 'rejected') return go('#intercambio');
  const d = { category: CATEGORIES.includes(preset) ? preset : null, title: '', description: '', body: '', note: '', photos: [], video: null, audio: null, consent: false, show_country: user.show_country !== false };
  let step = d.category ? 2 : 1;
  let rec = null;

  const steps = () => `<ol class="stepper" aria-label="progress">${[1, 2, 3].map(n => `<li class="${n === step ? 'on' : n < step ? 'done' : ''}"><span>${n < step ? icon('check') : n}</span>${t(`create.step${n}`)}</li>`).join('')}</ol>`;

  function render() {
    main.innerHTML = `<section class="wrap narrow pad create">
      <header class="create-head"><p class="kicker">${t('create.kicker')}</p>${steps()}</header>
      <div class="create-body">${step === 1 ? s1() : step === 2 ? s2() : s3()}</div></section>`;
    bind(); window.scrollTo({ top: 0 });
  }
  const s1 = () => `
    <h1 class="h2">${t('create.title')}</h1>
    <p class="motto">${t('create.motto')}</p>
    <div class="pick" role="radiogroup">${CATEGORIES.map(c => `<button type="button" role="radio" aria-checked="${d.category === c}" class="pick-i ${d.category === c ? 'on' : ''}" data-cat="${c}">${icon(c)}<span>${t('cat.' + c)}</span></button>`).join('')}</div>
    <div class="row-end"><button class="btn btn-primary" data-next ${d.category ? '' : 'disabled'}>${t('create.next')} ${icon('arrow')}</button></div>`;

  const s2 = () => {
    const prim = PRIMARY[d.category];
    return `
    <div class="cat-chosen">${icon(d.category)}<span>${t('cat.' + d.category)}</span><button class="link" data-step="1">${t('create.back')}</button></div>
    <form id="gf" novalidate>
      ${field('g-title', t('create.gtitle'), `<input id="g-title" name="title" maxlength="${L.titleChars}" placeholder="${esc(t('create.gtitlePh'))}" value="${esc(d.title)}">`)}
      ${field('g-desc', t('create.gdesc'), `<textarea id="g-desc" name="description" rows="2" maxlength="${L.descChars}" placeholder="${esc(t('create.gdescPh'))}">${esc(d.description)}</textarea>`)}
      ${field('g-body', t('create.body'), `<textarea id="g-body" name="body" rows="${prim ? 4 : 9}" maxlength="${L.bodyChars}" placeholder="${esc(t('create.bodyPh'))}">${esc(d.body)}</textarea><span class="count" data-count="${L.bodyChars}"></span>`)}
      <div class="media">
        <p class="label">${t('create.media')} <small class="muted">${t('create.limits', { photos: L.photos, video: L.videoSeconds, audio: L.audioSeconds })}</small></p>
        <div class="media-btns">
          <label class="chip ${prim === 'photo' ? 'chip-on' : ''}">${icon('photo')}${t('create.photos')}<input type="file" accept="image/*" multiple data-photos hidden></label>
          <label class="chip ${prim === 'video' ? 'chip-on' : ''}">${icon('video')}${t('create.video')}<input type="file" accept="video/*" data-video hidden></label>
          <label class="chip ${prim === 'audio' ? 'chip-on' : ''}">${icon('audio')}${t('create.audio')}<input type="file" accept="audio/*" data-audio hidden></label>
          <button type="button" class="chip" data-rec>${icon('mic')}<span>${t('create.record')}</span></button>
        </div>
        <div class="media-list">${mediaList()}</div>
        <p class="alert" data-media-err hidden></p>
      </div>
      ${field('g-note', t('create.note'), `<input id="g-note" name="note" maxlength="200" placeholder="${esc(t('create.notePh'))}" value="${esc(d.note)}">`)}
      <p class="warn" data-privacy hidden>${icon('lock')} ${t('create.privacyWarn')}</p>
      <p class="alert" data-err hidden></p>
      <div class="row-between"><button type="button" class="btn btn-ghost" data-step="1">${icon('back')} ${t('create.back')}</button>
        <button class="btn btn-primary" type="submit">${t('create.preview')} ${icon('arrow')}</button></div>
    </form>`;
  };
  const mediaList = () => [
    ...d.photos.map((p, i) => `<figure class="thumb"><img src="${p.url}" alt=""><button type="button" data-rm="photo:${i}" aria-label="${t('create.remove')}">${icon('close')}</button></figure>`),
    d.video ? `<figure class="thumb thumb-wide"><video src="${d.video.url}" muted playsinline></video><button type="button" data-rm="video" aria-label="${t('create.remove')}">${icon('close')}</button></figure>` : '',
    d.audio ? `<figure class="thumb thumb-audio"><audio src="${d.audio.url}" controls></audio><button type="button" data-rm="audio" aria-label="${t('create.remove')}">${icon('close')}</button></figure>` : '',
  ].join('');

  const s3 = () => `
    <h1 class="h2">${t('create.previewTitle')}</h1>
    <div class="preview">${giftCard({ ...d, media: [...d.photos.map(p => ({ kind: 'photo', url: p.url })), d.video && { kind: 'video', url: d.video.url }, d.audio && { kind: 'audio', url: d.audio.url }].filter(Boolean),
      from_name: user.name, from_country: d.show_country ? user.country : null })}</div>
    <div class="consents">
      <label class="check"><input type="checkbox" data-consent ${d.consent ? 'checked' : ''}><span>${t('create.consentShare')}</span></label>
      <label class="check"><input type="checkbox" data-showc ${d.show_country ? 'checked' : ''}><span>${t('create.consentCountry')}</span></label>
    </div>
    <p class="alert" data-err hidden></p>
    <div class="row-between"><button type="button" class="btn btn-ghost" data-step="2">${icon('back')} ${t('create.back')}</button>
      <button class="btn btn-gold" data-send>${icon('gift')} ${t('create.send')}</button></div>`;

  function readForm() {
    const f = $('#gf'); if (!f) return;
    for (const k of ['title', 'description', 'body', 'note']) d[k] = f[k].value.trim();
  }
  function privacyCheck() {
    const s = [d.title, d.description, d.body, d.note].join(' ');
    const email = /[^\s@]+@[^\s@]+\.[a-z]{2,}/i.test(s);
    const phone = /(\+?\d[\d\s().-]{7,}\d)/.test(s);
    const addr = /\b(calle|c\/|avenida|avda|av\.|rua|street|st\.|road|rue|via|straße|strasse|piso|apto|apartamento|cp|zip|código postal)\b[^.\n]{0,30}\d/i.test(s);
    return email || phone || addr;
  }

  function bind() {
    $$('[data-cat]').forEach(b => b.addEventListener('click', () => { d.category = b.dataset.cat; step = 2; render(); }));
    $('[data-next]')?.addEventListener('click', () => { if (d.category) { step = 2; render(); } });
    $$('[data-step]').forEach(b => b.addEventListener('click', () => { readForm(); step = +b.dataset.step; render(); }));
    const body = $('#g-body'), cnt = $('[data-count]');
    const upd = () => { if (cnt) cnt.textContent = `${body.value.length} / ${cnt.dataset.count}`; readForm(); $('[data-privacy]').hidden = !privacyCheck(); };
    body?.addEventListener('input', upd); $$('#gf input, #gf textarea').forEach(i => i.addEventListener('input', upd)); if (body) upd();

    const merr = $('[data-media-err]');
    const showErr = (msg) => { merr.textContent = msg; merr.hidden = !msg; };
    $('[data-photos]')?.addEventListener('change', async e => {
      showErr('');
      for (const f of [...e.target.files]) {
        if (d.photos.length >= L.photos) break;
        if (f.size > L.photoMB * 1048576) { showErr(t('create.errPhotoSize', { mb: L.photoMB })); continue; }
        const blob = await shrinkImage(f);
        d.photos.push({ blob, url: URL.createObjectURL(blob) });
      }
      readForm(); render();
    });
    $('[data-video]')?.addEventListener('change', async e => {
      const f = e.target.files[0]; if (!f) return; showErr('');
      if (f.size > L.videoMB * 1048576) return showErr(t('create.errVideoSize', { mb: L.videoMB }));
      const dur = await mediaDuration(f, 'video');
      if (dur > L.videoSeconds + 0.5) return showErr(t('create.errVideoLen', { s: L.videoSeconds }));
      d.video = { blob: f, url: URL.createObjectURL(f) }; readForm(); render();
    });
    $('[data-audio]')?.addEventListener('change', async e => {
      const f = e.target.files[0]; if (!f) return; showErr('');
      if (f.size > L.audioMB * 1048576) return showErr(t('create.errAudioSize', { mb: L.audioMB }));
      const dur = await mediaDuration(f, 'audio');
      if (dur > L.audioSeconds + 0.5) return showErr(t('create.errAudioLen', { s: L.audioSeconds }));
      d.audio = { blob: f, url: URL.createObjectURL(f) }; readForm(); render();
    });
    $('[data-rec]')?.addEventListener('click', async e => {
      const btn = e.currentTarget;
      if (rec) { rec.stop(); return; }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const chunks = []; rec = new MediaRecorder(stream);
        const t0 = Date.now();
        const timer = setInterval(() => {
          const s = Math.floor((Date.now() - t0) / 1000);
          btn.querySelector('span').textContent = `${t('create.recording')} ${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')} · ${t('create.stop')}`;
          if (s >= L.audioSeconds) rec.stop();
        }, 250);
        btn.classList.add('chip-rec');
        rec.ondataavailable = ev => chunks.push(ev.data);
        rec.onstop = () => {
          clearInterval(timer); stream.getTracks().forEach(tr => tr.stop());
          const blob = new Blob(chunks, { type: rec.mimeType || 'audio/webm' }); rec = null;
          d.audio = { blob, url: URL.createObjectURL(blob) }; readForm(); render();
        };
        rec.start();
      } catch { showErr(t('create.errMic')); }
    });
    $$('[data-rm]').forEach(b => b.addEventListener('click', () => {
      const [k, i] = b.dataset.rm.split(':');
      if (k === 'photo') d.photos.splice(+i, 1); else d[k] = null;
      readForm(); render();
    }));
    $('#gf')?.addEventListener('submit', e => {
      e.preventDefault(); readForm();
      const err = $('[data-err]');
      const hasContent = d.body || d.photos.length || d.video || d.audio;
      if (!d.title || !hasContent) { err.textContent = t('create.needContent'); err.hidden = false; return; }
      if (privacyCheck()) { $('[data-privacy]').hidden = false; $('[data-privacy]').scrollIntoView({ block: 'center', behavior: 'smooth' }); return; }
      step = 3; render();
    });
    $('[data-consent]')?.addEventListener('change', e => d.consent = e.target.checked);
    $('[data-showc]')?.addEventListener('change', e => { d.show_country = e.target.checked; render(); });
    $('[data-send]')?.addEventListener('click', async e => {
      const err = $('[data-err]');
      if (!d.consent) { err.textContent = t('create.needConsent'); err.hidden = false; return; }
      const btn = e.currentTarget; btn.disabled = true; btn.textContent = t('create.sending');
      try {
        await api.submitGift({ category: d.category, title: d.title, description: d.description, body: d.body, note: d.note, show_country: d.show_country,
          photos: d.photos.map(p => p.blob), video: d.video?.blob, audio: d.audio?.blob });
        if (user.show_country !== d.show_country) user = await api.updateProfile({ show_country: d.show_country });
        go('#intercambio');
      } catch (ex) { err.textContent = t(errKey(ex)); err.hidden = false; btn.disabled = false; btn.textContent = t('create.send'); }
    });
  }
  render();
}

// Reduce la foto y la vuelve a codificar: así se quitan los metadatos (incluida la ubicación GPS).
async function shrinkImage(file, max = 1600) {
  try {
    const bmp = await createImageBitmap(file);
    const k = Math.min(1, max / Math.max(bmp.width, bmp.height));
    const c = document.createElement('canvas'); c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
    c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
    return await new Promise(res => c.toBlob(b => res(b || file), 'image/jpeg', 0.86));
  } catch { return file; }
}
function mediaDuration(file, kind) {
  return new Promise(res => {
    const el = document.createElement(kind); el.preload = 'metadata';
    el.onloadedmetadata = () => { res(el.duration); URL.revokeObjectURL(el.src); };
    el.onerror = () => res(0); el.src = URL.createObjectURL(file);
  });
}

/* =====================================================================
 * 5. ESTADO DEL INTERCAMBIO / ESPERA
 * ===================================================================*/
async function status(main) {
  const [gift, round, received] = await Promise.all([api.myGift(), api.currentRound(), api.received()]);
  if (!gift) return go('#crear');
  const pending = received.find(r => !r.opened);
  const st = gift.status;
  main.innerHTML = `
  <section class="wait">
    <div class="wait-sky" aria-hidden="true">${Array.from({ length: 28 }, (_, i) => `<i style="--x:${(i * 37) % 100};--y:${(i * 53) % 100};--d:${(i % 7) * .6}s"></i>`).join('')}</div>
    <div class="wrap narrow wait-in">
      <div class="envelope rv" aria-hidden="true"><div class="env-flap"></div><div class="env-body"></div><div class="env-seal"></div><svg class="env-path" viewBox="0 0 300 80"><path d="M10 70C80 10 200 10 290 40" fill="none" stroke="currentColor" stroke-width="1.2" stroke-dasharray="3 6"/></svg></div>
      <p class="kicker light rv">${t('status.kicker')}</p>
      <h1 class="display light rv">${t('wait.title')}</h1>
      <p class="hero-sub light rv">${t('wait.sub')}</p>
      <div class="wait-card rv">
        ${statusBadge(st)}
        <p>${t(`status.${st}D`)}</p>
        ${MODE === 'demo' && st === 'approved' ? `<p class="small muted">${t('demo.noModeration')}</p>` : ''}
        ${round ? `<p class="small">${t('wait.round', { name: esc(round.name) })} · ${round.status === 'open' ? t('wait.closes', { date: fmtDate(round.closes_at) }) : t('wait.closed')}</p>
          <p class="small muted">${t('wait.min', { n: round.min_participants })}</p>
          <p class="small muted">${MODE === 'demo' ? t('wait.pDemo') : t('wait.participants', { n: round.participants ?? '—' })}</p>` : ''}
        ${pending ? `<a class="btn btn-gold btn-block" href="#descubrir-${pending.exchange_id}">${icon('gift')} ${t('discover.ready')}</a>` : ''}
        ${!pending && received.length ? `<a class="btn btn-ghost btn-block" href="#descubrir-${received[0].exchange_id}">${t('panel.received')}</a>` : ''}
        ${st === 'rejected' ? `<a class="btn btn-primary btn-block" href="#crear">${t('panel.create')}</a>` : ''}
      </div>
      ${MODE === 'demo' && round?.status === 'open' && ['approved', 'carried'].includes(st) ? demoTools() : ''}
      <a class="link light" href="#panel">${t('nav.panel')} ${icon('arrow')}</a>
    </div>
  </section>`;
  bindDemoTools();
}

/* =====================================================================
 * 6. DESCUBRIR MI REGALO
 * ===================================================================*/
async function discover(main, exId) {
  const list = await api.received();
  const g = list.find(r => r.exchange_id === exId) || list.find(r => !r.opened) || list[0];
  if (!g) {
    main.innerHTML = `<section class="wrap narrow pad center"><div class="empty-gift">${icon('gift')}</div><h1 class="h2">${t('discover.nothing')}</h1><p class="muted">${t('discover.nothingD')}</p><a class="btn btn-ghost" href="#intercambio">${t('status.kicker')}</a></section>`;
    return;
  }
  const opened = () => {
    main.innerHTML = `<section class="reveal-wrap"><div class="wrap narrow pad">
      <p class="welcome rv">${t('discover.welcome')}</p>
      ${g.example ? `<p class="tag-example rv">${t('discover.example')}</p>` : ''}
      <div class="rv">${giftCard(g, { received: true })}</div>
      ${translationBlock(g)}
      <div class="gift-actions rv">
        <button class="btn ${g.thanked ? 'btn-ghost' : 'btn-primary'}" data-thank ${g.thanked ? 'disabled' : ''}>${icon('heart')} ${g.thanked ? t('discover.thanked') : t('discover.thank')}</button>
        <button class="btn btn-ghost" data-save aria-pressed="${g.saved}">${icon('bookmark')} <span>${g.saved ? t('discover.saved') : t('discover.save')}</span></button>
        <button class="link-quiet" data-report>${icon('flag')} ${t('discover.report')}</button>
      </div>
      <form class="thank-form" hidden><textarea rows="3" maxlength="300" placeholder="${esc(t('discover.thankPh'))}"></textarea>
        <button class="btn btn-gold" type="submit">${t('discover.thankSend')}</button></form>
    </div></section>`;
    reveal(); bindReceived(main, g);
  };
  if (g.opened) return opened();

  main.innerHTML = `
  <section class="unwrap">
    <div class="wrap narrow center">
      <p class="kicker light">${g.from_country ? t('discover.from', { country: countryName(g.from_country, getLang()) }) : t('discover.fromUnknown')}</p>
      <h1 class="display light">${t('discover.ready')}</h1>
      <p class="hero-sub light">${t('discover.readyD')}</p>
      ${g.example ? `<p class="tag-example">${t('discover.example')}</p>` : ''}
      <button class="giftbox" data-open aria-label="${t('discover.open')}">
        <span class="gb-lid"><span class="gb-bow"></span></span><span class="gb-box"></span><span class="gb-light"></span>
        ${Array.from({ length: 18 }, (_, i) => `<i class="spark" style="--a:${i * 20}deg;--r:${90 + (i % 4) * 30}px;--c:${['var(--gold)', 'var(--rose)', 'var(--cream)'][i % 3]}"></i>`).join('')}
      </button>
      <button class="btn btn-gold" data-open>${t('discover.open')}</button>
    </div>
  </section>`;
  $$('[data-open]').forEach(b => b.addEventListener('click', async () => {
    const box = $('.giftbox'); box.classList.add('opening'); box.disabled = true;
    api.markOpened(g.exchange_id).catch(() => {}); g.opened = true;
    setTimeout(opened, matchMedia('(prefers-reduced-motion: reduce)').matches ? 50 : 1700);
  }, { once: true }));
}

function giftCard(g, { received = false } = {}) {
  const media = g.media || [];
  const photos = media.filter(m => m.kind === 'photo'), video = media.find(m => m.kind === 'video'), audio = media.find(m => m.kind === 'audio');
  return `<article class="gift" data-gift>
    <header class="gift-head">
      <p class="gift-cat">${icon(g.category)} ${t('cat.' + g.category)}</p>
      <h2 class="gift-title" data-tr="title">${esc(g.title)}</h2>
      <p class="gift-from">${g.from_name ? t('discover.by', { name: esc(g.from_name) }) : ''}${g.from_name ? ' · ' : ''}${g.from_country ? t('discover.from', { country: esc(countryName(g.from_country, getLang())) }) : t('discover.fromUnknown')}</p>
    </header>
    ${g.description ? `<p class="gift-desc" data-tr="description">${esc(g.description)}</p>` : ''}
    ${photos.length ? `<div class="gift-photos n${Math.min(photos.length, 4)}">${photos.map(p => `<img src="${p.url}" alt="" loading="lazy">`).join('')}</div>` : ''}
    ${video ? `<video class="gift-video" src="${video.url}" controls playsinline preload="metadata"></video>` : ''}
    ${audio ? `<div class="gift-audio">${icon('audio')}<audio src="${audio.url}" controls preload="metadata"></audio></div>` : ''}
    ${g.body ? `<div class="gift-body" data-tr="body">${nl2p(g.body)}</div>` : ''}
    ${g.note ? `<p class="gift-note" data-tr="note">— ${esc(g.note)}</p>` : ''}
  </article>`;
}

function translationBlock(g) {
  const lang = g.lang || detectLanguage([g.title, g.body].join(' '));
  const ui = getLang();
  if (!lang) return '';
  const same = lang === ui;
  return `<div class="tr rv" data-trbox>
    <p class="tr-lang">${icon('translate')} ${t('discover.detected', { lang: langLabel(lang) })}</p>
    ${same ? '' : translationAvailable()
      ? `<button class="btn btn-sm btn-ghost" data-translate data-target="${ui}">${t('discover.translate', { lang: langLabel(ui) })}</button>`
      : `<p class="tr-note small">${t('discover.noTranslate')}</p>`}
    <p class="tr-msg small" role="status" hidden></p>
  </div>`;
}

function bindReceived(main, g) {
  const card = $('[data-gift]', main);
  const original = Object.fromEntries($$('[data-tr]', card).map(el => [el.dataset.tr, el.innerHTML]));
  let translated = null, showing = 'original';
  $('[data-translate]', main)?.addEventListener('click', async e => {
    const btn = e.currentTarget, msg = $('.tr-msg', main);
    if (translated) { // alternar original / traducción
      showing = showing === 'original' ? 'translated' : 'original';
      applyTr(showing === 'translated' ? translated : original);
      btn.textContent = showing === 'translated' ? t('discover.original') : t('discover.translated');
      return;
    }
    btn.disabled = true; btn.textContent = t('discover.translating');
    const fields = ['title', 'description', 'body', 'note'].filter(k => g[k]);
    try {
      const r = await translate(fields.map(k => g[k]), getLang(), g.gift_id);
      if (!r) throw new Error('none');
      translated = Object.fromEntries(fields.map((k, i) => [k, k === 'body' ? nl2p(r.texts[i]) : k === 'note' ? '— ' + esc(r.texts[i]) : esc(r.texts[i])]));
      showing = 'translated'; applyTr(translated);
      btn.textContent = t('discover.original');
    } catch { msg.textContent = t('discover.translateFail'); msg.hidden = false; btn.textContent = t('discover.translate', { lang: langLabel(getLang()) }); }
    btn.disabled = false;
  });
  function applyTr(map) { for (const [k, v] of Object.entries(map)) { const el = $(`[data-tr="${k}"]`, card); if (el) el.innerHTML = v; } }

  const form = $('.thank-form', main);
  $('[data-thank]', main).addEventListener('click', () => { form.hidden = false; $('textarea', form).focus(); });
  form.addEventListener('submit', async e => {
    e.preventDefault();
    await api.thank(g.exchange_id, $('textarea', form).value.trim());
    g.thanked = true; form.hidden = true;
    const b = $('[data-thank]', main); b.disabled = true; b.className = 'btn btn-ghost'; b.innerHTML = `${icon('check')} ${t('discover.thanked')}`;
  });
  $('[data-save]', main).addEventListener('click', async e => {
    const b = e.currentTarget; g.saved = await api.toggleSave(g.exchange_id);
    b.setAttribute('aria-pressed', g.saved); $('span', b).textContent = g.saved ? t('discover.saved') : t('discover.save');
  });
  $('[data-report]', main).addEventListener('click', () => reportDialog(g));
}

function reportDialog(g) {
  const dlg = document.createElement('dialog'); dlg.className = 'dialog';
  dlg.innerHTML = `<form method="dialog" class="dialog-in">
    <h2 class="h3">${t('report.title')}</h2><p class="muted small">${t('report.sub')}</p>
    ${[1, 2, 3, 4, 5].map(n => `<label class="radio"><input type="radio" name="r" value="r${n}" ${n === 1 ? 'checked' : ''}><span>${t(`report.r${n}`)}</span></label>`).join('')}
    <div class="field"><label for="rd">${t('report.details')}</label><textarea id="rd" rows="3" maxlength="500"></textarea></div>
    <div class="row-between"><button class="btn btn-ghost" value="cancel">${t('common.cancel')}</button><button class="btn btn-primary" value="send">${t('report.send')}</button></div>
  </form>`;
  document.body.append(dlg); dlg.showModal();
  dlg.addEventListener('close', async () => {
    if (dlg.returnValue === 'send') {
      const reason = $('input[name=r]:checked', dlg).value;
      await api.report(g.gift_id, reason, $('#rd', dlg).value.trim());
      dlg.remove(); toast(t('report.done')); go('#panel');
    } else dlg.remove();
  });
}
// Confirmación dentro de la página (los avisos del navegador pueden estar bloqueados)
function ask(msg) {
  return new Promise(res => {
    const dlg = document.createElement('dialog'); dlg.className = 'dialog';
    dlg.innerHTML = `<form method="dialog" class="dialog-in"><p>${esc(msg)}</p>
      <div class="row-between"><button class="btn btn-ghost" value="no">${t('common.cancel')}</button><button class="btn btn-primary" value="yes">OK</button></div></form>`;
    document.body.append(dlg); dlg.showModal();
    dlg.addEventListener('close', () => { res(dlg.returnValue === 'yes'); dlg.remove(); });
  });
}
function toast(msg) {
  const el = document.createElement('div'); el.className = 'toast'; el.role = 'status'; el.textContent = msg;
  document.body.append(el); setTimeout(() => el.classList.add('show'), 10); setTimeout(() => { el.classList.remove('show'); setTimeout(() => el.remove(), 400); }, 4200);
}

/* =====================================================================
 * 7. PÁGINAS LEGALES (borradores)
 * ===================================================================*/
async function legal(main, _arg, path) {
  const titles = { privacidad: 'legal.privacyTitle', terminos: 'legal.termsTitle', reglas: 'legal.rulesTitle', sobre: 'legal.aboutTitle', contacto: 'legal.contactTitle' };
  const es = getLang() === 'es';
  const body = LEGAL[path][es ? 'es' : 'en'];
  main.innerHTML = `<section class="wrap narrow pad legal">
    <a class="link" href="#inicio">${icon('back')} ${t('common.back')}</a>
    <h1 class="h2">${t(titles[path])}</h1>
    ${['privacidad', 'terminos', 'reglas'].includes(path) ? `<p class="warn small">${t('legal.draft')}</p>` : ''}
    <div class="prose">${body}</div></section>`;
}
const LEGAL = {
  sobre: {
    es: `<p>REGALA ALGO ESTA NAVIDAD es una iniciativa sin ánimo de lucro para crear conexiones humanas a través de regalos que no se compran: una historia, una foto, una canción, una receta, un consejo.</p><p>No es una tienda, ni una red social. No hay seguidores, likes, chats ni publicidad. Cada persona regala algo suyo y recibe algo de alguien que vive lejos.</p><p>La Navidad de 2026 es el lanzamiento. El intercambio está pensado para seguir durante todo el año, en rondas.</p>`,
    en: `<p>GIVE SOMETHING THIS CHRISTMAS is a non-profit initiative to create human connections through gifts money can’t buy: a story, a photo, a song, a recipe, a piece of advice.</p><p>It isn’t a shop or a social network. No followers, likes, chats or ads. Each person gives something of their own and receives something from someone far away.</p><p>Christmas 2026 is the launch. The exchange is designed to continue all year, in rounds.</p>`,
  },
  privacidad: {
    es: `<h3>Qué datos pedimos</h3><p>Nombre o seudónimo, correo, contraseña (cifrada), país, idioma preferido y la confirmación de mayoría de edad.</p><h3>Qué ve otra persona</h3><p>Solo tu nombre o seudónimo, el contenido de tu regalo y, si lo autorizas, tu país. Nunca tu correo.</p><h3>Fotos</h3><p>Las fotos se reducen y se vuelven a codificar en tu dispositivo antes de subirse, lo que elimina sus metadatos (incluida la ubicación GPS).</p><h3>Tus derechos</h3><p>Puedes cambiar tus datos o borrar tu cuenta y tu contenido desde tu espacio en cualquier momento.</p><h3>Dónde se guardan</h3><p>[Pendiente: proveedor, región del servidor y responsable del tratamiento.]</p>`,
    en: `<h3>What we ask for</h3><p>Name or pseudonym, email, password (encrypted), country, preferred language and confirmation that you are an adult.</p><h3>What others see</h3><p>Only your name or pseudonym, your gift’s content and, if you allow it, your country. Never your email.</p><h3>Photos</h3><p>Photos are resized and re-encoded on your device before upload, which removes their metadata (including GPS location).</p><h3>Your rights</h3><p>You can change your data or delete your account and content from your space at any time.</p><h3>Where it is stored</h3><p>[Pending: provider, server region and data controller.]</p>`,
  },
  terminos: {
    es: `<p>Participar es gratuito. Al enviar un regalo confirmas que el contenido es tuyo, que tienes derecho a compartirlo y que autorizas su entrega a una persona de la comunidad.</p><p>En el piloto solo pueden participar personas mayores de 18 años.</p><p>El equipo puede retirar regalos que incumplan las reglas de convivencia. No garantizamos una fecha de entrega: si una ronda no reúne suficientes participantes, el regalo pasa a la siguiente.</p>`,
    en: `<p>Taking part is free. By sending a gift you confirm the content is yours, that you have the right to share it and that you allow it to be delivered to one person in the community.</p><p>During the pilot only people over 18 may take part.</p><p>The team may remove gifts that break the community rules. We don’t guarantee a delivery date: if a round doesn’t gather enough participants, the gift moves to the next.</p>`,
  },
  reglas: {
    es: `<ul><li>Regala algo tuyo: no copies contenido de otras personas.</li><li>Nada de odio, violencia, acoso, contenido sexual ni ilegal.</li><li>No incluyas direcciones, teléfonos, correos ni datos privados, tuyos o de otras personas.</li><li>Sin publicidad ni enlaces comerciales.</li><li>Trata cada regalo recibido con respeto. Si algo te incomoda, repórtalo.</li></ul>`,
    en: `<ul><li>Give something of your own: don’t copy other people’s content.</li><li>No hate, violence, harassment, sexual or illegal content.</li><li>Don’t include addresses, phone numbers, emails or private data, yours or anyone else’s.</li><li>No advertising or commercial links.</li><li>Treat every gift you receive with respect. If something makes you uncomfortable, report it.</li></ul>`,
  },
  contacto: {
    es: `<p>[Pendiente: correo de contacto del equipo.]</p><p>Para reportar un regalo, usa el botón «Reportar» que aparece en cada regalo recibido.</p>`,
    en: `<p>[Pending: the team’s contact email.]</p><p>To report a gift, use the “Report” button on every gift you receive.</p>`,
  },
};

/* ---------------- Arranque ---------------- */
setLang(initialLang());
user = await api.session().catch(() => null);
if (user?.lang) setLang(user.lang);
window.addEventListener('hashchange', route);
route();

// Renderiza la pista de textos (estilo Tambor Media) como secuencia PNG transparente 1080x1920 a 30 fps.
// Uso: node textos.js <linea_tiempo.json> <carpeta_salida>
// linea_tiempo.json = { total, fps, textos:[{desde,hasta,estilo,texto,sub?}] } (lo escribe render.py)
// Además escribe <carpeta_salida>/teclas.json con el instante de cada tecla (para el sonido).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const dir = __dirname;
const [tlPath, out] = process.argv.slice(2);
const tl = JSON.parse(fs.readFileSync(tlPath, 'utf8'));
const FPS = tl.fps;
const N = Math.round(tl.total * FPS);
const font = f => `data:font/${f.endsWith('.woff2') ? 'woff2' : 'ttf'};base64,` + fs.readFileSync(path.join(dir, 'fonts', f)).toString('base64');

// colores de Tambor Media
const BLANCO = '#F7F5F2', BEIGE = '#E8D8B5', DORADO = '#C8A96A';
const css = `
@font-face{font-family:Poppins;src:url('${font('Poppins-SemiBold.ttf')}');font-weight:600}
@font-face{font-family:Playfair;src:url('${font('PlayfairDisplay-Italic.ttf')}');font-style:italic}
html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden}
#sombra{position:absolute;left:0;top:0;width:1080px;height:820px;background:linear-gradient(rgba(15,15,15,.45),rgba(15,15,15,.18) 55%,rgba(15,15,15,0))}
#caja{position:absolute;left:60px;right:60px;top:250px;display:flex;flex-direction:column;align-items:center;text-align:center}
#k{font:600 32px Poppins;letter-spacing:8px;text-transform:uppercase;color:${DORADO};margin-bottom:12px;
   text-shadow:0 2px 8px rgba(0,0,0,.6)}
#t{color:${BLANCO};font-family:Poppins,'Noto Color Emoji';font-weight:600;letter-spacing:-.5px;transform-origin:50% 50%;
   text-shadow:0 3px 8px rgba(0,0,0,.55),0 0 30px rgba(0,0,0,.4)}
#t b{color:${DORADO};font-weight:600}
#t i{font-family:Playfair,'Noto Color Emoji';font-style:italic;font-weight:400;color:${BEIGE};letter-spacing:0}
#t .ast{color:${DORADO};font-family:Poppins;font-size:.8em;vertical-align:.35em;margin-left:2px}
#t .cur{display:inline-block;width:6px;height:.9em;background:${DORADO};margin-left:6px;vertical-align:-.08em}
#s{font:600 38px Poppins;color:${BEIGE};margin-top:26px;text-shadow:0 2px 8px rgba(0,0,0,.6)}
#s .ast{color:${DORADO}}
#bar{width:84px;height:4px;border-radius:2px;background:${DORADO};margin-top:24px}
.teclas #t,.titulo #t{font-size:92px;line-height:1.08}
.titulo #t i{font-size:96px}
.paso #t{font-size:72px;line-height:1.12}
.etiqueta #t{font-size:84px}
.cierre #t{font-size:88px}
/* lista: efecto «Planner» de la carpeta Efectos de videos (nota de papel con clip, se marca y se tacha) */
@font-face{font-family:Gochi;src:url('${font('GochiHand-Regular.woff2')}')}
#lista{position:absolute;left:140px;top:200px;width:800px;box-sizing:border-box;padding:44px 58px 30px;
  background:${BLANCO};border-radius:6px;box-shadow:0 18px 40px rgba(0,0,0,.35),0 2px 6px rgba(0,0,0,.25);
  font-family:Gochi;color:#0F0F0F;transform-origin:20% 0}
#lista .clip{position:absolute;left:18px;top:-38px;width:96px;height:96px}
#lista .cab{display:flex;justify-content:space-between;align-items:baseline;border-bottom:4px solid ${DORADO};padding:0 0 8px 46px;margin-bottom:14px}
#lista .tit{font-size:68px;line-height:1}
#lista .nota{font-size:46px;color:#A8843E}
#lista .it{display:flex;align-items:center;height:70px}
#lista svg.box{width:44px;height:44px;flex:none;margin-right:22px}
#lista .tx{position:relative;z-index:0;font-size:56px;line-height:1;padding:2px 8px}
#lista .hl{position:absolute;left:0;top:14%;height:72%;background:rgba(200,169,106,.55);border-radius:4px;z-index:-1}
#lista .st{position:absolute;left:0;top:52%;height:5px;background:#0F0F0F;border-radius:3px}
/* notas: efecto «Notas de iPhone» de la carpeta Efectos de videos (se escribe letra a letra con sonido de teclas) */
#notas{position:absolute;left:90px;right:90px;top:230px;background:${BLANCO};border-radius:22px;padding:26px 40px 36px;
  box-shadow:0 18px 40px rgba(0,0,0,.35);font-family:Poppins,'Noto Color Emoji';color:#0F0F0F;transform-origin:50% 0}
#notas .bar{display:flex;justify-content:space-between;font:600 30px Poppins;color:#C89B3C;margin-bottom:14px}
#notas .tx{font-size:54px;line-height:1.22;font-weight:600;min-height:66px}
#notas .tx .l2{font-weight:600;color:#3a3a3a;font-size:48px}
#notas .cur{display:inline-block;width:5px;height:.95em;background:#C89B3C;margin-left:4px;vertical-align:-.1em}
/* resaltador: marcador dorado que barre detrás de la palabra clave */
.resaltar #t b{color:${BLANCO};padding:0 10px;margin:0 -4px;border-radius:6px;
  background:linear-gradient(rgba(200,169,106,.92),rgba(200,169,106,.92)) no-repeat 0 60%/var(--hl,0%) 78%}
/* subtítulos palabra por palabra */
#subt{position:absolute;left:70px;right:70px;top:1330px;text-align:center;font:600 64px Poppins;color:${BLANCO};
  text-shadow:0 3px 10px rgba(0,0,0,.75),0 0 26px rgba(0,0,0,.45);letter-spacing:-.5px;line-height:1.15}
#subt .on{color:${DORADO}}
`;
const ast = s => s.replace(/\*/g, '<span class="ast">*</span>');

// texto visible letra a letra (las etiquetas no cuentan como letras)
function prefijo(html, n) {
  let o = '', c = 0, i = 0;
  const abiertas = [];
  while (i < html.length && c < n) {
    if (html[i] === '<') {
      const j = html.indexOf('>', i); const tag = html.slice(i, j + 1); o += tag; i = j + 1;
      if (/^<\//.test(tag)) abiertas.pop(); else if (!/^<br/.test(tag)) abiertas.push(tag.match(/^<(\w+)/)[1]);
      continue;
    }
    const cp = html.codePointAt(i); const ch = String.fromCodePoint(cp);
    o += ch; i += ch.length; c++;
  }
  while (abiertas.length) o += `</${abiertas.pop()}>`;
  return o;
}
const letras = html => [...html.replace(/<[^>]+>/g, '')];

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.setContent(`<html><head><style>${css}</style></head><body><div id="sombra"></div>
    <div id="caja"><div id="k"></div><div id="t"></div><div id="s"></div><div id="bar"></div></div>
    <div id="lista" style="display:none"></div><div id="notas" style="display:none"><div class="bar"><span>‹ Notas</span><span>OK</span></div><div class="tx"></div></div>
    <div id="subt"></div></body></html>`);
  await page.evaluate(() => document.fonts.ready);

  // tiempos de tecleo
  const teclas = [];
  const T0 = 0.15, PASO = 0.06;
  for (const tx of tl.textos) if (tx.estilo === 'teclas' || tx.estilo === 'notas') {
    letras(tx.texto).forEach((ch, k) => teclas.push({ t: tx.desde + T0 + k * PASO, espacio: ch === ' ' }));
    tx.finTecleo = tx.desde + T0 + letras(tx.texto).length * PASO;
  }
  fs.writeFileSync(path.join(out, 'teclas.json'), JSON.stringify(teclas));

  let prevKey = null, prevFile = null;
  const subs = tl.subs || [];
  for (let f = 0; f < N; f++) {
    const t = f / FPS;
    const sb = subs.find(x => t >= x.desde && t < x.hasta);
    const idx = tl.textos.findIndex(x => t >= x.desde && t < x.hasta);
    const tx = tl.textos[idx];
    let st = { vis: false };
    if (tx) {
      const a = t - tx.desde, rest = tx.hasta - t;
      const prev = tl.textos[idx - 1];
      const seguida = prev && prev.estilo === 'etiqueta' && tx.estilo === 'etiqueta' && Math.abs(prev.hasta - tx.desde) < 0.05;
      let esc = 1, op = 1, html = ast(tx.texto);
      if (tx.estilo === 'notas') {
        const n = Math.max(0, Math.floor((a - T0) / PASO) + 1), total = letras(tx.texto).length;
        const e = 1 - Math.pow(1 - Math.min(1, a / 0.3), 3);
        st = { vis: true, notas: true, html: ast(prefijo(tx.texto, n)) + ((n < total || Math.floor(a / 0.4) % 2 === 0) ? '<span class="cur"></span>' : ''),
               op: +(e * Math.min(1, rest / 0.25)).toFixed(3), esc: +(0.92 + 0.08 * e).toFixed(3) };
      } else if (tx.estilo === 'lista') {
        const cl = x => Math.max(0, Math.min(1, x)), ease = x => 1 - Math.pow(1 - x, 3), r3 = x => +x.toFixed(3);
        const e = ease(cl(a / 0.35)), sal = cl((0.3 - rest) / 0.3);
        const its = tx.items.map((it, i) => {
          const sig = tx.items[i + 1];
          const ps = sig ? cl((t - sig.t) / 0.25) : 0;               // se tacha cuando entra el siguiente
          return { texto: it.texto, c: r3(cl((t - it.t) / 0.2)),    // palomita
                   h: r3(cl((t - it.t - 0.1) / 0.25) * (1 - ps)),   // resaltador en el ingrediente actual
                   s: r3(ps) };
        });
        st = { vis: true, lista: true, titulo: tx.texto, nota: tx.nota || '', its,
               op: r3(e * (1 - sal)), y: r3(-70 * (1 - e) - 50 * sal), rot: r3(-2 - 3 * (1 - e)) };
      } else if (tx.estilo === 'teclas') {
        const n = Math.max(0, Math.floor((a - T0) / PASO) + 1);
        const total = letras(tx.texto).length;
        html = ast(prefijo(tx.texto, n)) + ((n < total || Math.floor(a / 0.4) % 2 === 0) ? '<span class="cur"></span>' : '');
      } else {
        // entrada tipo "pop" (40% → 114% → 100%) como en los títulos de Tambor Media
        if (a < 0.17) esc = 0.4 + 0.74 * (a / 0.17);
        else if (a < 0.3) esc = 1.14 - 0.14 * ((a - 0.17) / 0.13);
        op = Math.min(1, a / 0.08);
      }
      if (rest < 0.12) op *= rest / 0.12;
      if (!st.lista && !st.notas) st = { vis: true, cls: tx.estilo + (tx.resaltar ? ' resaltar' : ''),
             hl: tx.resaltar ? Math.round(Math.max(0, Math.min(1, (a - 0.3) / 0.35)) * 100) : 0, html, esc: +esc.toFixed(3), op: +op.toFixed(2),
             k: tx.estilo === 'etiqueta' ? 'Ingredientes' : '', kop: seguida ? 1 : +op.toFixed(2),
             s: tx.sub ? ast(tx.sub) : '', bar: tx.estilo !== 'teclas' };
    }
    // subtítulo: palabra actual en dorado (se oculta mientras la nota de iPhone escribe lo mismo)
    st.sub = sb && !st.notas ? sb.palabras.map((w, i) => {
      const on = t >= w.t && (i === sb.palabras.length - 1 || t < sb.palabras[i + 1].t);
      return on ? `<span class="on">${w.w}</span>` : w.w;
    }).join(' ') : '';
    if (sb && !st.notas) { const a2 = t - sb.desde; st.subEsc = +(a2 < 0.12 ? 0.85 + 0.15 * a2 / 0.12 : 1).toFixed(3); }
    const key = JSON.stringify(st);
    const file = path.join(out, `f${String(f).padStart(5, '0')}.png`);
    if (key === prevKey) { fs.copyFileSync(prevFile, file); continue; }
    await page.evaluate(s => {
      const caja = document.getElementById('caja');
      document.getElementById('sombra').style.display = 'block';
      const li = document.getElementById('lista'), no = document.getElementById('notas'), su = document.getElementById('subt');
      su.innerHTML = s.sub || ''; su.style.transform = `scale(${s.subEsc || 1})`;
      caja.style.display = s.vis && !s.lista && !s.notas ? 'flex' : 'none';
      li.style.display = s.lista ? 'block' : 'none';
      no.style.display = s.notas ? 'block' : 'none';
      if (s.notas) {
        no.querySelector('.tx').innerHTML = s.html; no.style.opacity = s.op; no.style.transform = `scale(${s.esc})`;
        return;
      }
      if (s.lista) {
        if (li.dataset.t !== s.titulo) {
          li.dataset.t = s.titulo;
          const clip = '<svg class="clip" viewBox="0 0 96 96"><path d="M30 44 L22 8 L74 8 L66 44" fill="none" stroke="#2a2a2a" stroke-width="6" stroke-linejoin="round"/>' +
                       '<rect x="14" y="40" width="68" height="40" rx="6" fill="#0F0F0F"/><rect x="18" y="44" width="60" height="8" rx="3" fill="#3a3a3a"/></svg>';
          li.innerHTML = clip + `<div class="cab"><span class="tit">${s.titulo}</span><span class="nota">${s.nota}</span></div>` +
            s.its.map(it => `<div class="it"><svg class="box" viewBox="0 0 44 44"><rect x="3" y="3" width="38" height="38" rx="4" fill="none" stroke="#0F0F0F" stroke-width="4"/>` +
              `<path class="ck" d="M9 23 L19 33 L38 6" fill="none" stroke="#0F0F0F" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1"/></svg>` +
              `<span class="tx"><span class="hl"></span>${it.texto}<span class="st"></span></span></div>`).join('');
        }
        li.style.opacity = s.op; li.style.transform = `translateY(${s.y}px) rotate(${s.rot}deg)`;
        li.querySelectorAll('.it').forEach((el, i) => {
          const it = s.its[i];
          el.querySelector('.ck').style.strokeDashoffset = 1 - it.c;
          el.querySelector('.hl').style.width = `${it.h * 100}%`;
          el.querySelector('.st').style.width = `${it.s * 100}%`;
          el.querySelector('.tx').style.color = it.s > 0 ? `rgba(15,15,15,${1 - 0.45 * it.s})` : '#0F0F0F';
        });
        return;
      }
      if (!s.vis) return;
      caja.className = s.cls;
      const t = document.getElementById('t');
      t.innerHTML = s.html; t.style.transform = `scale(${s.esc})`; t.style.opacity = s.op; t.style.setProperty('--hl', `${s.hl || 0}%`);
      const k = document.getElementById('k'); k.textContent = s.k; k.style.display = s.k ? 'block' : 'none'; k.style.opacity = s.kop;
      const sb = document.getElementById('s'); sb.innerHTML = s.s; sb.style.display = s.s ? 'block' : 'none'; sb.style.opacity = s.op;
      const bar = document.getElementById('bar'); bar.style.display = s.bar ? 'block' : 'none'; bar.style.opacity = s.op;
    }, st);
    await page.screenshot({ path: file, omitBackground: true });
    prevKey = key; prevFile = file;
  }
  await browser.close();
  console.log(`${N} fotogramas de texto, ${teclas.length} teclas`);
})();

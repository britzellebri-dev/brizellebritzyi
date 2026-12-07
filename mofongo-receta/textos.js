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
const font = f => 'data:font/ttf;base64,' + fs.readFileSync(path.join(dir, 'fonts', f)).toString('base64');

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
    <div id="caja"><div id="k"></div><div id="t"></div><div id="s"></div><div id="bar"></div></div></body></html>`);
  await page.evaluate(() => document.fonts.ready);

  // tiempos de tecleo
  const teclas = [];
  const T0 = 0.15, PASO = 0.06;
  for (const tx of tl.textos) if (tx.estilo === 'teclas') {
    letras(tx.texto).forEach((ch, k) => teclas.push({ t: tx.desde + T0 + k * PASO, espacio: ch === ' ' }));
    tx.finTecleo = tx.desde + T0 + letras(tx.texto).length * PASO;
  }
  fs.writeFileSync(path.join(out, 'teclas.json'), JSON.stringify(teclas));

  let prevKey = null, prevFile = null;
  for (let f = 0; f < N; f++) {
    const t = f / FPS;
    const idx = tl.textos.findIndex(x => t >= x.desde && t < x.hasta);
    const tx = tl.textos[idx];
    let st = { vis: false };
    if (tx) {
      const a = t - tx.desde, rest = tx.hasta - t;
      const prev = tl.textos[idx - 1];
      const seguida = prev && prev.estilo === 'etiqueta' && tx.estilo === 'etiqueta' && Math.abs(prev.hasta - tx.desde) < 0.05;
      let esc = 1, op = 1, html = ast(tx.texto);
      if (tx.estilo === 'teclas') {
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
      st = { vis: true, cls: tx.estilo, html, esc: +esc.toFixed(3), op: +op.toFixed(2),
             k: tx.estilo === 'etiqueta' ? 'Ingredientes' : '', kop: seguida ? 1 : +op.toFixed(2),
             s: tx.sub ? ast(tx.sub) : '', bar: tx.estilo !== 'teclas' };
    }
    const key = JSON.stringify(st);
    const file = path.join(out, `f${String(f).padStart(5, '0')}.png`);
    if (key === prevKey) { fs.copyFileSync(prevFile, file); continue; }
    await page.evaluate(s => {
      const caja = document.getElementById('caja');
      document.getElementById('sombra').style.display = 'block';
      caja.style.display = s.vis ? 'flex' : 'none';
      if (!s.vis) return;
      caja.className = s.cls;
      const t = document.getElementById('t');
      t.innerHTML = s.html; t.style.transform = `scale(${s.esc})`; t.style.opacity = s.op;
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

// Genera un PNG transparente 1080x1920 por cada texto de edicion.json (textos/t00.png ...)
// Uso: node textos.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const dir = __dirname;
const cfg = JSON.parse(fs.readFileSync(path.join(dir, 'edicion.json'), 'utf8'));
const font = f => 'data:font/ttf;base64,' + fs.readFileSync(path.join(dir, 'fonts', f)).toString('base64');

const css = `
@font-face{font-family:Poppins;src:url('${font('Poppins-SemiBold.ttf')}');font-weight:600}
@font-face{font-family:Playfair;src:url('${font('PlayfairDisplay-Italic.ttf')}');font-style:italic}
html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden}
.wrap{position:absolute;left:0;right:0;top:250px;display:flex;flex-direction:column;align-items:center;text-align:center}
.t{color:#F7F5F2;font-family:Poppins,'Noto Color Emoji';font-weight:600;
   text-shadow:0 2px 6px rgba(0,0,0,.55),0 0 28px rgba(0,0,0,.45);letter-spacing:-.5px}
.titulo .t{font-size:86px;line-height:1.08}
.paso .t{font-size:70px;line-height:1.1}
.elegante .t{font-family:Playfair,'Noto Color Emoji';font-style:italic;font-weight:400;font-size:84px;line-height:1.08}
.etiqueta .k{font-family:Poppins;font-weight:600;font-size:34px;letter-spacing:6px;text-transform:uppercase;color:#E8D8B5;
   text-shadow:0 2px 8px rgba(0,0,0,.6);margin-bottom:10px}
.etiqueta .t{font-size:76px}
.bar{width:84px;height:5px;border-radius:3px;background:#C8A96A;margin-top:22px;box-shadow:0 1px 6px rgba(0,0,0,.4)}
`;

(async () => {
  const out = path.join(dir, 'textos');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [i, t] of cfg.textos.entries()) {
    const kicker = t.estilo === 'etiqueta' ? '<div class="k">Ingredientes</div>' : '';
    await page.setContent(`<html><head><style>${css}</style></head><body>
      <div class="wrap ${t.estilo}">${kicker}<div class="t">${t.texto}</div><div class="bar"></div></div></body></html>`);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(out, `t${String(i).padStart(2, '0')}.png`), omitBackground: true });
  }
  // sombra suave arriba, fija durante todo el video, para que el texto se lea sobre fondos claros
  await page.setContent(`<html><head><style>html,body{margin:0;width:1080px;height:1920px;background:transparent}
    div{height:820px;background:linear-gradient(rgba(0,0,0,.42),rgba(0,0,0,.18) 55%,rgba(0,0,0,0))}</style></head><body><div></div></body></html>`);
  await page.screenshot({ path: path.join(out, 'sombra.png'), omitBackground: true });
  await browser.close();
  console.log(`${cfg.textos.length} textos`);
})();

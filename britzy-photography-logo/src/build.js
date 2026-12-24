// Genera ../svg y ../png a partir de marks.js. Uso: npm i && npm run build
const fs = require('fs'), path = require('path');
const { paper, marks } = require('./marks');
const opentype = require('opentype.js');
const font = f => opentype.loadSync(require.resolve(`@fontsource/jost/files/jost-latin-${f}-normal.woff`));
const F = { 400: font(400), 500: font(500) };
const out = path.join(__dirname, '..');
const C = { negro: '#0B0A09', champagne: '#CDB38B', marfil: '#F4EFE6', beige: '#D9C7AC', bronce: '#8A6F47' };
const names = { camera: '1-camera-b', bbody: '2-b-body', aperture: '3-double-aperture' };

// Texto → contornos, con tracking constante y kerning; devuelve trazado de `width` centrado en x=0
function line(text, f, width, cap, y) {
  const size = 1000, sc = 0.7 * size, g = [...text].map(c => F[f].charToGlyph(c)), u = size / F[f].unitsPerEm;
  const capH = F[f].charToGlyph('H').getBoundingBox().y2 * u, k = cap / capH;
  const kern = g.map((a, i) => i < g.length - 1 ? F[f].getKerningValue(a, g[i + 1]) * u * k : 0);
  const adv = g.map(a => a.advanceWidth * u * k);
  const bb0 = g[0].getBoundingBox(), bbn = g.at(-1).getBoundingBox();
  const lsb = bb0.x1 * u * k, rsb = adv.at(-1) - bbn.x2 * u * k;
  const natural = adv.reduce((a, b) => a + b) + kern.reduce((a, b) => a + b) - lsb - rsb;
  const track = (width - natural) / (g.length - 1);
  let x = -width / 2 - lsb, d = '';
  g.forEach((a, i) => { d += a.getPath(x, y, size * k).toPathData(2); x += adv[i] + kern[i] + track; });
  return d;
}
const fit = (key, w, small) => {               // isotipo centrado en x=0, apoyado en y=0
  const p = marks[key](small), b = p.bounds;
  p.scale(w / b.width, b.topLeft); p.translate(new paper.Point(-w / 2 - b.x, -b.y));
  const q = p.bounds; p.translate(new paper.Point(-w / 2 - q.x, -q.y));
  return { d: p.pathData, h: p.bounds.height, w };
};
paper.settings && (paper.settings.applyMatrix = true);
const round = d => d.replace(/-?\d*\.\d+(e-?\d+)?/g, n => String(+(+n).toFixed(2)));
const W = { camera: 420, bbody: 330, aperture: 236 };
function lockup(key) {
  const m = fit(key, W[key]), y = m.h + 86;
  return { mark: round(m.d), name: round(line('BRITZY', 500, 420, 52, y + 52)), desc: round(line('PHOTOGRAPHY', 400, 420, 17, y + 52 + 47)), h: y + 52 + 47, w: Math.max(420, m.w) };
}
const metal = (id, a) => `<defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1">${a.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join('')}</linearGradient></defs>`;
const oro = metal('m', [[0, '#DCC8A4'], [.45, '#CDB38B'], [.62, '#DECBA8'], [1, '#C2A67B']]);
const P = (d, fill) => `<path fill="${fill}" fill-rule="evenodd" d="${d}"/>`;
const svg = (vb, body, label) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb.map(v => +v.toFixed(2)).join(' ')}" role="img" aria-label="${label}">${body}</svg>\n`;
const versions = {                              // [fondo, isotipo, nombre, descriptor, defs]
  'negro-metalico': [C.negro, 'url(#m)', C.marfil, C.beige, oro],
  'negro-plano': [C.negro, C.champagne, C.marfil, C.beige, ''],
  'marfil': [C.marfil, C.negro, C.negro, C.bronce, ''],
  'mono-blanco': [null, '#FFFFFF', '#FFFFFF', '#FFFFFF', ''],
  'mono-negro': [null, '#000000', '#000000', '#000000', ''],
};
async function main() {
  const { chromium } = require('playwright');
  const b = await chromium.launch(), pg = await b.newPage();
  const png = async (s, file, w, h, transparent) => {
    await pg.setViewportSize({ width: w, height: h });
    await pg.setContent(`<style>body{margin:0}svg{display:block;width:${w}px;height:${h}px}</style>${s}`);
    await pg.screenshot({ path: file, omitBackground: transparent });
  };
  const data = {};
  for (const key in names) {
    const n = names[key], L = lockup(key); data[key] = { ...L };
    for (const d of ['svg', 'png']) fs.mkdirSync(path.join(out, d, n), { recursive: true });
    for (const [v, [bg, m, a, c, defs]] of Object.entries(versions)) {
      const pad = bg ? 0 : 60, S = 1000;
      const vb = bg ? [-S / 2, -(S - L.h) / 2, S, S] : [-L.w / 2 - pad, -pad, L.w + 2 * pad, L.h + 2 * pad];
      const s = svg(vb, defs + (bg ? `<rect x="${vb[0]}" y="${vb[1]}" width="${S}" height="${S}" fill="${bg}"/>` : '') + P(L.mark, m) + P(L.name, a) + P(L.desc, c), 'BRITZY PHOTOGRAPHY');
      fs.writeFileSync(path.join(out, 'svg', n, `logo-${v}.svg`), s);
      await png(s, path.join(out, 'png', n, `logo-${v}.png`), 2400, Math.round(2400 * vb[3] / vb[2]), !bg);
    }
    for (const small of [false, true]) {
      const m = fit(key, 400, small), d = round(m.d);
      data[key][small ? 'small' : 'full'] = { d, h: m.h };
      if (small && key === 'bbody') continue;     // esta marca no necesita corte óptico
      for (const [v, col] of [['champagne', C.champagne], ['negro', C.negro], ['blanco', '#FFFFFF']]) {
        const s = svg([-200, 0, 400, m.h], P(d, col), 'BRITZY');
        const f = `isotipo${small ? '-mini' : ''}-${v}`;
        fs.writeFileSync(path.join(out, 'svg', n, f + '.svg'), s);
        if (!small) await png(s, path.join(out, 'png', n, f + '.png'), 1600, Math.round(4 * m.h), true);
      }
    }
  }
  fs.writeFileSync(path.join(__dirname, 'paths.json'), JSON.stringify(data));
  // Contacto para revisión
  const cell = (n, v) => fs.readFileSync(path.join(out, 'svg', n, `logo-${v}.svg`), 'utf8').replace(/#m\b/g, '#m' + n[0]).replace('id="m"', `id="m${n[0]}"`);
  await pg.setViewportSize({ width: 2400, height: 1600 });
  await pg.setContent(`<style>body{margin:0;display:grid;grid-template-columns:repeat(3,800px)}svg{display:block;width:800px}</style>` + ['negro-metalico', 'marfil'].flatMap(v => Object.values(names).map(n => cell(n, v))).join(''));
  await pg.screenshot({ path: path.join(out, 'png', 'los-3-conceptos.png') });
  await b.close();
}
main();

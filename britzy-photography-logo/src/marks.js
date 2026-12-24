// Geometría de los tres isotipos. Una sola tinta: cada marca es un único trazado compuesto.
const paper = require('paper/dist/paper-core');
paper.setup(new paper.Size(1000, 1000));
const { Path, Point, CompoundPath } = paper;
const V = (x, y) => new Point(x, y);

// Polígono con radio propio por vértice: [x, y, r]
function poly(pts) {
  const p = new Path({ closed: true, insert: false });
  const n = pts.length;
  pts.forEach(([x, y, r = 0], i) => {
    const c = V(x, y);
    if (!r) return p.add(c);
    const a = V(...pts[(i + n - 1) % n]).subtract(c).normalize();
    const b = V(...pts[(i + 1) % n]).subtract(c).normalize();
    const th = Math.acos(a.dot(b));
    const t = r / Math.tan(th / 2);
    const h = (4 / 3) * Math.tan((Math.PI - th) / 4) * r;
    p.add(new paper.Segment(c.add(a.multiply(t)), null, a.multiply(-h)));
    p.add(new paper.Segment(c.add(b.multiply(t)), b.multiply(-h), null));
  });
  return p;
}
const circle = (x, y, r) => new Path.Circle({ center: [x, y], radius: r, insert: false });
const rect = (x, y, w, h) => new Path.Rectangle({ point: [x, y], size: [w, h], insert: false });
// Ranura: el borde (a→b) de la abertura prolongado más allá de b. Queda a ras del borde.
function slit(a, b, w, len, back = 2) {
  const d = b.subtract(a).normalize(), n = V(-d.y, d.x).multiply(w);
  const s = b.subtract(d.multiply(back)), e = b.add(d.multiply(len));
  return new Path({ segments: [s, e, e.add(n), s.add(n)], closed: true, insert: false });
}
const cut = (a, ...bs) => bs.reduce((s, b) => s.subtract(b, { insert: false }), a);
const join = (a, ...bs) => bs.reduce((s, b) => s.unite(b, { insert: false }), a);

// 1 — THE CAMERA B: el diafragma se abre con forma de B
// small = corte óptico para menos de 40 px: sin ranuras, aro más ancho
function camera(small) {
  const cx = 566, cy = 440, R = 262, gap = small ? 34 : 24, k = small ? 1.5 : 1.4;
  const body = poly([
    [0, 292, 40], [56, 228, 40], [206, 228, 30], [252, 186, 30], [330, 186, 40], [424, 40, 40], [494, 0, 40], [638, 0, 40], [708, 40, 40],
    [802, 186, 40], [946, 186, 44], [1000, 246, 44], [1000, 676, 56], [0, 676, 56],
  ]);
  const at = (x, y) => [cx + (x - 6) * k, cy + y * k];
  const B = [[-80, -112], [40, -112], [86, -66], [86, -34], [62, -10], [100, 28], [100, 68], [56, 112], [-80, 112]]
    .map(([x, y]) => V(...at(x, y)));
  const open = new Path({ segments: B, closed: true, insert: false });
  const c1 = poly([[...at(-34, -72)], [...at(23, -72)], [...at(43, -52)], [...at(43, -44)], [...at(21, -22)], [...at(-34, -22)]]);
  const c2 = poly([[...at(-34, 17)], [...at(29, 17)], [...at(56, 44)], [...at(56, 52)], [...at(36, 72)], [...at(-34, 72)]]);
  const s = (i, j) => slit(B[i], B[j], 9, 400);
  const slits = small ? [] : [s(8, 0), s(0, 1), s(4, 5), s(6, 7), s(7, 8)];
  const disc = cut(circle(cx, cy, R), open, ...slits);
  return join(cut(body, circle(cx, cy, R + gap)), disc, c1, c2);
}

// 2 — B-BODY: una B extendida cuyo contorno es la cámara
function bbody() {
  const outer = poly([[0, 88, 28], [88, 0, 28], [590, 0, 50], [686, 226, 26], [860, 226, 150], [860, 780, 277], [0, 780, 28]]);
  const up = poly([[256, 108, 8], [522, 108, 26], [570, 222, 26], [256, 222, 8]]);
  const low = poly([[256, 330, 8], [756, 330, 173], [756, 676, 173], [256, 676, 8]]);
  return join(cut(outer, up, low), circle(583, 503, 122));
}

// 3 — DOUBLE APERTURE: los dos ojos de la B son dos diafragmas; el asta es maciza
function aperture(small) {
  const w = small ? 22 : 10, stem = 84;
  const bowl = (cx, cy, r) => join(rect(0, cy - r, cx, 2 * r), circle(cx, cy, r));
  const r1 = 172, r2 = 206, c1 = V(268, r1), c2 = V(300, 2 * r1 + w + r2);
  const iris = (c, r, hr, rot) => {
    const h = [...Array(6)].map((_, i) => {
      const a = (rot + i * 60) * Math.PI / 180;
      return V(c.x + hr * Math.cos(a), c.y + hr * Math.sin(a));
    });
    const blades = cut(bowl(c.x, c.y, r), ...(small ? [] : h.map((p, i) => slit(h[(i + 5) % 6], p, w, 600)).filter((_, i) => i !== 2)));
    return cut(join(blades, rect(0, c.y - r, stem, 2 * r)), new Path({ segments: h, closed: true, insert: false }));
  };
  return join(iris(c1, r1, 84, 30), iris(c2, r2, 104, 30), rect(0, 2 * r1 - 1, stem, w + 2));
}
module.exports = { paper, marks: { camera, bbody, aperture }, poly, circle, rect, cut, join, slit };

// regalos.js: Tambor Media reel "10 regalos para hombres que no fallan" — vertical 1080×1920, 57.5 s.
// Tamborcito (the same rig as tamborcito-pro/src/scenes/pro.js, untouched) presents ten gifts: each comes in a box that
// drops in, pops open, and he does something with it. Titles and subtitles are burned in at the edit (titulos.ass).
(() => {
  // ---------- Tamborcito: Tambor Media's talking drum (gold shell, beige head, black hoops, drumsticks) ----------
  const SHELL = '#D8B46E', HEAD = '#E8D8B5', HOOP = '#0F0F0F', CORD = '#F7F5F2';
  function tambor(x, y, u, o = {}) {
    const key = o.boilKey ?? 'tam', rs = p => boilSeed(`${key} ${p}`);
    const dy = (o.dy || 0) * u, sq = (o.sq || 0) + (o.take || 0), sw = clamp(u / 15, .5, 2.2), s = o.size ?? 1;
    rs('shadow');
    if (!o.noShadow) { const f = 1 - Math.min(.5, Math.abs(o.dy || 0) * .06); paint(ellPts(x, y + u * .2, u * 5 * f * s, u * .8 * f, 20), { fill: PAL.ink, fillOp: 70, bleed: .25, tex: .3, border: .1, ink: null }); }
    push(); translate(x, y + dy); if (o.rot) rotate(o.rot);
    scale(s * (1 + sq * .6) * (o.flip ? -1 : 1), s * (1 - sq));
    if (o.under) { rs('under'); o.under(u, sw); }
    const stick = (u, sw) => {
      push(); rotate(-.9);
      paint(ribbon([[0, 0], [4.6 * u, 0]], u * .4, u * .3), { wash: HOOP, ink: PAL.ink, sw: sw * .5 });
      paint(ellPts(4.9 * u, 0, .6 * u, .5 * u, 12), { wash: HEAD, ink: PAL.ink, sw: sw * .6 });
      pop();
    };
    const arm = side => {
      rs('arm' + side);
      const a = side < 0 ? (o.aL ?? .2) : (o.aR ?? .2);
      push(); translate(side * 5.1 * u, -4.4 * u); rotate(side < 0 ? a : -a);
      paint(ribbon([[0, 0], [side * 1.2 * u, -.1 * u], [side * 2.1 * u, 0]], u * .55, u * .4), { wash: SHELL, ink: PAL.ink, sw: sw * .8 });
      translate(side * 2.1 * u, 0);
      if (side > 0 && o.armR) o.armR(u, sw, a); else if (side < 0 && o.armL) o.armL(u, sw, a); else if (side > 0 && o.stick !== false) stick(u, sw);
      pop();
    };
    arm(-1);
    rs('body');
    const T = -9 * u, Bm = 0, bulge = .45 * u;
    const shell = [];
    for (let i = 0; i <= 10; i++) { const yy = lerp(T + .6 * u, Bm - .5 * u, i / 10); shell.push([5 * u + bulge * Math.sin(Math.PI * i / 10), yy]); }
    for (let i = 10; i >= 0; i--) { const yy = lerp(T + .6 * u, Bm - .5 * u, i / 10); shell.push([-5 * u - bulge * Math.sin(Math.PI * i / 10), yy]); }
    paint(shell, { wash: o.col || SHELL, ink: null, curv: .3 });
    paint(ellPts(-2.6 * u, -5.2 * u, 1.2 * u, 2.6 * u, 14), { wash: '#EFD9A6', washOp: 170, ink: null });
    for (const sd of [-1, 1]) for (let j = 0; j < 3; j++) {
      const x0 = sd * 4.1 * u, y0 = T + 1.4 * u + j * 2.3 * u;
      inkLine([[x0 - sd * .9 * u, y0], [x0 + sd * .5 * u, y0 + 1.15 * u], [x0 - sd * .9 * u, y0 + 2.3 * u]], sw * .7, CORD, 'inkfine', 0);
    }
    paint(shell, { ink: PAL.ink, sw, curv: .3 });
    paint(rrPts(-5.3 * u, Bm - 1.1 * u, 10.6 * u, 1.1 * u, .4 * u, .3), { wash: HOOP, ink: PAL.ink, sw: sw * .7 });
    paint(rrPts(-5.3 * u, T + .2 * u, 10.6 * u, 1 * u, .4 * u, .3), { wash: HOOP, ink: PAL.ink, sw: sw * .7 });
    paint(ellPts(0, T + .2 * u, 5.1 * u, 1.35 * u, 26), { wash: HEAD, ink: PAL.ink, sw: sw * .8 });
    if (o.blush) for (const sd of [-1, 1]) paint(ellPts(sd * 3 * u, -4.3 * u, .8 * u, .4 * u, 12), { fill: PAL.rose, fillOp: 150 * clamp(o.blush), ink: null });
    rs('eyes'); eyes(u, o, sw, [-1, 1], 0);
    rs('mouth'); mouth(u, o.mouth, sw);
    arm(1);
    rs('draw'); if (o.draw) o.draw(u, sw);
    pop();
    rs('emote');
    if (o.emote) emote(o.emote, x + (o.emote === 'sweat' ? 6 : 0) * u * s, y + dy - (o.emote === 'sweat' ? 9 : 13.5) * u * s * (1 - sq), u * .9 * s, o.emoteK ?? 1, o.emoteAge ?? T);
    boilSeed(`${key} after`);
  }
  const act = (t, keys) => { const m = emotions(t, keys); delete m.col; delete m.dk; delete m.lt; delete m.tint; return { ...m, dy: (m.dy || 0) * .7 }; };
  // where the right hand is, in world space (for props flying into it)
  const handR = (x, y, u, a, dy = 0) => [x + 5.1 * u + 2.1 * u * Math.cos(a), y + dy * u - 4.4 * u - 2.1 * u * Math.sin(a)];

  // ---------- world ----------
  const G = 1330, GOLD = '#C8A96A', INK = '#0F0F0F', CREAM = '#F7F5F2', BEIGE = '#E8D8B5', DARK = '#2A2420';
  const SB = s => `600 ${s}px "PoppinsSB", "Poppins", sans-serif`;
  function paper(c) { boilSeed('paper'); paint(rectPts(-300, -300, W + 600, H + 600), { wash: c, ink: null }); }
  function floor(c, y = G) { boilSeed('floor'); paint(rectPts(-300, y, W + 600, H - y + 400, 2), { wash: c, ink: null }); inkLine([[-200, y], [W / 2, y - 3], [W + 200, y + 1]], 1.1, PAL.ink, 'ink', .4); }
  const sparkle = (x, y, r, k, c = '#FFF8E6') => { if (k > 0 && k < 1) paint(starPts(x, y, r * backOut(k) * (1 - k * .6), .25, 4, k * 2), { wash: c, washOp: 255 * (1 - k * k), ink: null }); };
  const at = (x, y, s, r, fn) => { push(); translate(x, y); if (r) rotate(r); scale(s); fn(); pop(); };
  const arcP = (cx, cy, rx, ry, a0, a1, n = 16) => Array.from({ length: n + 1 }, (_, i) => { const a = lerp(a0, a1, i / n); return [cx + rx * Math.cos(a), cy + ry * Math.sin(a)]; });

  // ---------- the gift box (ground point x, y) ----------
  function giftBox(x, y, s, lidK, col, rib, key) {
    boilSeed('box' + key);
    at(x, y, s, 0, () => {
      paint(rectPts(-130, -190, 260, 190, .6), { wash: col, ink: INK, sw: 1.1 });
      paint(rectPts(-20, -190, 40, 190, .3), { wash: rib, ink: null });
      if (lidK >= 1) paint(rectPts(-128, -190, 256, 22, .3), { wash: mixCol(col, INK, .25), ink: null });   // the open mouth
    });
    if (lidK < 1) {                                              // the lid: on, or flying off on an arc to the right
      const k = easeOut(clamp(lidK)), p = arcPt([x, y - 205 * s], [x + 700, y - 300], 380, k);
      boilSeed('lid' + key);
      at(p[0], p[1], s, k * 2.6, () => {
        paint(rectPts(-145, -26, 290, 52, .4), { wash: col, ink: INK, sw: 1.1 });
        paint(rectPts(-20, -26, 40, 52, .2), { wash: rib, ink: null });
        for (const sd of [-1, 1]) paint(ellPts(sd * 46, -48, 48, 26, 16, .5, sd * .35), { wash: rib, ink: INK, sw: .9 });
        paint(ellPts(0, -36, 16, 14, 12), { wash: rib, ink: INK, sw: .8 });
      });
    }
  }
  // the box drops in (.15–.5), lands, pops open (.6); returns the box's y offset and squash
  function boxIn(lt, x, s, col, rib, key, t0 = .12) {
    const fall = easeIn(seg(lt, t0, t0 + .36)), land = t0 + .36;
    const y = lerp(-300, G, fall), sq = lt > land ? .18 * Math.exp(-(lt - land) * 9) * Math.cos((lt - land) * 30) : 0;
    push(); translate(x, y); scale(1 + sq, 1 - sq); translate(-x, -y);
    giftBox(x, y, s, seg(lt, land + .14, land + .75), col, rib, key);
    pop();
    for (let i = 0; i < 6; i++) sparkle(x + Math.cos(i * 1.05) * 170, y - 200 + Math.sin(i * 1.05) * 110, 34, seg(lt, land + .16 + i * .02, land + .6 + i * .02));
    return land + .14;                                            // the moment the lid pops
  }
  // a gift rising out of the box to its hover point (with a little glow)
  function rise(lt, t0, x, y1) {
    const k = seg(lt, t0, t0 + .45), y = lerp(G - 120, y1, backOut(k)) + 10 * Math.sin(lt * 3.2);
    return { x, y, s: lerp(.3, 1, easeOut(k)), k };
  }

  // ---------- the gifts (centred on x, y; s = 1 is about 260 px) ----------
  const P = {
    headphones(o = {}) {
      paint(ribbon(arcP(0, 0, 118, 125, Math.PI, TAU, 14), 22, 22), { wash: '#2B2B2B', ink: INK, sw: 1 });
      for (const sd of [-1, 1]) {
        paint(rrPts(sd * 120 - 34, -20, 68, 110, 28, .3), { wash: GOLD, ink: INK, sw: 1.1 });
        paint(rrPts(sd * 120 - (sd > 0 ? 40 : 4), -6, 44, 82, 18, .2), { wash: '#2B2B2B', ink: null });
      }
    },
    perfume(o = {}) {
      paint(rrPts(-82, -60, 164, 180, 34, .3), { wash: '#F0D9A8', ink: INK, sw: 1.1 });
      paint(rrPts(-68, 0, 136, 106, 26, .2), { wash: '#D9A55B', washOp: 220, ink: null });
      paint(rectPts(-44, 10, 88, 52, .2), { wash: CREAM, ink: INK, sw: .6 });
      inkLine([[-24, 36], [24, 36]], 1.2, GOLD, 'ink', 0);
      paint(ellPts(-46, -18, 12, 34, 10), { wash: '#FFF8EA', washOp: 200, ink: null });
      paint(rectPts(-20, -92, 40, 34, .2), { wash: GOLD, ink: INK, sw: .8 });
      paint(rrPts(-42, -158 - (o.press || 0) * 14, 84, 70, 12, .3), { wash: '#2B2B2B', ink: INK, sw: .9 });
    },
    watch(o = {}) {
      paint(rrPts(-40, -175, 80, 350, 26, .3), { wash: '#6B4430', ink: INK, sw: 1 });
      for (const yy of [-130, -100, 100, 130]) inkLine([[-22, yy], [22, yy]], .7, '#4A2E20', 'inkfine', 0);
      paint(rectPts(88, -14, 22, 28, .2), { wash: GOLD, ink: INK, sw: .7 });
      paint(ellPts(0, 0, 100, 100, 28), { wash: GOLD, ink: INK, sw: 1.2 });
      paint(ellPts(0, 0, 80, 80, 28), { wash: CREAM, ink: INK, sw: .8 });
      for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, r0 = i % 3 ? 66 : 58; inkLine([[Math.cos(a) * r0, Math.sin(a) * r0], [Math.cos(a) * 72, Math.sin(a) * 72]], i % 3 ? .6 : 1.2, INK, 'inkfine', 0); }
      const ha = (o.t || 0) * 2;
      inkLine([[0, 0], [Math.sin(ha * .08) * 38, -Math.cos(ha * .08) * 38]], 2.2, INK, 'ink', 0);
      inkLine([[0, 0], [Math.sin(ha) * 58, -Math.cos(ha) * 58]], 1.4, INK, 'ink', 0);
      paint(ellPts(0, 0, 7, 7, 8), { wash: GOLD, ink: null });
    },
    wallet(o = {}) {
      const op = o.open || 0;
      if (op < .5) {
        paint(rrPts(-140, -90, 280, 180, 24, .3), { wash: '#7A4B2E', ink: INK, sw: 1.1 });
        inkLine(rrPts(-124, -74, 248, 148, 16, 0).concat([[-124, -58]]), .8, '#E3C08A', 'inkfine', 0);
        paint(rrPts(40, -34, 110, 68, 18, .2), { wash: '#6A3F25', ink: INK, sw: .9 });
        paint(ellPts(110, 0, 12, 12, 10), { wash: GOLD, ink: INK, sw: .6 });
      } else {
        for (const sd of [-1, 1]) paint(rrPts(sd > 0 ? 0 : -260, -95, 260, 190, 22, .3), { wash: sd > 0 ? '#7A4B2E' : '#6A3F25', ink: INK, sw: 1.1 });
        for (const yy of [-60, -20]) paint(rrPts(-238, yy, 210, 30, 8, .2), { wash: '#5A341F', ink: INK, sw: .6 });
        paint(rrPts(18, -70, 220, 140, 12, .2), { wash: '#3E2416', ink: INK, sw: .7 });   // the empty pocket
      }
    },
    sneaker(o = {}) {
      const up = [[-150, 20], [-150, -40], [-120, -80], [-60, -88], [-10, -60], [60, -40], [120, -22], [150, 10], [150, 30]];
      paint(up, { wash: CREAM, ink: INK, sw: 1.1, curv: .35 });
      paint([[-150, -30], [-120, -78], [-90, -82], [-96, -20]], { wash: GOLD, ink: null, curv: .3 });
      paint([[-20, -10], [70, -30], [110, -10], [20, 6]], { wash: GOLD, washOp: 230, ink: null, curv: .4 });
      for (let i = 0; i < 4; i++) inkLine([[-40 + i * 26, -62 + i * 7], [-20 + i * 26, -46 + i * 7]], 1.3, INK, 'ink', 0);
      paint(rrPts(-158, 14, 318, 38, 16, .3), { wash: '#3A3A3A', ink: INK, sw: 1 });
      inkLine([[-140, 33], [140, 33]], .7, '#8A8A8A', 'inkfine', 0);
    },
    trimmer(o = {}) {
      paint(rrPts(-40, -110, 80, 240, 36, .3), { wash: '#2E2E33', ink: INK, sw: 1.1 });
      paint(rrPts(-46, -150, 92, 50, 8, .2), { wash: GOLD, ink: INK, sw: .9 });
      for (let i = 0; i < 9; i++) inkLine([[-40 + i * 10, -150], [-40 + i * 10, -164]], 1, '#6A6A6A', 'inkfine', 0);
      paint(rrPts(-14, -40, 28, 50, 12, .2), { wash: o.on ? '#7DB34C' : '#55555C', ink: null });
      paint(ellPts(-14, 60, 8, 40, 10), { wash: '#4A4A50', washOp: 200, ink: null });
    },
    speaker(o = {}) {
      const p = 1 + (o.pump || 0) * .1;
      paint(ribbon(arcP(0, -150, 70, 50, Math.PI, TAU, 10), 14, 14), { wash: '#2B2B2B', ink: INK, sw: .8 });
      paint(rrPts(-125, -155, 250, 310, 60, .3), { wash: '#3B4256', ink: INK, sw: 1.2 });
      for (const [cy, r] of [[-50, 74], [80, 44]]) {
        paint(ellPts(0, cy, r * p, r * p, 24), { wash: '#252A38', ink: INK, sw: .9 });
        paint(ellPts(0, cy, r * .45 * p, r * .45 * p, 16), { wash: GOLD, ink: INK, sw: .7 });
      }
      paint(ellPts(80, 130, 8, 8, 8), { wash: o.pump > .3 ? '#8FD36B' : '#6A9A50', ink: null });
    },
    powerbank(o = {}) {
      paint(rrPts(-72, -130, 144, 260, 28, .3), { wash: '#3D5A80', ink: INK, sw: 1.1 });
      paint([[12, -70], [-26, 6], [2, 6], [-12, 66], [30, -14], [2, -14], [18, -70]], { wash: GOLD, ink: INK, sw: .7 });
      for (let i = 0; i < 4; i++) paint(ellPts(-36 + i * 24, 104, 7, 7, 8), { wash: i < (o.leds ?? 4) ? '#8FD36B' : '#26364F', ink: null });
    },
    phone(o = {}) {
      const lv = o.level ?? .01, red = lv < .2, blink = red && Math.floor((o.t || 0) * 4) % 2;
      paint(rrPts(-62, -118, 124, 236, 20, .3), { wash: '#1F1F24', ink: INK, sw: 1 });
      paint(rrPts(-52, -104, 104, 208, 12, .2), { wash: red ? '#F3DCD6' : '#E3F1DA', ink: null });
      paint(rrPts(-34, -36, 68, 108, 8, .2), { wash: CREAM, ink: INK, sw: 1.2 });
      paint(rectPts(-12, -48, 24, 12, .1), { wash: INK, ink: null });
      if (!blink) paint(rectPts(-28, 66 - 96 * Math.max(.06, lv), 56, 96 * Math.max(.06, lv), .1), { wash: red ? '#E2533C' : '#7DB34C', ink: null });
    },
    multitool(o = {}) {
      const u = o.unfold || 0;
      const blade = (px, a, fn) => { push(); translate(px, 0); rotate(a); fn(); pop(); };
      blade(-118, -u * 2.1, () => paint([[0, -10], [190, -16], [215, 0], [0, 12]], { wash: '#D5D9DE', ink: INK, sw: .9 }));
      blade(-118, -u * 1.25, () => { paint(rectPts(0, -7, 150, 14, .2), { wash: '#BFC4CA', ink: INK, sw: .8 }); paint(rectPts(150, -12, 22, 24, .2), { wash: '#BFC4CA', ink: INK, sw: .8 }); });
      blade(118, Math.PI + u * 1.7, () => { paint([[0, -6], [150, -6], [170, -16], [176, 0], [170, 16], [150, 6], [0, 6]], { wash: '#C9CED4', ink: INK, sw: .8 }); });
      paint(rrPts(-150, -32, 300, 64, 30, .3), { wash: '#C9503F', ink: INK, sw: 1.2 });
      for (const sd of [-1, 1]) paint(ellPts(sd * 118, 0, 11, 11, 10), { wash: '#D5D9DE', ink: INK, sw: .6 });
      paint(rrPts(-40, -12, 80, 24, 10, .2), { wash: '#E7826F', washOp: 160, ink: null });
    },
    thermos(o = {}) {
      paint(rrPts(-64, -140, 128, 290, 44, .3), { wash: '#5E7F6E', ink: INK, sw: 1.1 });
      paint(rectPts(-64, -40, 128, 26, .2), { wash: GOLD, ink: null });
      paint(ellPts(-34, 20, 12, 60, 10), { wash: '#86A595', washOp: 200, ink: null });
      paint(rrPts(-70, -190, 140, 56, 16, .3), { wash: '#2B2B2B', ink: INK, sw: 1 });
      paint(rectPts(-48, -206, 96, 18, .2), { wash: '#3A3A3A', ink: INK, sw: .7 });
    },
  };
  const gift = (name, x, y, s, r = 0, o = {}) => { boilSeed('g-' + name); at(x, y, s, r, () => P[name](o)); };
  const steam = (x, y, s, t, n = 3) => { for (let i = 0; i < n; i++) { const ph = frac(t * .7 + i / n), yy = y - ph * 170 * s; boilSeed('steam' + i);
    inkLine(Array.from({ length: 6 }, (_, j) => [x + (i - 1) * 34 * s + Math.sin(t * 3 + j * .9 + i) * 14 * s, yy - j * 20 * s]), 2.4 * s, '#CFC6B6', 'dry', .6); } };

  // ---------- shared shot frame: background, the number badge, wipes ----------
  const BG = [['#F3E9D7', '#E6D6B8'], ['#E9EEF2', '#D3DDE6'], ['#F4E4E1', '#E8CFCB'], ['#E8EEE4', '#D3DFCB'], ['#EFE7F3', '#DDD0E6']];
  const BOX = [['#E2533C', GOLD], ['#2E4A7A', GOLD], [GOLD, INK], ['#3F6E5A', BEIGE], ['#7A3E6E', GOLD]];
  function giftFrame(n, lt, dur, fn) {
    const bg = BG[(n - 1) % 5], k = (n - 1) % 5;
    camBegin(540 + 14 * Math.sin(lt * .7 + n), 960, 1 + .012 * lt);
    paper(bg[0]);
    boilSeed('rings' + n); for (let i = 0; i < 3; i++) { const r = 260 + i * 120; inkLine(ellPts(770, 900, r, r, 40).concat([[770 + r, 900]]), .45, bg[1], 'inkfine', .9); }
    floor(bg[1]);
    fn(BOX[k][0], BOX[k][1]);
    camEnd();
    // the number badge: a little drumhead with the number, dropped in on a beat
    const bk = backOut(seg(lt, .2, .55)), bx = 540, by = 230;
    if (bk > 0) {
      boilSeed('badge'); paint(ellPts(bx, by, 78 * bk, 78 * bk, 24), { wash: HEAD, ink: INK, sw: 1.4 });
      paint(ellPts(bx, by, 66 * bk, 66 * bk, 24), { wash: GOLD, washOp: 70, ink: null });
      letter(String(n), bx, by + 4, 84 * bk, INK, { font: SB(84 * bk), ink: false, screen: true });
    }
    const wc = [[GOLD, DARK], [DARK, GOLD]][n % 2];
    if (lt < .3) brushWipe(.5 + lt / .6, wc);
    if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, [[GOLD, DARK], [DARK, GOLD]][(n + 1) % 2]);
  }
  const TX = 320, BX = 790, U = 34;     // Tamborcito and the box

  // ---------- A1 · hook: lost among gift boxes, then he comes to the rescue ----------
  const PILE = [[150, 0, .55, 0], [320, 0, .62, 1], [760, 0, .6, 2], [930, 0, .52, 3], [235, -112, .45, 4], [850, -112, .48, 0], [960, -205, .38, 1], [110, -100, .35, 3]];
  function shotHook(t, lt, dur) {
    const push_ = lerp(1, 1.12, ease(seg(lt, 3.0, 5.6)));
    camBegin(540, lerp(1000, 1060, ease(seg(lt, 3, 5.6))), push_);
    paper('#F7F0E4');
    boilSeed('rays');
    const hero = ease(seg(lt, 3.1, 3.7));
    if (hero > 0) for (let i = 0; i < 16; i++) { const a0 = i / 16 * TAU + lt * .3, a1 = a0 + TAU / 32;
      paint([[540, 1100], [540 + Math.cos(a0) * 1800, 1100 + Math.sin(a0) * 1800], [540 + Math.cos(a1) * 1800, 1100 + Math.sin(a1) * 1800]], { wash: '#EFD9A6', washOp: 200 * hero, ink: null }); }
    if (hero > 0) glow(540, 1050, 480, GOLD, .3 * hero);
    floor('#E8D8B5');
    PILE.forEach(([x, yo, s, c], i) => {                   // boxes rain down around him, on the beat
      const t0 = .05 + i * .11, k = easeIn(seg(lt, t0, t0 + .3)), y = lerp(-400, G + yo, k);
      const sq = lt > t0 + .3 ? .2 * Math.exp(-(lt - t0 - .3) * 10) : 0;
      push(); translate(x, y); scale(1 + sq, 1 - sq); translate(-x, -y);
      giftBox(x, y, s, 0, BOX[c][0], BOX[c][1], 'p' + i); pop();
    });
    // the cape: a gold ribbon that unrolls behind him when he turns hero
    const capeK = ease(seg(lt, 3.2, 3.8)), u = 34, x = 540;
    const m = act(lt, [[0, 'confused', { lookX: -.8 }], [1.0, 'confused', { lookX: .8 }], [1.75, 'nervous', { emote: 'sweat' }], [3.05, 'determined'], [4.3, 'proud']]);
    const hop = jump(lt, 3.0, 3.55, 2.4);
    if (capeK > 0) { boilSeed('cape'); const fl = Math.sin(lt * 9) * 18;
      paint([[x - 4.6 * u, G - 8.6 * u + hop.dy * u], [x + 4.6 * u, G - 8.6 * u + hop.dy * u], [x + 7 * u * capeK + fl, G - 8.6 * u + 7.8 * u * capeK], [x + 1 * u, G - 8.6 * u + 9.2 * u * capeK + fl * .5], [x - 7.5 * u * capeK, G - 8.6 * u + 8 * u * capeK - fl]], { wash: '#C9503F', ink: INK, sw: 1.2, curv: .4 }); }
    const aR = lt > 4.2 ? 1.3 + .1 * Math.sin(lt * 6) : lt > 3.1 ? .9 : (m.aR ?? .2);
    tambor(x, G - 40, u, { ...m, dy: (m.dy || 0) + hop.dy, sq: (m.sq || 0) + hop.sq, aR, aL: lt > 4.2 ? .9 : lt < 1.75 ? .6 + .2 * Math.sin(lt * 5) : m.aL, boilKey: 'hk' });
    for (let i = 0; i < 8; i++) sparkle(540 + Math.cos(i * .8) * 380, 920 + Math.sin(i * .8) * 330, 46, seg(lt, 3.55 + i * .03, 4.05 + i * .03));
    camEnd();
    if (lt < .25) flash(1 - lt / .25, CREAM);
    if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, [GOLD, DARK]);
  }

  // ---------- A2 · ten gifts line up (one per beat); a dusty drawer gets slammed shut ----------
  function shotTen(t, lt, dur) {
    camBegin(540, 960, 1);
    paper('#F3E9D7'); floor('#E6D6B8');
    for (let i = 0; i < 10; i++) {                            // a 5 × 2 shelf of boxes popping in, counted
      const r = Math.floor(i / 5), c = i % 5, x = 150 + c * 195, y = 560 + r * 230, k = backOut(seg(lt, .3 + i * .17, .55 + i * .17));
      if (k <= 0) continue;
      const bob = 6 * Math.sin(lt * 4 + i);
      giftBox(x, y + bob, .55 * k, 0, BOX[i % 5][0], BOX[i % 5][1], 'ten' + i);
      if (k > .2) letter(String(i + 1), x, y - 50 + bob, 46 * k, CREAM, { font: SB(46 * k), ink: false, screen: true });
    }
    // the drawer: slides in at "cogiendo polvo", dust, he slams it shut at "gaveta"
    const din = ease(seg(lt, 2.35, 2.75)), shut = seg(lt, 3.55, 3.75), dx = lerp(1250, 790, din);
    if (din > 0) {
      boilSeed('drawer');
      paint(rectPts(dx - 170, 1000, 340, 330, .5), { wash: '#8A6446', ink: INK, sw: 1.2 });
      const open = lerp(120, 0, easeIn(shut));
      paint(rectPts(dx - 190, 1060 - open * .2, 380, 120 + open * .2, .4), { wash: '#A57A55', ink: INK, sw: 1.1 });
      paint(ellPts(dx, 1110, 22, 10, 10), { wash: GOLD, ink: INK, sw: .7 });
      if (shut < 1) { giftBox(dx + 40, 1062 - open * .2, .3, 0, '#B8AFA4', '#D8D0C4', 'old');
        for (let i = 0; i < 6; i++) { boilSeed('dust' + i); const ph = frac(lt * .8 + i / 6); paint(ellPts(dx - 120 + i * 50 + Math.sin(lt * 2 + i) * 10, 1030 - ph * 120, 18 + ph * 16, 14 + ph * 12, 10), { fill: '#BDB3A6', fillOp: 120 * (1 - ph), ink: null }); } }
      if (lt > 3.75) for (let i = 0; i < 7; i++) { boilSeed('puff' + i); const k = seg(lt, 3.75, 4.3); paint(ellPts(dx - 200 + i * 66, 1060 - k * 60 - (i % 2) * 20, 30 + k * 40, 24 + k * 30, 10), { fill: '#CFC5B8', fillOp: 170 * (1 - k), ink: null }); }
    }
    const m = act(lt, [[0, 'proud'], [2.5, 'disgusted', { lookX: .9 }], [3.5, 'determined', { lookX: .9 }], [3.85, 'smug']]);
    const slam = lt > 3.45 && lt < 3.8;
    tambor(330, G, 30, { ...m, aR: lt < 2.2 ? .5 + .5 * Math.sin(lt * 7) * (lt > .3 ? 1 : 0) : slam ? -.1 : .3, aL: .1, dx: 0, boilKey: 'ten' });
    camEnd();
    if (lt < .3) brushWipe(.5 + lt / .6, [GOLD, DARK]);
    if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, [DARK, GOLD]);
  }

  // ---------- the ten gift shots ----------
  function g1(t, lt, dur) { giftFrame(1, lt, dur, (c, r) => {      // headphones: onto his head, he vibes
    const pop = boxIn(lt, BX, 1, c, r, 'b1'), p = rise(lt, pop, BX, 900);
    const fly = ease(seg(lt, 1.5, 2.05)), on = lt > 2.05;
    const m = act(lt, [[0, 'neutral', { lookX: .8 }], [pop + .05, 'surprised', { lookX: .8, emote: '!' }], [1.3, 'excited', { lookX: .8 }], [2.1, 'happy', { eyes: 'closed', emote: 'music' }]]);
    const groove = on ? move('bounce', t, 1) : {};
    if (!on && p.k > 0) { const q = arcPt([p.x, p.y], [TX, G - 8.2 * U], 220, fly); gift('headphones', q[0], q[1], lerp(p.s * .8, .82, fly), -fly * .3); }
    tambor(TX, G, U, { ...m, ...groove, dy: (m.dy || 0) + (groove.dy || 0), aR: on ? 1.0 + .3 * Math.sin(lt * 8) : .3, aL: on ? .7 + .3 * Math.sin(lt * 8 + 1.5) : .2,
      draw: on ? (u) => { const k = backOut(seg(lt, 2.05, 2.25)); at(0, -7.6 * u, (u * 10.6 / 280) * (.8 + .2 * k), 0, () => P.headphones()); } : null, boilKey: 'g1' });
    if (on) for (let i = 0; i < 3; i++) { const ph = frac(lt * .9 + i / 3); boilSeed('note' + i); emote('music', TX + 180 + i * 60 + ph * 80, G - 300 - ph * 260, 26, 1, lt); }
  }); }
  function g2(t, lt, dur) { giftFrame(2, lt, dur, (c, r) => {      // perfume: psst, a sparkly cloud, he falls in love
    const pop = boxIn(lt, BX, 1, c, r, 'b2'), p = rise(lt, pop, BX, 880);
    const spray = lt > 1.25 && lt < 1.5;
    if (p.k > 0) gift('perfume', p.x, p.y, p.s * .9, -.25 * ease(seg(lt, 1.0, 1.25)), { press: spray ? 1 : 0 });
    const ck = seg(lt, 1.25, 2.3);
    if (ck > 0) for (let i = 0; i < 9; i++) { const k = clamp(ck * 1.3 - i * .04); boilSeed('mist' + i);
      const mx = lerp(BX - 90, TX + 60 + (i % 3) * 60, easeOut(k)), my = lerp(p.y - 120, G - 260 - (i % 4) * 50, easeOut(k)) + Math.sin(lt * 3 + i) * 12;
      paint(ellPts(mx, my, 20 + k * 30, 16 + k * 24, 10), { fill: '#F3D9E4', fillOp: 150 * (1 - k * .7), ink: null }); sparkle(mx, my, 26, frac(lt * 1.5 + i * .3), '#FFF3DA'); }
    const m = act(lt, [[0, 'neutral', { lookX: .8 }], [pop + .05, 'surprised', { lookX: .8 }], [1.55, 'love', { emote: 'hearts' }]]);
    tambor(TX, G, U, { ...m, blush: lt > 1.6 ? .8 : 0, rot: lt > 1.6 ? .06 * Math.sin(lt * 4) : 0, boilKey: 'g2' });
  }); }
  function g3(t, lt, dur) { giftFrame(3, lt, dur, (c, r) => {      // watch: into his hand, he checks it, cool
    const pop = boxIn(lt, BX, 1, c, r, 'b3'), p = rise(lt, pop, BX, 890);
    const fly = ease(seg(lt, 1.25, 1.7)), held = lt > 1.7, a = held ? lerp(.3, 1.05, backOut(seg(lt, 1.7, 2.1))) : .3;
    const h = handR(TX, G, U, .3);
    if (!held && p.k > 0) { const q = arcPt([p.x, p.y], h, 160, fly); gift('watch', q[0], q[1], lerp(p.s * .85, .62, fly), fly * 1.2, { t: lt }); }
    const m = act(lt, [[0, 'neutral', { lookX: .8 }], [pop + .05, 'surprised', { lookX: .8 }], [1.9, 'thinking', { lookX: .9, lookY: -.6 }], [2.45, 'cool']]);
    tambor(TX, G, U, { ...m, aR: a, armR: held ? (u, sw, an) => { rotate(an); at(u * 1.6, 0, .62, 0, () => P.watch({ t: lt })); } : null, boilKey: 'g3' });
    if (held) { const hp = handR(TX, G, U, a); sparkle(hp[0] + 50, hp[1] - 40, 60, seg(lt, 2.5, 3.0)); }
  }); }
  function g4(t, lt, dur) { giftFrame(4, lt, dur, (c, r) => {      // wallet: he opens it and a moth flies out
    const pop = boxIn(lt, BX, 1, c, r, 'b4'), p = rise(lt, pop, BX, 900);
    const fly = ease(seg(lt, 1.3, 1.75)), held = lt > 1.75, op = seg(lt, 2.85, 3.0);
    const h = handR(TX, G, U, .5);
    if (!held && p.k > 0) { const q = arcPt([p.x, p.y], h, 160, fly); gift('wallet', q[0], q[1], lerp(p.s * .9, .72, fly), 0); }
    const m = act(lt, [[0, 'neutral', { lookX: .8 }], [pop + .05, 'excited', { lookX: .8 }], [2.0, 'proud', { lookX: .8 }], [3.05, 'surprised', { lookX: .8, lookY: -.6 }], [3.6, 'laugh']]);
    tambor(TX, G, U, { ...m, aR: .5, armR: held ? (u, sw, an) => { rotate(an); at(u * 2.4 + (op > .5 ? 90 : 0), 0, .72, 0, () => P.wallet({ open: op })); } : null, boilKey: 'g4' });
    if (lt > 3.0) {                                           // the moth flutters up and away
      const k = seg(lt, 3.0, dur), hp = handR(TX, G, U, .5), mx = hp[0] + 60 + k * 420 + Math.sin(lt * 9) * 30, my = hp[1] - 40 - k * 640 + Math.cos(lt * 7) * 25, fl = Math.abs(Math.sin(lt * 30));
      boilSeed('moth'); paint(ellPts(mx, my, 10, 20, 10), { wash: '#6E6258', ink: INK, sw: .7 });
      for (const sd of [-1, 1]) paint(ellPts(mx + sd * 22, my - 4, 24, 16 * (.3 + fl), 12, .3, sd * .4), { wash: '#B9AC9C', ink: INK, sw: .7 });
      for (let i = 0; i < 4; i++) { boilSeed('wdust' + i); const kk = seg(lt, 3.0 + i * .05, 3.6 + i * .05); paint(ellPts(hp[0] + 80 + i * 30, hp[1] - 30 - kk * 90, 10 + kk * 18, 8 + kk * 14, 8), { fill: '#C8BFB2', fillOp: 160 * (1 - kk), ink: null }); }
    }
  }); }
  function g5(t, lt, dur) { giftFrame(5, lt, dur, (c, r) => {      // sneakers: he jumps into them and runs in place
    const pop = boxIn(lt, BX, 1, c, r, 'b5'), p = rise(lt, pop, BX, 920);
    const slide = ease(seg(lt, 1.1, 1.45)), on = lt > 1.5;
    const j = jump(lt, 1.05, 1.55, 3.2);
    const run = on ? Math.sin(lt * 22) : 0;
    if (!on && p.k > 0) for (const sd of [-1, 1]) { const q = arcPt([p.x + sd * 40, p.y + sd * 30], [TX + sd * 2.4 * U, G - 12], 120, slide); gift('sneaker', q[0], q[1], lerp(p.s * .7, .28, slide), 0); }
    const m = act(lt, [[0, 'neutral', { lookX: .8 }], [pop + .05, 'surprised', { lookX: .8 }], [1.0, 'determined'], [1.6, 'excited']]);
    const lift = on ? 1.35 : 0;
    tambor(TX, G, U, { ...m, dy: (m.dy || 0) + j.dy - lift - (on ? Math.abs(run) * .3 : 0), sq: (m.sq || 0) + j.sq, aR: on ? .4 + .6 * run : .3, aL: on ? .4 - .6 * run : .2,
      under: on ? (u) => { for (const sd of [-1, 1]) at(sd * 2.4 * u, 1.0 * u - (sd * run > 0 ? .5 * u * sd * run : 0), u * .015, 0, () => P.sneaker()); } : null, boilKey: 'g5' });
    if (on) for (let i = 0; i < 4; i++) { boilSeed('speed' + i); const y = G - 60 - i * 70, ph = frac(lt * 2.5 + i * .27); inkLine([[TX - 190 - ph * 160, y], [TX - 260 - ph * 160, y]], 1.4, '#9A8F80', 'ink', 0); }
  }); }
  function g6(t, lt, dur) { giftFrame(6, lt, dur, (c, r) => {      // beard trimmer: the scruff becomes a sharp beard
    const pop = boxIn(lt, BX, 1, c, r, 'b6'), p = rise(lt, pop, BX, 900);
    const fly = ease(seg(lt, 1.05, 1.45)), held = lt > 1.45, cut = seg(lt, 1.6, 2.55);
    const down = ease(seg(lt, 2.55, 2.85)), a = held && cut < 1 ? .2 + .25 * Math.sin(lt * 26) : lerp(.5, .1, down);
    const h = handR(TX, G, U, .5);
    if (!held && p.k > 0) { const q = arcPt([p.x, p.y], h, 140, fly); gift('trimmer', q[0], q[1], lerp(p.s * .9, .62, fly), fly * -.6, {}); }
    const beard = (u, sw) => {
      const sx = lerp(3.4, -3.4, cut) * u;                     // the trim line sweeps right → left
      boilSeed('scruff');
      for (let i = 0; i < 26; i++) { const bx = (hash(i) * 6.4 - 3.2) * u, by = (-3.4 + hash(i + 50) * 2.6) * u; if (bx < sx || cut === 0) { if (Math.abs(bx) < 1.2 * u && by < -3.9 * u) continue;
        inkLine([[bx, by], [bx + (hash(i + 9) - .5) * .5 * u, by + .55 * u]], sw * .45, '#5A4030', 'inkfine', 0); } }
      if (cut > 0) { boilSeed('neat'); const w = clamp((3.4 * u - sx) / (6.8 * u));
        const jaw = [[3.6, -4.9], [3.1, -3.4], [1.8, -2.4], [0, -2.0], [-1.8, -2.4], [-3.1, -3.4], [-3.6, -4.9]].map(([x, y]) => [x * u, y * u]).filter(([x]) => x >= sx - .1 * u);
        if (jaw.length > 1) paint(ribbon(jaw, .55 * u, .55 * u), { wash: '#4A3324', ink: null });
        if (sx < -1.2 * u) paint(ribbon([[-1.5 * u, -4.85 * u], [0, -5.05 * u], [1.5 * u, -4.85 * u]], .32 * u, .32 * u), { wash: '#4A3324', ink: null }); }
    };
    const m = act(lt, [[0, 'neutral', { lookX: .8 }], [pop + .05, 'surprised', { lookX: .8 }], [1.5, 'determined'], [2.6, 'cool']]);
    tambor(TX, G, U, { ...m, mouth: lt < 2.6 ? 'flat' : 'smirk', draw: beard, aR: a, armR: held ? (u, sw, an) => { rotate(an - 1.4 * (1 - down)); at(u * .9, -u * 1.8 * (1 - down), .62, 0, () => P.trimmer({ on: cut > 0 && cut < 1 })); } : null, boilKey: 'g6' });
    if (cut > 0 && cut < 1) for (let i = 0; i < 6; i++) { boilSeed('hair' + i); const k = frac(lt * 3 + i / 6); inkLine([[TX + 40 + k * 150 + i * 8, G - 110 + k * 90], [TX + 50 + k * 150 + i * 8, G - 96 + k * 90]], .8, '#5A4030', 'inkfine', 0); }
    sparkle(TX + 60, G - 120, 70, seg(lt, 2.6, 3.2));
  }); }
  function g7(t, lt, dur) { giftFrame(7, lt, dur, (c, r) => {      // speaker: it pumps, he dances, ¡wepa!
    const pop = boxIn(lt, BX, 1, c, r, 'b7'), land = ease(seg(lt, pop + .1, pop + .55));
    const pump = lt > 1.2 ? pulse2(t, 6) : 0;
    const sy = lerp(G - 150, G - 330, Math.sin(Math.PI * land)) + (land >= 1 ? 0 : 0);
    if (lt > pop) { const yy = land < 1 ? lerp(G - 200, G - 190, land) - 180 * Math.sin(Math.PI * land) : G - 190; gift('speaker', BX + lerp(0, -40, land), yy, lerp(.4, .95, ease(seg(lt, pop, pop + .4))), 0, { pump }); }
    if (lt > 1.2) for (let i = 0; i < 3; i++) { const ph = frac(lt * 1.4 + i / 3); boilSeed('ring' + i); inkLine(arcP(BX - 40, G - 240, 170 + ph * 260, 190 + ph * 260, -Math.PI * .85, -Math.PI * .15, 12), 2.2 * (1 - ph), GOLD, 'ink', .6); }
    const dance = lt > 1.25 ? move('mix', t, 3) : {};
    const m = act(lt, [[0, 'neutral', { lookX: .8 }], [pop + .05, 'surprised', { lookX: .8 }], [1.25, 'excited', { eyes: 'happy', mouth: 'grin', emote: 'music' }], [3.0, 'excited', { eyes: 'happy', mouth: 'laugh', emote: '!!' }]]);
    tambor(TX, G, U, { ...m, ...dance, dy: (m.dy || 0) + (dance.dy || 0), sq: (m.sq || 0) + (dance.sq || 0), boilKey: 'g7' });
    if (lt > 2.95) sfx('¡WEPA!', TX + 40, G - 470, 110, GOLD, lt - 2.95, { life: 1.0, font: SB(110), stroke: INK });
  }); }
  function g8(t, lt, dur) { giftFrame(8, lt, dur, (c, r) => {      // power bank: his phone is on 1 %; plug in, it fills
    const pop = boxIn(lt, BX, 1, c, r, 'b8'), p = rise(lt, pop, BX, 900);
    const plug = ease(seg(lt, 2.75, 3.05)), lv = lt < 3.05 ? .01 : lerp(.01, 1, ease(seg(lt, 3.05, 3.5)));
    const a = lerp(.9, .4, ease(seg(lt, 2.2, 2.5)));
    const h = handR(TX, G, U, a);
    const pbx = lerp(p.x, h[0] + 150, plug), pby = lerp(p.y, h[1] + 10, plug);
    if (p.k > 0) gift('powerbank', pbx, pby, p.s * lerp(.9, .5, plug), 0, { leds: lt > 3.05 ? 3 : 4 });
    if (plug > 0) { boilSeed('cable'); inkLine([[h[0] + 20, h[1] + 70], [lerp(h[0], pbx, .5), h[1] + 140], [pbx, pby + 60]], 2.4, INK, 'ink', .6); }
    const m = act(lt, [[0, 'nervous', { lookX: .8, emote: 'sweat' }], [pop + .05, 'surprised', { lookX: .8 }], [1.9, 'scared', { lookX: .8, lookY: .3, emote: 'sweat' }], [3.15, 'relieved'], [3.35, 'happy']]);
    tambor(TX, G, U, { ...m, aR: a, armR: (u, sw, an) => { rotate(an); at(u * 1.2, -u * .4, .78, 0, () => P.phone({ level: lv, t: lt })); }, boilKey: 'g8' });
    if (lt > 3.3) sparkle(h[0] + 30, h[1] - 40, 70, seg(lt, 3.3, 3.65), '#E7F6D9');
  }); }
  function g9(t, lt, dur) { giftFrame(9, lt, dur, (c, r) => {      // multitool: it unfolds; he holds it up like a hero
    const pop = boxIn(lt, BX, 1, c, r, 'b9'), p = rise(lt, pop, BX, 880);
    const unf = backOut(seg(lt, 1.15, 1.6)), fly = ease(seg(lt, 2.0, 2.4)), held = lt > 2.4;
    const a = held ? lerp(.3, 1.25, backOut(seg(lt, 2.4, 2.8))) : .3, h = handR(TX, G, U, .3);
    if (!held && p.k > 0) { const q = arcPt([p.x, p.y], h, 160, fly); gift('multitool', q[0], q[1], lerp(p.s * .85, .7, fly), fly * -.4 + (1 - fly) * Math.sin(lt * 2) * .1, { unfold: unf }); }
    const m = act(lt, [[0, 'neutral', { lookX: .8 }], [pop + .05, 'surprised', { lookX: .8 }], [1.6, 'excited', { lookX: .8 }], [2.5, 'determined', { lookY: -.5, lookX: .5 }], [3.2, 'proud']]);
    tambor(TX, G, U, { ...m, aR: a, armR: held ? (u, sw, an) => { rotate(an - .4); at(u * 3.4, 0, .7, 0, () => P.multitool({ unfold: 1 })); } : null, boilKey: 'g9' });
    if (held) { const hp = handR(TX, G, U, a); glow(hp[0] + 60, hp[1] - 60, 160, GOLD, .25 * Math.exp(-Math.max(0, lt - 2.8) * 2)); sparkle(hp[0] + 90, hp[1] - 110, 80, seg(lt, 2.8, 3.3)); }
  }); }
  function g10(t, lt, dur) { giftFrame(10, lt, dur, (c, r) => {    // thermos: steam, a sip, bliss
    const pop = boxIn(lt, BX, 1, c, r, 'b10'), p = rise(lt, pop, BX, 900);
    const fly = ease(seg(lt, 1.15, 1.55)), held = lt > 1.55, sip = ease(seg(lt, 1.75, 2.1)) * (1 - ease(seg(lt, 2.9, 3.2)));
    const a = held ? lerp(.4, 1.55, sip) : .4, h = handR(TX, G, U, .4);
    if (!held && p.k > 0) { const q = arcPt([p.x, p.y], h, 140, fly); gift('thermos', q[0], q[1], lerp(p.s * .9, .66, fly), 0); steam(q[0], q[1] - lerp(200, 100, fly), lerp(1, .5, fly), lt); }
    const m = act(lt, [[0, 'neutral', { lookX: .8 }], [pop + .05, 'surprised', { lookX: .8 }], [1.45, 'happy', { lookX: .8 }], [2.1, 'relieved', { eyes: 'closed', mouth: 'smile', emote: null }], [2.9, 'love', { emote: 'heart' }]]);
    tambor(TX, G, U, { ...m, blush: lt > 2.2 ? .7 : 0, aR: a, armR: held ? (u, sw, an) => { rotate(an - sip * 2.1); at(u * 1.2, -u * 1.0, .66, 0, () => P.thermos()); } : null, boilKey: 'g10' });
    if (held) { const hp = handR(TX, G, U, a); steam(hp[0] + 10, hp[1] - 110, .5, lt, 2); }
  }); }

  // ---------- C1 · all ten gifts around him: "the best gift is the one he'll use" ----------
  const ORB = ['headphones', 'perfume', 'watch', 'wallet', 'sneaker', 'trimmer', 'speaker', 'powerbank', 'multitool', 'thermos'];
  const ORBS = [.5, .55, .42, .5, .55, .55, .45, .5, .42, .5];
  function shotAll(t, lt, dur) {
    camBegin(540, 960, lerp(1.05, 1, ease(seg(lt, 0, 1.2))));
    paper('#F7F0E4');
    glow(540, 860, 520, GOLD, .25 + .1 * pulse(t, 3));
    boilSeed('rays2'); for (let i = 0; i < 14; i++) { const a0 = i / 14 * TAU - lt * .2, a1 = a0 + TAU / 28;
      paint([[540, 860], [540 + Math.cos(a0) * 1500, 860 + Math.sin(a0) * 1500], [540 + Math.cos(a1) * 1500, 860 + Math.sin(a1) * 1500]], { wash: '#F1E2C4', ink: null }); }
    floor('#E8D8B5');
    ORB.forEach((n, i) => {                                   // they pop in around him in a ring, one by one
      const k = backOut(seg(lt, .15 + i * .09, .45 + i * .09)); if (k <= 0) return;
      const a = -Math.PI + (i + .5) / 10 * Math.PI * 1.0, x = 540 + Math.cos(a) * 410, y = 1000 + Math.sin(a) * 470 + 10 * Math.sin(lt * 3 + i);
      gift(n, x, y, ORBS[i] * k, Math.sin(lt * 2 + i) * .06, { t: lt, unfold: 1, leds: 4 });
    });
    const wag = lt > 1.65 && lt < 2.9;
    const m = act(lt, [[0, 'happy'], [1.6, 'smug'], [3.35, 'happy', { eyes: 'wink', mouth: 'grin' }]]);
    const appr = ease(seg(lt, 3.35, 3.6));
    tambor(540, G, 34, { ...m, aR: wag ? 1.2 + .35 * Math.sin(lt * 18) : lerp(.3, 1.45, appr), aL: lerp(.2, .9, appr) * (lt > 3.35 ? 1 : 0) + .2, boilKey: 'all' });
    for (let i = 0; i < 26; i++) { const k = seg(lt, 3.9, 4.45 + hash(i) * .4); if (k <= 0) continue; boilSeed('cf' + i);   // confetti at "usar"
      const a = hash(i + 3) * TAU, d = 200 + hash(i + 7) * 520, x = 540 + Math.cos(a) * d * easeOut(k), y = 820 + Math.sin(a) * d * easeOut(k) * .7 + k * k * 300;
      paint(rectPts(x, y, 18, 10, .2).map(([px, py]) => [px, py]), { wash: [GOLD, '#E2533C', '#3D5A80', '#7DB34C', BEIGE][i % 5], ink: null }); }
    camEnd();
    if (lt < .4) iris(540, 1100, lerp(0, 1500, easeIn(lt / .4)), DARK);
    if (lt > dur - .25) flash(seg(lt, dur - .25, dur), CREAM);
  }

  // ---------- C2 · end card: Tambor Media ----------
  function shotEnd(t, lt, dur) {
    camBegin(540, 960, 1);
    paper('#F7F5F2');
    boilSeed('rings'); for (let i = 0; i < 3; i++) { const r = 300 + i * 70 + 10 * Math.sin(lt * 2 + i); inkLine(ellPts(540, 520, r, r, 48).concat([[540 + r, 520]]), .5, '#E2D3B0', 'inkfine', .9); }
    const m = act(lt, [[0, 'happy'], [1.2, 'excited', { emote: null }], [3.2, 'happy', { eyes: 'wink', mouth: 'grin', emote: null }]]); m.emote = null;
    // he holds up a gift with a bow (the opening's boxes, now his to give), waving with the other arm
    tambor(540, 1590, 22, { ...m, aR: 1.0 + .08 * Math.sin(lt * 3), aL: 1.1 + .45 * Math.sin(lt * 9),
      armR: (u, sw, an) => { rotate(an); giftBox(u * 2.2, u * 3.4, .32, 0, '#E2533C', GOLD, 'end'); }, boilKey: 'end' });
    camEnd();
    if (lt < .35) flash(1 - lt / .35, CREAM);
    letter('', 540, 520, 600, INK, { img: 'brandlogo', pop: seg(lt, .2, .6), screen: true, ink: false });
    if (lt > dur - .5) flash(seg(lt, dur - .5, dur), CREAM);
  }

  shots([[0, shotHook], [5.7, shotTen], [10.0, g1], [14.7, g2], [17.7, g3], [21.0, g4], [25.35, g5], [28.35, g6], [31.9, g7], [35.5, g8], [39.15, g9], [43.0, g10], [46.55, shotAll], [51.0, shotEnd]]);
})();

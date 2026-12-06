// regalos.js: "Regalos de menos de $20" — vertical 1080×1920, 60 s, Spanish voice-over.
// Tamborcito, Tambor Media's talking drum, has to give a present on an empty wallet and finds eight cheap gifts.
//   A (0–7.6)     the empty box and the empty wallet: a moth, sweat, a bulb      VO1 0.5
//   B (7.6–25.4)  for her: a pink bow lands; candle, mug, face masks, plant      VO2 8.0, VO3–6 at each slot
//   C (25.4–43.2) for him: a bow tie lands; socks, thermos, beard kit, keyring   VO7 25.8, VO8–11
//   D (43.2–52.6) the handwritten letter: pencil close-up, then onto the box     VO12 43.8
//   E (52.6–60)   end card with the brand                                         VO13 53.2
(() => {
  const GROUND = 1560;
  const SB = s => `600 ${s}px "PoppinsSB", "Poppins", sans-serif`;

  // ---------- Tamborcito: gold shell, beige head, black hoops, drumstick ----------
  const SHELL = '#D8B46E', HEAD = '#E8D8B5', HOOP = '#0F0F0F', CORD = '#F7F5F2';
  function tam(x, y, u, o = {}) {
    const key = o.boilKey ?? 'tam', rs = p => boilSeed(`${key} ${p}`);
    const dy = (o.dy || 0) * u, sq = (o.sq || 0) + (o.take || 0), sw = clamp(u / 15, .5, 2.2), s = o.size ?? 1;
    rs('shadow');
    if (!o.noShadow) { const f = 1 - Math.min(.5, Math.abs(o.dy || 0) * .06); paint(ellPts(x, y + u * .2, u * 5 * f * s, u * .8 * f, 20), { fill: PAL.ink, fillOp: 70, bleed: .25, tex: .3, border: .1, ink: null }); }
    push(); translate(x, y + dy); if (o.rot) rotate(o.rot);
    scale(s * (1 + sq * .6) * (o.flip ? -1 : 1), s * (1 - sq));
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
      if (side > 0 && o.armR) o.armR(u, sw); else if (side > 0 && o.stick !== false) stick(u, sw);
      pop();
    };
    arm(-1);
    rs('body');
    const T = -9 * u, Bm = 0, bulge = .45 * u;
    const shell = [];
    for (let i = 0; i <= 10; i++) { const yy = lerp(T + .6 * u, Bm - .5 * u, i / 10); shell.push([5 * u + bulge * Math.sin(Math.PI * i / 10), yy]); }
    for (let i = 10; i >= 0; i--) { const yy = lerp(T + .6 * u, Bm - .5 * u, i / 10); shell.push([-5 * u - bulge * Math.sin(Math.PI * i / 10), yy]); }
    paint(shell, { wash: SHELL, ink: null, curv: .3 });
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
  // the right arm tip in world space, for props that leave the hand
  const tipR = (x, y, u, a, dy = 0) => [x + 5.1 * u + 2.1 * u * Math.cos(a), y + dy * u - 4.4 * u - 2.1 * u * Math.sin(a)];

  // ---------- accessories (body-local) ----------
  const pinkBow = (u, sw) => {
    push(); translate(2.6 * u, -9.6 * u); rotate(.25);
    paint(ellPts(-1.3 * u, 0, 1.4 * u, .85 * u, 14, .3, -.3), { wash: '#F28BA8', ink: PAL.ink, sw: sw * .8 });
    paint(ellPts(1.3 * u, 0, 1.4 * u, .85 * u, 14, .3, .3), { wash: '#F28BA8', ink: PAL.ink, sw: sw * .8 });
    paint(ellPts(0, 0, .55 * u, .55 * u, 10), { wash: '#E0607F', ink: PAL.ink, sw: sw * .8 });
    pop();
  };
  const bowTie = (u, sw) => {
    push(); translate(0, -2.3 * u);
    paint([[0, 0], [-2 * u, -.9 * u], [-2 * u, .9 * u]], { wash: '#3E6FA8', ink: PAL.ink, sw: sw * .8 });
    paint([[0, 0], [2 * u, -.9 * u], [2 * u, .9 * u]], { wash: '#3E6FA8', ink: PAL.ink, sw: sw * .8 });
    paint(ellPts(0, 0, .5 * u, .45 * u, 10), { wash: '#2C5288', ink: PAL.ink, sw: sw * .8 });
    pop();
  };

  // ---------- set ----------
  function paper(c) { boilSeed('paper'); paint(rectPts(-200, -200, W + 400, H + 400), { wash: c, ink: null }); }
  function floor(c) { boilSeed('floor'); paint(rectPts(-200, GROUND, W + 400, H - GROUND + 200, 2), { wash: c, ink: null }); inkLine([[-100, GROUND], [W / 2, GROUND - 3], [W + 100, GROUND + 1]], 1, PAL.ink, 'ink', .4); }
  const SHELF_Y = 900, SHELF_X = [215, 425, 655, 870], HERO = [710, 1370];
  function shelf(c) {
    boilSeed('shelf');
    paint(rectPts(90, SHELF_Y, 900, 34, 1), { wash: c, ink: PAL.ink, sw: 1 });
    for (const x of [170, 910]) paint([[x - 20, SHELF_Y + 34], [x + 20, SHELF_Y + 34], [x, SHELF_Y + 90]], { wash: mixCol(c, '#000000', .2), ink: PAL.ink, sw: .8 });
  }
  function pedestal(c) {
    boilSeed('pedestal');
    const [x, y] = HERO;
    paint(rectPts(x - 180, y, 360, GROUND - y, 1), { wash: c, ink: PAL.ink, sw: 1 });
    paint(ellPts(x, y, 190, 34, 24, .6), { wash: mixCol(c, '#FFFFFF', .35), ink: PAL.ink, sw: 1 });
  }
  function giftBox(x, y, s, open, o = {}) {        // the motif: empty and open in A, closed with a bow (and the letter) in D and E
    boilSeed('box' + (o.k || ''));
    const w = 220 * s, h = 170 * s, B = '#E8706A', R = '#F7D774';
    paint(rectPts(x - w / 2, y - h, w, h, .6), { wash: B, ink: PAL.ink, sw: 1.1 * s });
    paint(rectPts(x - 16 * s, y - h, 32 * s, h, .3), { wash: R, ink: PAL.ink, sw: .6 * s });
    if (open) {
      paint(ellPts(x, y - h, w * .45, 14 * s, 18), { wash: '#7A3A3A', ink: null });     // the empty inside
      push(); translate(x - w * .75, y - 30 * s); rotate(-.5);
      paint(rectPts(-w * .55, -34 * s, w * 1.1, 34 * s, .5), { wash: B, ink: PAL.ink, sw: 1.1 * s });
      pop();
    } else {
      paint(rectPts(x - w * .56, y - h - 34 * s, w * 1.12, 38 * s, .5), { wash: B, ink: PAL.ink, sw: 1.1 * s });
      paint(rectPts(x - 16 * s, y - h - 34 * s, 32 * s, 38 * s, .3), { wash: R, ink: PAL.ink, sw: .6 * s });
      paint(ellPts(x - 34 * s, y - h - 48 * s, 36 * s, 20 * s, 14, .3, -.4), { wash: R, ink: PAL.ink, sw: .8 * s });
      paint(ellPts(x + 34 * s, y - h - 48 * s, 36 * s, 20 * s, 14, .3, .4), { wash: R, ink: PAL.ink, sw: .8 * s });
      paint(ellPts(x, y - h - 40 * s, 14 * s, 14 * s, 10), { wash: '#E5B23C', ink: PAL.ink, sw: .8 * s });
    }
  }
  const sparkle = (x, y, r, k) => { if (k > 0 && k < 1) paint(starPts(x, y, r * backOut(k) * (1 - k * .6), .25, 4, k * 2), { wash: '#FFFFFF', washOp: 255 * (1 - k * k), ink: null }); };

  // ---------- the eight gifts: base at (0, 0), about 300 px tall at s = 1 ----------
  const GIFTS = {
    candle(t) {                                       // a scented candle in a glass jar
      paint(rrPts(-95, -210, 190, 210, 26, .5), { wash: '#C9B6E4', ink: PAL.ink, sw: 1.2 });
      paint(rectPts(-95, -130, 190, 64, .3), { wash: '#F6EFE4', ink: null });
      paint(ellPts(0, -98, 30, 18, 12), { wash: '#B5D08A', ink: null });
      inkLine([[0, -210], [0, -240]], 1.4, PAL.ink, 'ink', 0);
      paint(ellPts(0, -262 + 3 * Math.sin(t * 13), 14, 26, 12), { wash: '#FFB84A', ink: null });
      paint(ellPts(0, -256, 7, 13, 10), { wash: '#FFF0B0', ink: null });
    },
    mug() {                                           // a mug with a heart (her name, a photo of the two)
      paint(ellPts(95, -110, 52, 58, 18), { wash: null, ink: PAL.ink, sw: 1.2 });
      paint(ellPts(95, -110, 32, 38, 16), { wash: null, ink: PAL.ink, sw: 1 });
      paint(rrPts(-110, -230, 210, 230, 22, .5), { wash: '#FFF8EE', ink: PAL.ink, sw: 1.2 });
      paint(ellPts(-5, -230, 105, 20, 20), { wash: '#7B4A33', ink: PAL.ink, sw: 1 });
      paint(heartPts(-5, -115, 52), { wash: '#F06A7E', ink: null });
    },
    masks() {                                         // a face-mask set: a tub and two sachets
      for (const [x, r, c] of [[-70, -.12, '#BFE3D0'], [55, .1, '#F8C9D4']]) {
        push(); translate(x, -150); rotate(r);
        paint(rrPts(-75, -110, 150, 220, 14, .5), { wash: c, ink: PAL.ink, sw: 1.1 });
        paint(ellPts(0, -10, 40, 52, 16), { wash: '#FFFFFF', ink: null });
        for (const sx of [-15, 15]) paint(ellPts(sx, -22, 8, 5, 8), { wash: c, ink: null });
        inkLine([[-12, 14], [0, 20], [12, 14]], 1, PAL.ink, 'inkfine', .5);
        pop();
      }
      paint(rrPts(-40, -80, 140, 80, 18, .4), { wash: '#FFFFFF', ink: PAL.ink, sw: 1.1 });
      paint(rrPts(-46, -104, 152, 30, 10, .3), { wash: '#E5A9C0', ink: PAL.ink, sw: 1 });
    },
    plant() {                                         // a little succulent in a terracotta pot
      paint([[-90, -150], [90, -150], [70, 0], [-70, 0]], { wash: '#D9774E', ink: PAL.ink, sw: 1.2 });
      paint(rrPts(-100, -175, 200, 38, 8, .4), { wash: '#C8653E', ink: PAL.ink, sw: 1.1 });
      for (let i = 0; i < 7; i++) {
        const a = -Math.PI / 2 + (i - 3) * .42, l = i === 3 ? 120 : 95 - Math.abs(i - 3) * 6;
        paint(ellPts(Math.cos(a) * l * .5, -175 + Math.sin(a) * l * .5, l * .5, 26, 14, .4, a), { wash: i % 2 ? '#7FB77E' : '#5E9E6A', ink: PAL.ink, sw: .8 });
      }
    },
    socks() {                                         // two striped socks
      for (const [x, c1, c2, r] of [[-55, '#F2A541', '#3E6FA8', -.06], [55, '#E2533C', '#F7D774', .08]]) {
        push(); translate(x, 0); rotate(r);
        const P = [[0, -280], [0, -60], [55, -18], [100, -18]];
        paint(ribbon(P, 70, 66), { wash: c1, ink: PAL.ink, sw: 1.1 });
        for (let j = 0; j < 4; j++) paint(rectPts(-33, -262 + j * 50, 66, 20, .3), { wash: c2, ink: null });
        paint(ellPts(98, -18, 30, 30, 12), { wash: c2, ink: null });
        pop();
      }
    },
    thermos(t) {                                      // a thermos with a little steam
      paint(rrPts(-62, -300, 124, 300, 30, .5), { wash: '#4F9C9A', ink: PAL.ink, sw: 1.2 });
      paint(rrPts(-66, -330, 132, 56, 14, .4), { wash: '#2F3B40', ink: PAL.ink, sw: 1.1 });
      paint(rectPts(-62, -160, 124, 30, .3), { wash: '#3B807E', ink: null });
      for (let i = 0; i < 2; i++) { const a = frac(t * .6 + i * .5); inkLine([[-14 + i * 28, -350 - a * 90], [-2 + i * 28, -370 - a * 90], [-16 + i * 28, -392 - a * 90]], .8, mixCol('#9AA8A6', '#E6ECE8', a), 'inkfine', .8); }
    },
    beard() {                                         // a beard kit: an oil bottle with a dropper and a comb
      paint(rrPts(-120, -200, 110, 200, 20, .4), { wash: '#B8752E', ink: PAL.ink, sw: 1.2 });
      paint(rectPts(-110, -130, 90, 60, .3), { wash: '#F3E3C3', ink: null });
      paint(rrPts(-95, -240, 60, 44, 8, .3), { wash: '#2F2A2C', ink: PAL.ink, sw: 1 });
      paint(ellPts(-65, -262, 22, 26, 12), { wash: '#2F2A2C', ink: PAL.ink, sw: 1 });
      push(); translate(70, -120); rotate(-.25);
      paint(rrPts(-40, -140, 80, 50, 12, .3), { wash: '#6B4A33', ink: PAL.ink, sw: 1.1 });
      for (let j = 0; j < 9; j++) inkLine([[-32 + j * 8, -90], [-32 + j * 8, -20]], 2.2, '#6B4A33', 'ink', 0);
      pop();
    },
    keyring() {                                       // a leather key fob with initials
      paint(ellPts(0, -270, 44, 44, 20), { wash: null, ink: '#8D949A', sw: 2.4 });
      paint(rrPts(-70, -235, 140, 210, 40, .5), { wash: '#8A5432', ink: PAL.ink, sw: 1.2 });
      paint(rrPts(-55, -220, 110, 180, 30, .3), { wash: null, ink: '#E8C9A0', sw: .7 });
      push(); translate(70, -230); rotate(.7);
      paint(rrPts(-12, -10, 110, 22, 6, .3), { wash: '#C9CED2', ink: PAL.ink, sw: .9 });
      paint(ellPts(-14, 0, 24, 24, 12), { wash: '#C9CED2', ink: PAL.ink, sw: .9 });
      pop();
    },
  };
  function gift(kind, x, y, s, t, extra) {
    boilSeed('gift ' + kind);
    push(); translate(x, y); scale(s); GIFTS[kind](t, extra); pop();
    if (kind === 'candle' && s > .6) glow(x, y - 262 * s, 90 * s, '#FFB050', .55 + .1 * Math.sin(t * 9));
    if (kind === 'keyring') letter('JR', x, y - 130 * s, 66 * s, '#E8C9A0', { font: SB(66 * s), ink: false });
  }
  function priceTag(x, y, txt, k) {               // a paper tag with the price, popped in on k
    if (k <= 0) return;
    boilSeed('tag ' + txt);
    const p = backOut(clamp(k)), sw = Math.sin(k * 10) * .08 * (1 - clamp(k));
    push(); translate(x, y); rotate(.18 + sw); scale(p);
    paint([[-20, -55], [165, -55], [190, 0], [165, 55], [-20, 55]], { wash: '#FFF6E2', ink: PAL.ink, sw: 1.1 });
    paint(ellPts(165, 0, 9, 9, 10), { wash: null, ink: PAL.ink, sw: .8 });
    pop();
    letter(txt, x + 68 * p, y + 14 * p, 64 * p, '#2A2326', { font: SB(64 * p), ink: false, rot: .18 });
  }

  // ---------- A: no money ----------
  function shotHook(t, lt, dur) {
    camBegin(540, 1180, 1.12 + .015 * lt);
    paper('#E3E6E6'); floor('#D2D6D4');
    giftBox(250, GROUND, 1.25, true);
    const X = 600, U = 32;
    const m = act(lt, [[0, 'confused', { lookX: -.9, lookY: .3, emote: '?' }], [2.3, 'surprised', { lookX: .7, lookY: -.3 }], [3.3, 'nervous', { emote: 'sweat', lookX: .6 }], [4.6, 'idea'], [5.6, 'excited']]);
    const hop = jump(lt, 5.8, 6.5, 3);
    const aR = kf(lt, [[0, .1], [2.0, .1], [2.4, .9], [4.4, .9], [4.8, .3]], ease);
    const wallet = (u, sw) => {                      // an open, empty wallet
      push(); rotate(-aR + .1);
      paint(rrPts(-.4 * u, -1.6 * u, 3.6 * u, 2.4 * u, .3 * u, .3), { wash: '#7B5236', ink: PAL.ink, sw: sw * .8 });
      paint(rrPts(-.1 * u, -1.3 * u, 3 * u, 1.2 * u, .2 * u, .2), { wash: '#5E3D27', ink: null });
      pop();
    };
    const dy = (m.dy || 0) + hop.dy;
    tam(X, GROUND, U, { ...m, dy, sq: (m.sq || 0) + hop.sq, aR, aL: lt > 5.6 ? 1.1 + .3 * Math.sin(lt * 11) : .2, armR: lt < 4.9 ? wallet : null, boilKey: 'tA' });
    const k = seg(lt, 2.6, 4.2);                     // the moth flutters out of the wallet
    if (k > 0 && k < 1) {
      const [wx, wy] = tipR(X, GROUND, U, aR, dy);
      const [mx, my] = arcPt([wx, wy - 30], [wx - 260, wy - 420], 120, easeOut(k));
      boilSeed('moth');
      const f = Math.abs(Math.sin(lt * 26));
      for (const sd of [-1, 1]) paint(ellPts(mx + sd * 40 * f, my, 44 * f + 6, 28, 12, .3, sd * .4), { wash: '#B7AFA4', washOp: 255 * (1 - seg(k, .8, 1)), ink: PAL.ink, sw: .6 });
      paint(ellPts(mx, my, 10, 24, 8), { wash: '#6F665D', ink: null });
      for (let i = 0; i < 3; i++) paint(ellPts(wx + 30 + hash(i) * 60, wy - 20 - k * 120 * (1 + i * .3), 5, 5, 6), { wash: '#C9C0B4', washOp: 200 * (1 - k), ink: null });
    }
    for (let i = 0; i < 4; i++) sparkle(180 + i * 50 + hash(i + 2) * 40, GROUND - 260 - hash(i + 9) * 80, 30, seg(lt, 5.9 + i * .2, 6.6 + i * .2));
    const eye = toScreen(X, GROUND - 6 * U);
    camEnd();
    if (lt < .45) iris(...eye, lerp(0, 2600, easeIn(lt / .45)));
    boilSeed('transition'); if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, ['#F28BA8', '#F6C5D2']);
  }

  // ---------- B and C: the gift rooms ----------
  // cfg: colours, the accessory that lands in the intro, the gifts with their price and Tamborcito's reaction
  function giftRoom(cfg) {
    return (t, lt, dur) => {
      camBegin(540, 1250 + 10 * Math.sin(lt * .4), 1.12 + .004 * lt);
      paper(cfg.bg); floor(cfg.floor); shelf(cfg.shelf); pedestal(cfg.ped);
      const S = cfg.slots, SL = 3.7;
      // gifts: drop onto the pedestal, then fly up to the shelf when the next one comes
      cfg.gifts.forEach((g, i) => {
        const s0 = S[i], fly = seg(lt, s0 + SL, s0 + SL + .5);
        if (lt < s0 + .25) return;
        if (fly >= 1) { const b = spring(lt, s0 + SL + .5, 6, 14) * .06; gift(g.kind, SHELF_X[i], SHELF_Y, .42 * (1 + b), t); return; }
        if (fly > 0) { const [x, y] = arcPt(HERO, [SHELF_X[i], SHELF_Y], 160, ease(fly)); gift(g.kind, x, y, lerp(1, .42, ease(fly)), t); return; }
        const d = easeIn(seg(lt, s0 + .25, s0 + .7)), land = lt > s0 + .7;
        const sq = land ? spring(lt, s0 + .7, 7, 16) * .18 : 0;
        push(); translate(HERO[0], HERO[1] + (d - 1) * 1100); scale(1 + sq, 1 - sq); gift(g.kind, 0, 0, 1, t); pop();
        if (land) { boilSeed('dust' + i); const k = seg(lt, s0 + .7, s0 + 1.1); if (k < 1) for (const sd of [-1, 1]) paint(ellPts(HERO[0] + sd * (130 + 60 * k), HERO[1] - 10, 22 * (1 - k), 10 * (1 - k), 8), { wash: '#FFFFFF', washOp: 200, ink: null }); }
        priceTag(HERO[0] + 100, HERO[1] - 320, g.price, seg(lt, s0 + 1.0, s0 + 1.45) + (lt > s0 + 1.45 ? 1 : 0));
      });
      // Tamborcito: the accessory lands, then he reacts to each gift
      const keys = [[0, 'happy', { lookX: .3 }], [cfg.land, 'surprised', { lookY: -.6 }], [cfg.land + .55, cfg.introMood]];
      cfg.gifts.forEach((g, i) => keys.push([S[i] + .75, g.mood, { lookX: .8, lookY: -.3, ...(g.over || {}) }]));
      keys.push([S[3] + SL + .3, 'proud', { lookX: .2, lookY: -.6 }]);
      const m = act(lt, keys);
      const drop = easeIn(seg(lt, cfg.land - .45, cfg.land)), landed = lt > cfg.land;
      const point = cfg.gifts.some((g, i) => lt > S[i] + .6 && lt < S[i] + 1.6);
      const aR = point ? 1.0 : (lt > S[3] + SL + .3 ? .9 + .25 * Math.sin(lt * 7) : .25);
      tam(250, GROUND, 27, { ...m, aR, boilKey: cfg.key, draw: landed ? cfg.acc : null, stick: true });
      if (!landed && lt > cfg.land - .45) { boilSeed('acc-fall'); push(); translate(250, GROUND + lerp(-900, 0, drop)); cfg.acc(27, 1.1); pop(); }
      camEnd();
      flushLetters();
      boilSeed('transition');
      if (lt < .3) brushWipe(.5 + lt / .6, cfg.wipeIn);
      if (cfg.wipeOut && lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, cfg.wipeOut);
    };
  }
  const forHer = giftRoom({
    key: 'tB', bg: '#FBE3E8', floor: '#F2CBD4', shelf: '#E8B4A0', ped: '#F7D1DA', land: .75, introMood: 'shy', acc: pinkBow,
    slots: [2.2, 5.9, 9.6, 13.3], wipeIn: ['#F28BA8', '#F6C5D2'], wipeOut: ['#7FA7C9', '#BFD5E6'],
    gifts: [
      { kind: 'candle', price: '$10', mood: 'love' },
      { kind: 'mug', price: '$12', mood: 'happy' },
      { kind: 'masks', price: '$8', mood: 'playful' },
      { kind: 'plant', price: '$6', mood: 'hopeful' },
    ],
  });
  const forHim = giftRoom({
    key: 'tC', bg: '#E2ECF0', floor: '#C9D9DF', shelf: '#B88A62', ped: '#CFE0E6', land: .75, introMood: 'cool', acc: bowTie,
    slots: [2.0, 5.9, 9.6, 13.3], wipeIn: ['#7FA7C9', '#BFD5E6'], wipeOut: ['#F2C46B', '#F7E3B5'],
    gifts: [
      { kind: 'socks', price: '$8', mood: 'laugh' },
      { kind: 'thermos', price: '$15', mood: 'happy' },
      { kind: 'beard', price: '$15', mood: 'smug' },
      { kind: 'keyring', price: '$10', mood: 'proud' },
    ],
  });

  // ---------- D: the handwritten letter ----------
  function shotLetter(t, lt, dur) {
    if (lt < 3.8) {                                    // close-up: a pencil writes a letter and draws a heart
      camBegin(540, 1060, 1.0 + .02 * lt);
      paper('#F3E2C7');
      boilSeed('desk'); paint(rectPts(-200, 600, W + 400, 1500, 1), { wash: '#C99A6B', ink: null });
      boilSeed('sheet'); push(); translate(540, 1080); rotate(-.04);
      paint(rectPts(-330, -430, 660, 860, .8), { wash: '#FFFBF2', ink: PAL.ink, sw: 1.2 });
      pop();
      const L = [[300, 820, 760], [300, 920, 720], [300, 1020, 650]];
      let tip = [790, 600];
      L.forEach(([x0, y, x1], j) => {
        const k = seg(lt, .8 + j * .7, 1.45 + j * .7); if (k <= 0) return;
        const n = Math.max(2, Math.round(28 * k)), P = [];
        for (let i = 0; i < n; i++) { const xx = lerp(x0, lerp(x0, x1, k), i / (n - 1)); P.push([xx, y + 10 * Math.sin(xx * .09 + j) + 5 * Math.sin(xx * .23)]); }
        boilSeed('line' + j); inkLine(P, 1.6, '#3B3438', 'ink', .5);
        if (k < 1) tip = P[P.length - 1];
      });
      const hk = seg(lt, 2.9, 3.4);                     // the heart, drawn last
      if (hk > 0) { boilSeed('heart'); const P = heartPts(540, 1190, 70).slice(0, Math.max(3, Math.round(heartPts(540, 1190, 70).length * hk))); inkLine(P, 2.2, '#E0607F', 'ink', .4); if (hk < 1) tip = P[P.length - 1]; if (hk >= 1) paint(heartPts(540, 1190, 70), { wash: '#F06A7E', washOp: 230, ink: null }); }
      if (lt < .8) tip = [lerp(900, 300, ease(seg(lt, .2, .8))), lerp(560, 820, ease(seg(lt, .2, .8)))];
      if (lt > 3.4) tip = [lerp(540, 980, easeIn(seg(lt, 3.4, 3.8))), lerp(1190, 500, easeIn(seg(lt, 3.4, 3.8)))];
      boilSeed('pencil');                              // a pencil, held from off frame
      push(); translate(...tip); rotate(-.75);
      paint([[0, 0], [40, -16], [40, 16]], { wash: '#F3D7AE', ink: PAL.ink, sw: 1 });
      paint([[0, 0], [14, -6], [14, 6]], { wash: '#3B3438', ink: null });
      paint(rectPts(40, -18, 520, 36, .4), { wash: '#F5C342', ink: PAL.ink, sw: 1 });
      paint(rectPts(560, -18, 50, 36, .3), { wash: '#F28BA8', ink: PAL.ink, sw: 1 });
      pop();
      camEnd();
      boilSeed('transition'); if (lt < .3) brushWipe(.5 + lt / .6, ['#F2C46B', '#F7E3B5']);
      if (lt > 3.65) brushWipe((lt - 3.65) / .3, ['#F06A7E', '#F7E3B5']);
      return;
    }
    const l2 = lt - 3.8;                               // wide: the envelope goes onto the closed gift box
    camBegin(540, 1200, 1.15 + .012 * l2);
    paper('#FBEBD6'); floor('#EFD4B0');
    if (l2 < .15) brushWipe(.5 + (l2 + .15) / .3, ['#F06A7E', '#F7E3B5']);
    const BX = 760; giftBox(BX, GROUND, 1.5, false, { k: 'D' });
    const m = act(l2, [[0, 'happy', { lookX: .8 }], [1.6, 'love'], [2.8, 'proud', { lookX: .5 }], [3.6, 'love']]);
    const aR = kf(l2, [[0, .4], [.4, 1.3], [.75, -.2], [1.2, .3]], ease);
    const env = (u, sw, x, y, s) => {
      boilSeed('envelope'); push(); translate(x, y); scale(s); rotate(-.15);
      paint(rectPts(-90, -58, 180, 116, .5), { wash: '#FFFBF2', ink: PAL.ink, sw: 1.1 });
      inkLine([[-90, -58], [0, 10], [90, -58]], 1, PAL.ink, 'ink', 0);
      paint(heartPts(0, 8, 22), { wash: '#E0607F', ink: null });
      pop();
    };
    const X = 300, U = 29, hasEnv = l2 < .68;
    tam(X, GROUND, U, { ...m, aR, aL: .3, boilKey: 'tD', armR: hasEnv ? (u, sw) => env(u, sw, 1.5 * u, 0, .9) : null });
    if (!hasEnv) {
      const [hx, hy] = tipR(X, GROUND, U, -.2, m.dy || 0), k = seg(l2, .68, 1.3);
      const [ex, ey] = arcPt([hx + 40, hy], [BX, GROUND - 1.5 * 170 - 70], 260, easeOut(k));
      env(U, 1, ex, ey, lerp(.9, 1, k));
      const land = l2 > 1.3 ? spring(l2, 1.3, 7, 16) : 0;
      for (let i = 0; i < 7; i++) {                    // hearts burst from the box
        const hk = seg(l2, 1.35 + i * .08, 2.6 + i * .08); if (hk <= 0 || hk >= 1) continue;
        boilSeed('bh' + i); const a = -Math.PI / 2 + (i - 3) * .35;
        paint(heartPts(BX + Math.cos(a) * 380 * easeOut(hk), GROUND - 330 + Math.sin(a) * 420 * easeOut(hk), 30 * (1 - hk * .3)), { wash: i % 2 ? '#F06A7E' : '#F28BA8', washOp: 255 * (1 - hk * hk), ink: null });
      }
      if (land) {}
    }
    const at = toScreen(BX, GROUND - 200);
    camEnd();
    if (lt > dur - .55) iris(...at, lerp(2600, 0, easeIn(seg(lt, dur - .55, dur - .02))));
  }

  // ---------- E: end card ----------
  function shotEnd(t, lt, dur) {
    camBegin(540, 960, 1);
    paper('#F7F5F2');
    boilSeed('rings');
    for (let i = 0; i < 3; i++) { const r = 330 + i * 70 + 12 * Math.sin(lt * 2 + i); inkLine(ellPts(540, 640, r, r, 48).concat([[540 + r, 640]]), .5, '#E2D3B0', 'inkfine', .9); }
    giftBox(760, 1640, .9, false, { k: 'E' });
    const m = act(lt, [[0, 'happy'], [1.8, 'love'], [3.4, 'proud']]); m.emote = null;
    tam(400, 1640, 20, { ...m, aR: 1.2 + .4 * Math.sin(lt * 10), boilKey: 'tE' });
    camEnd();
    if (lt < .45) iris(540, 1400, lerp(0, 2600, easeIn(lt / .45)));
    letter('', 540, 640, 620, '#0F0F0F', { img: 'brandlogo', pop: seg(lt, .4, .85), screen: true, ink: false });
    letter('Regalos que enamoran', 540, 1090, 76, '#0F0F0F', { font: SB(76), pop: seg(lt, 1.0, 1.35), screen: true, ink: false });
    letter('por menos de $20', 540, 1185, 76, '#B08D4E', { font: SB(76), pop: seg(lt, 1.3, 1.65), screen: true, ink: false });
    letter('Guárdalo y síguenos*', 540, 1315, 64, '#0F0F0F', { font: `italic 400 64px "PlayfairIt", serif`, pop: seg(lt, 2.2, 2.6), screen: true, ink: false });
    flushLetters();
    if (lt > dur - .6) flash(easeIn(seg(lt, dur - .6, dur)), '#F7F5F2');
  }

  shots([[0, shotHook], [7.6, forHer], [25.4, forHim], [43.2, shotLetter], [52.6, shotEnd]]);
})();

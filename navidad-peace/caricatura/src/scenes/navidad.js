// navidad.js: "PEACE ✌️" — vertical 1080×1920, 7 s seamless loop.
// A cartoon girl (the user's character: long brown hair with golden ends, light-blue strapless top,
// black flared pants, white sneakers, gold necklace, gold phone) films a mirror selfie for her Christmas blog,
// raises a peace sign, winks and smiles, then lowers the hand back to the pocket so the loop closes.
(() => {
  const C = {
    bg: '#F5C443', bgLt: '#FBE08C', stripe: '#FFF6DA',
    skin: '#EBAA7E', skinDk: '#CF8A5F', skinLt: '#F5C29C',
    hair: '#5A3828', hairMd: '#7A4C31', hairLt: '#B9773A', gold: '#D9A24E',
    top: '#A8C2EC', topDk: '#829FD4', pants: '#3A3644', pantsDk: '#2A2732',
    shoe: '#F7F2EA', shoeDk: '#D9D2C8', phone: '#C99A5C', phoneDk: '#9C7344', lens: '#2F2A2E',
    lips: '#D46E7B', iris: '#7E8C3C', neck: '#D9A84E', red: '#E0574E', green: '#4FAE72', blue: '#6E9BE0', pink: '#EE8DB4',
  };
  const NECK = [540, 610];                        // head pivot
  const SH_L = [418, 712], SH_R = [664, 712];     // shoulders (viewer's left / right)

  // 2-bone IK: elbow for shoulder s → hand h with lengths a, b; bend = +1/-1 picks the side
  function ik(s, h, a, b, bend) {
    const dx = h[0] - s[0], dy = h[1] - s[1], d = clamp(Math.hypot(dx, dy), 1, a + b - 1);
    const base = Math.atan2(dy, dx), cosA = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1);
    const ang = base + bend * Math.acos(cosA);
    return [s[0] + Math.cos(ang) * a, s[1] + Math.sin(ang) * a];
  }
  const rotP = (p, c, a) => { const s = Math.sin(a), co = Math.cos(a), x = p[0] - c[0], y = p[1] - c[1]; return [c[0] + x * co - y * s, c[1] + x * s + y * co]; };

  // ---------- background ----------
  function background(t) {
    boilSeed('bg');
    paint(rectPts(-100, -100, W + 200, H + 200), { wash: C.bg, ink: null });
    paint(ellPts(540, 900, 520, 900, 40), { fill: C.bgLt, fillOp: 200, bleed: .25, tex: .3, border: .1, ink: null });
    boilSeed('stripes');
    for (let i = 0; i < 26; i++) {
      const x = 20 + i * 41 + (hash(i) - .5) * 18, w = 2 + hash(i + 7) * 5;
      const a = 70 + 110 * (.5 + .5 * Math.sin(TAU * (t / DUR + hash(i + 3)) + x * .01));
      paint(rectPts(x, -40, w, H + 80), { wash: C.stripe, washOp: a, ink: null });
    }
    // floor glow + shadow
    boilSeed('floor');
    paint(ellPts(540, 1740, 330, 70, 30), { fill: '#FFF1BF', fillOp: 170, bleed: .2, tex: .3, ink: null });
    paint(ellPts(545, 1735, 190, 26, 24), { fill: '#B48A2E', fillOp: 90, bleed: .2, tex: .3, ink: null });
  }
  function snowflake(x, y, r, a, k) {
    const col = C.stripe;
    for (let i = 0; i < 6; i++) {
      const ang = a + i * TAU / 6, d = [Math.cos(ang), Math.sin(ang)], e = [x + d[0] * r, y + d[1] * r];
      inkLine([[x, y], e], 1.6, col, 'ink', 0);
      for (const f of [.45, .7]) {
        const m = [x + d[0] * r * f, y + d[1] * r * f], br = r * .28 * (1.1 - f * .5);
        for (const sd of [-1, 1]) { const b = ang + sd * .8; inkLine([m, [m[0] + Math.cos(b) * br, m[1] + Math.sin(b) * br]], 1.3, col, 'ink', 0); }
      }
    }
    glow(x, y, r * 1.1, '#FFF4D0', .5 + .4 * k);
  }
  function sparkles(t) {
    for (let i = 0; i < 26; i++) {
      boilSeed('sp' + i);
      const x = 40 + hash(i * 3.1) * 1000, y = 60 + hash(i * 5.7) * 1780;
      if (Math.abs(x - 540) < 230 && y > 300 && y < 1720) continue;      // keep the character clean
      const n = 1 + Math.floor(hash(i + 11) * 3), k = Math.pow(Math.max(0, Math.sin(TAU * (n * t / DUR + hash(i + 2)))), 3);
      const r = (10 + hash(i + 5) * 18) * (.4 + .6 * k);
      glow(x, y, r * 3.2, '#FFF6D8', k * .9);
      paint(starPts(x, y, r, .22, 4), { wash: '#FFFBEE', washOp: 230 * k, ink: null });
    }
    // drifting golden dust: rises a whole number of screens per loop
    for (let i = 0; i < 40; i++) {
      boilSeed('dust' + i);
      const sp = 1 + Math.floor(hash(i + 40) * 2), y = ((hash(i * 9.3) * H - sp * H * t / DUR) % H + H) % H;
      const x = hash(i * 2.9) * W + 18 * Math.sin(TAU * (2 * t / DUR + hash(i)));
      if (Math.abs(x - 540) < 200 && y > 320 && y < 1700) continue;
      paint(ellPts(x, y, 4 + hash(i + 1) * 5, 4 + hash(i + 1) * 5, 10), { wash: '#FFE9A6', washOp: 200, ink: null });
      glow(x, y, 26, '#FFD77A', .5);
    }
  }
  function lights(t) {
    boilSeed('cord');
    const cord = []; for (let i = 0; i <= 12; i++) { const u = i / 12; cord.push([-20 + u * (W + 40), 120 + 120 * Math.sin(Math.PI * u) - 30 * Math.sin(TAU * u)]); }
    inkLine(cord, 1.4, '#3E5B36', 'ink', .6);
    const cols = [C.red, C.green, C.gold, C.blue, C.pink];
    for (let i = 1; i < 12; i++) {
      boilSeed('bulb' + i);
      const [x, y] = cord[i], on = .55 + .45 * Math.sin(TAU * (2 * t / DUR) + i * 1.3);
      glow(x, y + 26, 70, cols[i % 5], on * .9);
      paint(ellPts(x, y + 26, 11, 17, 14, 0, 0), { wash: mixCol(cols[i % 5], '#FFFFFF', .25 * on), ink: PAL.ink, sw: .6 });
      paint(rectPts(x - 6, y + 4, 12, 9), { wash: '#6B6458', ink: null });
    }
  }

  // ---------- the character ----------
  function hairBack(sw, swing) {
    boilSeed('hairback');
    const s = swing;
    const P = [[540, 318], [640, 335], [690, 420], [700, 560], [690, 700], [700, 820 + s * .3], [672 + s * .4, 880],
               [640, 760], [630, 640], [450, 640], [430, 760], [410, 900], [392 + s, 1010], [362 + s * 1.2, 1040],
               [356 + s * .8, 930], [372, 760], [380, 560], [392, 420], [440, 335]];
    paint(through(P, 5), { wash: C.hair, ink: PAL.ink, sw, curv: 0 });
    // golden ends (balayage) on the long left side and the right side
    paint(through([[392, 760], [432, 770], [424, 900], [400 + s, 1010], [362 + s * 1.2, 1040], [356 + s * .8, 930], [370, 800]], 5), { wash: C.hairLt, ink: null });
    paint(through([[640, 740], [692, 745], [700, 820 + s * .3], [672 + s * .4, 880], [645, 800]], 5), { wash: C.hairLt, ink: null });
    for (let i = 0; i < 5; i++) inkLine([[380 + i * 10, 600 + i * 20], [385 + i * 9 + s * .5, 820], [372 + i * 10 + s * .9, 980 - i * 25]], .7, C.hairMd, 'inkfine', .5);
  }
  function hairFront(sw, swing) {
    boilSeed('hairfront');
    // crown with a middle part, and two locks framing the face
    paint(through([[540, 322], [608, 334], [650, 380], [662, 450], [650, 520], [628, 460], [600, 400], [548, 372], [540, 360],
                   [532, 372], [478, 400], [450, 460], [430, 540], [418, 460], [428, 380], [470, 334]], 5), { wash: C.hair, ink: PAL.ink, sw, curv: 0 });
    paint(through([[430, 540], [452, 470], [470, 560], [456, 680], [440 + swing * .5, 790], [418 + swing * .6, 820], [420, 700]], 5), { wash: C.hairMd, ink: PAL.ink, sw: sw * .8 });
    paint(through([[440, 700], [458, 690], [446 + swing * .5, 790], [420 + swing * .6, 820], [425, 760]], 5), { wash: C.hairLt, ink: null });
    inkLine([[540, 362], [532, 340]], .8, PAL.ink, 'inkfine', 0);
    inkLine([[600, 360], [640, 420], [650, 480]], .6, C.hairLt, 'inkfine', .6);
    inkLine([[480, 360], [446, 420], [438, 480]], .6, C.hairLt, 'inkfine', .6);
  }
  function eye(cx, cy, sd, sw, o) {
    const close = clamp(o.close), look = o.look || [0, 0];
    if (close > .85) {                                      // a happy closed arc with lashes
      inkLine([[cx - 30, cy + 2], [cx, cy + 12], [cx + 30, cy + 2]], 2.2, PAL.ink, 'ink', .6);
      inkLine([[cx + sd * 30, cy + 2], [cx + sd * 42, cy - 6]], 1.6, PAL.ink, 'ink', 0);
      inkLine([[cx + sd * 22, cy + 8], [cx + sd * 32, cy + 2]], 1.2, PAL.ink, 'ink', 0);
      return;
    }
    const h = 24 * (1 - close);
    const top = [[cx - 36, cy + 4], [cx - 16, cy - h], [cx + 16, cy - h - 2], [cx + 36, cy + 1]];
    const bot = [[cx + 36, cy + 1], [cx + 12, cy + h * .8], [cx - 16, cy + h * .75], [cx - 36, cy + 4]];
    const shape = through(top.concat(bot.slice(1)), 4);
    paint(shape, { wash: '#FFF8EE', ink: null });
    if (h > 5) {
      const ix = cx + look[0] * 8, iy = cy + look[1] * 4;
      push(); paint(ellPts(ix, iy, 17, Math.min(19, h * .9), 18), { wash: C.iris, ink: PAL.ink, sw: .5 });
      paint(ellPts(ix, iy, 8, Math.min(9, h * .45), 12), { wash: '#3B2A22', ink: null });
      paint(ellPts(ix - 5, iy - 5, 3.5, 3.5, 8), { wash: '#FFFDF6', ink: null }); pop();
    }
    inkLine(through(top, 4), 2.4, PAL.ink, 'ink', .5);              // heavy upper lid line
    inkLine([[cx + sd * 36, cy + 1], [cx + sd * 48, cy - 10]], 2, PAL.ink, 'ink', 0);   // winged lash
    inkLine([[cx + sd * 24, cy - h - 1], [cx + sd * 34, cy - h - 10]], 1.2, PAL.ink, 'ink', 0);
    inkLine(through(bot, 4), .6, C.skinDk, 'inkfine', .5);
  }
  function head(sw, o) {
    const cx = 540, cy = 470;
    boilSeed('neck');
    paint([[512, 560], [568, 560], [574, 650], [506, 650]], { wash: C.skin, ink: PAL.ink, sw: sw * .8 });
    paint([[512, 590], [568, 590], [566, 620], [514, 612]], { wash: C.skinDk, washOp: 140, ink: null });
    boilSeed('face');
    const face = through([[cx, 340], [cx + 82, 360], [cx + 106, 440], [cx + 96, 520], [cx + 56, 580], [cx, 602], [cx - 56, 580], [cx - 96, 520], [cx - 106, 440], [cx - 82, 360]].concat([[cx, 340]]), 5);
    paint(face, { wash: C.skin, ink: PAL.ink, sw, curv: 0 });
    // ears + studs
    for (const sd of [-1, 1]) { paint(ellPts(cx + sd * 106, 478, 12, 22, 12), { wash: C.skin, ink: PAL.ink, sw: sw * .7 }); paint(ellPts(cx + sd * 108, 496, 4, 4, 8), { wash: '#FFF4D8', ink: null }); }
    // cheeks
    for (const sd of [-1, 1]) paint(ellPts(cx + sd * 58, 520, 26, 14, 14), { wash: '#E88E7E', washOp: 90 + 70 * o.smile, ink: null });
    boilSeed('brows');
    const bl = o.browL || 0, br = o.browR || 0;
    paint(ribbon([[cx - 78, 428 - bl], [cx - 52, 412 - bl], [cx - 22, 418 - bl]], 7, 12), { wash: C.hair, ink: null });
    paint(ribbon([[cx + 22, 418 - br], [cx + 52, 412 - br], [cx + 78, 428 - br]], 12, 7), { wash: C.hair, ink: null });
    boilSeed('eyes');
    eye(cx - 50, 458, -1, sw, { close: o.winkL, look: o.look });
    eye(cx + 50, 458, 1, sw, { close: o.winkR, look: o.look });
    boilSeed('nose');
    inkLine([[cx - 2, 500], [cx - 7, 514], [cx + 3, 520]], 1, C.skinDk, 'ink', .5);
    boilSeed('mouth');
    const sm = o.smile, w = 30 + 6 * sm, up = 6 * sm;
    paint(through([[cx - w, 552 - up], [cx - 12, 544], [cx, 548], [cx + 12, 544], [cx + w, 552 - up], [cx + 12, 566 + 3 * sm], [cx - 12, 566 + 3 * sm]].concat([[cx - w, 552 - up]]), 4),
      { wash: C.lips, ink: PAL.ink, sw: .7, curv: 0 });
    inkLine([[cx - w + 2, 552 - up], [cx, 556 + 2 * sm], [cx + w - 2, 552 - up]], 1.1, '#8E3E48', 'ink', .5);
    if (sm > .5) paint(through([[cx - w + 8, 553 - up], [cx, 557 + 2 * sm], [cx + w - 8, 553 - up], [cx, 554]], 3), { wash: '#FFF6EC', washOp: 255 * (sm - .5) * 2, ink: null });
    paint(ellPts(cx - 8, 560, 7, 3, 8), { wash: '#F3A5AE', washOp: 200, ink: null });
  }
  function torso(sw, breath) {
    boilSeed('shoulders');
    paint(through([[506, 640], [574, 640], [640, 690], [680, 730], [672, 800], [408, 800], [400, 730], [440, 690]], 4), { wash: C.skin, ink: PAL.ink, sw, curv: 0 });
    inkLine([[480, 668], [520, 676]], .7, C.skinDk, 'inkfine', .4); inkLine([[600, 676], [560, 668]], .7, C.skinDk, 'inkfine', .4);
    boilSeed('necklace');
    inkLine([[500, 650], [540, 710], [580, 650]], 1.1, C.neck, 'ink', .6);
    paint(ellPts(540, 718, 7, 9, 10), { wash: C.neck, ink: PAL.ink, sw: .5 });
    glow(540, 716, 22, '#FFE9A0', .6);
    boilSeed('top');
    const b = breath * 6;
    const top = through([[412, 772 - b], [470, 760 - b], [540, 770 - b], [612, 760 - b], [670, 772 - b], [672, 850], [640, 940], [646, 1020], [540, 1032], [434, 1020], [440, 940], [410, 850]].concat([[412, 772 - b]]), 4);
    paint(top, { wash: C.top, ink: PAL.ink, sw, curv: 0 });
    for (const y of [880, 925, 970]) inkLine([[440, y], [500, y + 8], [580, y + 4], [640, y - 6]], .8, C.topDk, 'inkfine', .6);
    paint(through([[440, 800], [500, 790], [530, 840], [470, 850]], 3), { wash: '#C6D8F4', washOp: 150, ink: null });
  }
  function legs(sw) {
    boilSeed('pants');
    const P = through([[436, 1010], [644, 1010], [712, 1090], [738, 1200], [712, 1330], [668, 1460], [690, 1600], [716, 1700],
                       [580, 1712], [566, 1560], [554, 1390], [540, 1310], [526, 1390], [514, 1560], [500, 1700], [364, 1700],
                       [392, 1600], [412, 1460], [368, 1330], [342, 1200], [368, 1090]].concat([[436, 1010]]), 4);
    paint(P, { wash: C.pants, ink: PAL.ink, sw, curv: 0 });
    inkLine([[540, 1120], [540, 1300]], 1, C.pantsDk, 'ink', 0);
    for (let i = 0; i < 6; i++) { const x = 400 + i * 52; inkLine([[x, 1060], [x + (i < 3 ? 10 : -10), 1400], [x + (i < 3 ? -12 : 12), 1690]], .5, '#4C4757', 'inkfine', .6); }
    boilSeed('shoes');
    paint(rrPts(394, 1690, 110, 46, 22), { wash: C.shoe, ink: PAL.ink, sw: sw * .9 });
    paint(rrPts(578, 1700, 120, 48, 22), { wash: C.shoe, ink: PAL.ink, sw: sw * .9 });
    inkLine([[400, 1724], [500, 1724]], .7, C.shoeDk, 'inkfine', 0); inkLine([[584, 1735], [694, 1735]], .7, C.shoeDk, 'inkfine', 0);
  }
  function arm(s, e, h, sw) {
    const m1 = [lerp(s[0], e[0], .5), lerp(s[1], e[1], .5)], m2 = [lerp(e[0], h[0], .5), lerp(e[1], h[1], .5)];
    paint(ribbon([[s[0], s[1] - 6], m1, e], 70, 50), { wash: C.skin, ink: PAL.ink, sw, curv: 0 });
    paint(ellPts(s[0], s[1] + 10, 34, 36, 18), { wash: C.skin, ink: null });
    paint(ellPts(e[0], e[1], 26, 26, 16), { wash: C.skin, ink: PAL.ink, sw });
    paint(ribbon([e, m2, h], 50, 38), { wash: C.skin, ink: PAL.ink, sw, curv: 0 });
    paint(ellPts(e[0], e[1], 22, 22, 16), { wash: C.skin, ink: null });
    inkLine([[e[0] - 6, e[1] - 4], [e[0] + 4, e[1] + 6]], .7, C.skinDk, 'inkfine', 0);
  }
  function phoneArm(sw, o) {
    const h = [598 + o.px, 668 + o.py];
    const e = [742 + o.px * .4, 900 + o.py * .3];
    boilSeed('armR');
    arm(SH_R, e, h, sw);
    boilSeed('phone');
    push(); translate(h[0] + 6, h[1] - 72); rotate(o.pr);
    paint(rrPts(-40, -78, 80, 150, 16), { wash: C.phone, ink: PAL.ink, sw });
    paint(rrPts(-34, -72, 68, 138, 12), { wash: mixCol(C.phone, '#FFE7B5', .25), ink: null });
    paint(rrPts(-30, -68, 40, 44, 10), { wash: C.phoneDk, ink: PAL.ink, sw: .6 });
    for (const [lx, ly] of [[-19, -57], [-19, -36], [-2, -47]]) paint(ellPts(lx, ly, 7.5, 7.5, 10), { wash: C.lens, ink: null });
    paint(ellPts(6, -62, 3, 3, 8), { wash: '#FFF2C8', ink: null });
    glow(18, -50, 40, '#FFF1C4', .35 + .3 * o.shine);
    pop();
    // fingers wrapped on the phone's back (we see them over the gold)
    boilSeed('handR');
    paint(ellPts(h[0] + 22, h[1] - 18, 34, 42, 16, 0, -.3), { wash: C.skin, ink: PAL.ink, sw: sw * .9 });
    for (let i = 0; i < 3; i++) paint(ribbon([[h[0] + 34, h[1] - 52 + i * 24], [h[0] - 12, h[1] - 60 + i * 24], [h[0] - 28, h[1] - 50 + i * 24]], 20, 15), { wash: C.skin, ink: PAL.ink, sw: sw * .7 });
    for (let i = 0; i < 3; i++) paint(ellPts(h[0] - 26, h[1] - 50 + i * 24, 6, 5, 8), { wash: '#F4D9D2', ink: null });
  }
  function freeArm(sw, k, peace, wig) {
    // k: 0 = hand on the hip pocket, 1 = peace sign beside the face
    const rest = [404, 1052], up = [326 + wig * 6, 440];
    const h = arcPt(rest, up, 90, k), hand = [h[0] - 40 * Math.sin(Math.PI * k), h[1]];
    const e = arcPt([318, 905], [262, 640], -40, k);
    boilSeed('armL');
    arm(SH_L, e, hand, sw);
    boilSeed('handL');
    if (k < .15) {                                     // hand tucked in the pocket: only the back of the hand shows
      paint(ellPts(hand[0] + 6, hand[1] + 2, 26, 20, 14, 0, .4), { wash: C.skin, ink: PAL.ink, sw: sw * .8 });
      inkLine([[hand[0] - 26, hand[1] + 18], [hand[0] + 40, hand[1] + 26]], 1.2, PAL.ink, 'ink', .4);   // pocket edge
      return;
    }
    // the peace hand, palm to camera, tilted a little
    push(); translate(hand[0], hand[1]); rotate(-.25 + wig * .06);
    const sp = peace;                                   // 0 fist → 1 fingers spread up
    const fing = (ang, len) => { const a = -Math.PI / 2 + ang; return [[0, -24], [Math.cos(a) * len * .5, -24 + Math.sin(a) * len * .5], [Math.cos(a) * len, -24 + Math.sin(a) * len]]; };
    for (const [ang, i] of [[-.28 * sp, 0], [.24 * sp, 1]]) {
      const L = lerp(30, 92, sp) - i * 4, F = fing(ang, L).map(([x, y]) => [x + (i ? 12 : -12), y]);
      paint(ribbon(F, 24, 19), { wash: C.skin, ink: PAL.ink, sw: sw * .8 });
      const tip = F[2]; paint(ellPts(tip[0], tip[1] + 6, 6.5, 8, 10), { wash: '#F7DCD6', ink: PAL.ink, sw: .4 });
    }
    paint(ellPts(0, 4, 38, 36, 18), { wash: C.skin, ink: PAL.ink, sw: sw * .9 });
    inkLine([[-22, -4], [-4, 14], [22, 6]], 1, PAL.ink, 'ink', .5);       // folded ring + pinky
    paint(ribbon([[30, 18], [10, 4], [-14, 2]], 20, 14), { wash: C.skin, ink: PAL.ink, sw: sw * .7 });  // thumb across
    pop();
  }

  function girl(t, o) {
    const sw = 1.5;
    push(); translate(540, 1720); scale(1 + o.breath * .004, 1 - o.breath * .003); translate(-540, -1720);
    // hair back + head rotate around the neck
    push(); translate(...NECK); rotate(o.tilt); scale(1.14); translate(-NECK[0], -NECK[1] + o.nod);
    hairBack(sw, o.swing);
    pop();
    legs(sw);
    torso(sw, o.breath);
    push(); translate(...NECK); rotate(o.tilt); scale(1.14); translate(-NECK[0], -NECK[1] + o.nod);
    head(sw, o);
    hairFront(sw, o.swing);
    pop();
    freeArm(sw, o.k, o.peace, o.wig);
    phoneArm(sw, o);
    pop();
  }

  // ---------- timing (7 s loop) ----------
  //  0.0–1.0  selfie: she films, the phone taps and tilts      1.0–1.25 anticipation (hand dips)
  //  1.25–1.9 the hand swings up on an arc into ✌️ (overshoot)  1.9–2.4  hold, smile grows
  //  2.45–3.2 wink (left eye) with a head tilt toward the ✌️    3.2–5.2  head bob + hair swing, ✌️ wiggles on beats
  //  5.2–6.3  holds ✌️ looking at the phone                     6.3–7.0  the hand goes back to the pocket → loop
  function shot(t) {
    background(t);
    lights(t);
    boilSeed('flakes');
    snowflake(140, 260, 92, TAU * t / DUR / 6, .5 + .5 * Math.sin(TAU * t / DUR));
    snowflake(950, 1350, 80, -TAU * t / DUR / 6, .5 + .5 * Math.cos(TAU * t / DUR));
    sparkles(t);
    const up = kf(t, [[0, 0], [1.0, 0], [1.25, -.06], [1.9, 1], [6.3, 1], [6.95, 0], [7, 0]], x => x);
    const k = t < 1.25 ? clamp(up) : t < 1.9 ? backOut(seg(t, 1.25, 1.9)) : t < 6.3 ? 1 : 1 - ease(seg(t, 6.3, 6.95));
    const peace = t < 1.5 ? 0 : t < 6.3 ? backOut(seg(t, 1.5, 1.85)) : 1 - ease(seg(t, 6.3, 6.6));
    const wink = kf(t, [[2.45, 0], [2.6, 1], [3.05, 1], [3.2, 0]]);
    const blink = Math.max(kf(t, [[5.6, 0], [5.66, 1], [5.74, 0]]), kf(t, [[0.4, 0], [0.46, 1], [0.54, 0]]));
    const smile = kf(t, [[0, .25], [1.6, .25], [2.3, 1], [5.6, 1], [6.6, .25], [7, .25]]);
    const beat = (1 - Math.cos(TAU * t / BEAT / 2)) * .5;
    const bob = seg(t, 3.0, 3.4) * (1 - seg(t, 5.0, 5.4));
    const tilt = -.05 * kf(t, [[2.3, 0], [2.6, 1], [3.2, 1], [3.6, 0]]) + .03 * Math.sin(TAU * t / DUR) + bob * .045 * Math.sin(TAU * t / (BEAT * 2));
    const swing = 14 * Math.sin(TAU * t / DUR - .9) + bob * 12 * Math.sin(TAU * t / (BEAT * 2) - 1.2) + 20 * spring(t, 1.9, 5, 12);
    const wig = (t > 3.2 && t < 5.2) ? Math.sin(TAU * (t - 3.2) / BEAT) : 0;
    const look = t < 2.3 || t > 5.2 ? [.7, .5] : [0, 0];
    girl(t, {
      k, peace, wig, tilt, swing, nod: bob * 5 * beat,
      breath: .5 - .5 * Math.cos(TAU * 2 * t / DUR),
      winkL: Math.max(wink, blink), winkR: blink, smile, look, browL: wink * 6,
      px: 6 * Math.sin(TAU * 2 * t / DUR) + 4 * Math.sin(TAU * 5 * t / DUR), py: 5 * Math.sin(TAU * 3 * t / DUR),
      pr: .05 * Math.sin(TAU * 2 * t / DUR + .5), shine: .5 + .5 * Math.sin(TAU * 3 * t / DUR),
    });
  }
  shots([[0, shot]]);
})();

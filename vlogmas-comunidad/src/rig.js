function rigPose(x, feet, BH, p = {}) {
  const k = BH / 1774, ph = p.ph || 0, amp = p.amp || 0, dir = p.dir ?? 1;
  const sn = Math.sin(ph);
  const bob = -16 * amp * Math.abs(sn) + (p.settle || 0) * 10;
  const lift = p.lift || 0, shake = p.shake || 0;
  const jig = shake ? boil(p.t || 0, 77, 1) * shake : 0;
  const D = Math.PI / 180;
  // brazos: base sosteniendo, balanceo al caminar, levantar el regalo, temblor
  const aLhold = (50 + 6 * sn * amp + 16 * lift + 5 * jig) * D;
  const aL = p.holdL === undefined ? aLhold : lerp((-4 + 4 * sn * amp) * D, aLhold, p.holdL);
  const aR = (50 - 6 * sn * amp + 16 * lift - 5 * jig) * D;
  const eL = [222, 640 + bob], eR = [650, 640 + bob], vL = [23, 175], vR = [-38, 195];
  const wL = [eL[0] + vL[0] * Math.cos(aL) + vL[1] * Math.sin(aL), eL[1] - vL[0] * Math.sin(aL) + vL[1] * Math.cos(aL)];
  const wR = [eR[0] + vR[0] * Math.cos(aR) - vR[1] * Math.sin(aR), eR[1] + vR[0] * Math.sin(aR) + vR[1] * Math.cos(aR)];
  const wLh = [eL[0] + vL[0] * Math.cos(aLhold) + vL[1] * Math.sin(aLhold), eL[1] - vL[0] * Math.sin(aLhold) + vL[1] * Math.cos(aLhold)];
  const gxi = (wLh[0] + wR[0]) / 2, gyi = (wLh[1] + wR[1]) / 2 + 22;
  const sway = (p.sway || 0) + .02 * sn * amp;
  const c = Math.cos(sway), s = Math.sin(sway);
  const toS = (px, py) => { const X = (px - 404) * k, Y = (py - 1774) * k; return [x + X * c - Y * s, feet + X * s + Y * c]; };
  const [gx, gy] = toS(gxi, gyi);
  // muñeca derecha: objetivo libre (saludo, beso) o la postura de sostener el regalo
  const rT = p.rT ? [p.rT[0], p.rT[1] + bob] : wR;
  return { prop: p.prop, x, feet, k, ph, amp, dir, bob, aL, aR, sway, sn, gx, gy, grot: sway + jig * .06, toS,
    rT, handRot: p.handRot || 0, handL: p.holdL === undefined ? 1 : p.holdL,
    eyeL: p.eyeL || 0, eyeR: p.eyeR || 0, pucker: p.pucker || 0 };
}

// mano pintada en el mismo estilo (silueta con trazo oscuro), en unidades de la ilustración
function drawHand(g, x, y, ang, spread = 1, flip = 1) {
  g.save(); g.translate(x, y); g.rotate(ang); g.scale(1, flip);
  const caps = [ // [x0,y0,x1,y1,grosor]
    [-14, 0, 40, 0, 50],                                   // palma
    [36, -19, 36 + 40, -19 - 7 * spread, 13], [38, -6, 38 + 47, -6 - 2 * spread, 13.5],
    [38, 7, 38 + 45, 7 + 3 * spread, 13.5], [34, 19, 34 + 35, 19 + 8 * spread, 12],
    [6, -22, 6 + 26, -22 - 22 * spread, 15],               // pulgar
  ];
  const path = () => { for (const [a, b, c, d, w] of caps) { g.lineWidth = w; g.beginPath(); g.moveTo(a, b); g.lineTo(c, d); g.stroke(); } };
  g.lineCap = "round"; g.strokeStyle = "#241614";
  g.save(); g.lineWidth = 0; for (const cp of caps) cp[4] += 7; path(); for (const cp of caps) cp[4] -= 7; g.restore();
  const grad = g.createLinearGradient(0, -30, 0, 30);
  grad.addColorStop(0, "#f7a066"); grad.addColorStop(.6, "#ee8c52"); grad.addColorStop(1, "#d8743f");
  g.strokeStyle = grad; path();
  g.strokeStyle = "rgba(150,70,35,.55)"; g.lineWidth = 1.6; g.lineCap = "round";
  for (const yy of [-12.5, .5, 13]) { g.beginPath(); g.moveTo(42, yy); g.lineTo(62, yy + (yy > 0 ? 1 : -1)); g.stroke(); }
  g.fillStyle = "rgba(255,210,170,.5)"; g.beginPath(); g.ellipse(14, -6, 12, 7, 0, 0, 7); g.fill(); // brillo
  g.restore();
}
// párpado que baja (parpadeo / guiño)
function drawLid(g, cx, cy, rx, ry, rot, c, ls = 1) {
  if (c <= .02) return;
  g.save(); g.translate(cx, cy); g.rotate(rot);
  g.save(); g.beginPath(); g.ellipse(0, 0, rx + 3, ry + 4, 0, 0, 7); g.clip();
  const yl = -ry - 5 * ls + (2 * ry + 7 * ls) * c;
  const gr = g.createLinearGradient(0, -ry, 0, yl);
  gr.addColorStop(0, "#c9744b"); gr.addColorStop(1, "#ee9660");
  g.fillStyle = gr; g.fillRect(-rx - 6, -ry - 8, 2 * rx + 12, yl + ry + 8);
  g.restore();
  g.strokeStyle = "#2a1712"; g.lineWidth = 4 * ls; g.lineCap = "round";
  const sag = 7 * c * ls;
  g.beginPath(); g.moveTo(-rx - 1, yl - 2 * c); g.quadraticCurveTo(0, yl + sag, rx + 1, yl - 2 * c); g.stroke();
  if (c > .8) { // pestañas del ojo cerrado
    g.lineWidth = 2.4 * ls;
    for (let i = -2; i <= 2; i++) { const px = i * rx * .38, py = yl + sag * (1 - (i / 3) ** 2) * .9; g.beginPath(); g.moveTo(px, py); g.lineTo(px + i * 2 * ls, py + 7 * ls); g.stroke(); }
  }
  g.restore();
}
function drawBritzy(P, shadow = 1) {
  const g = BZC.getContext("2d");
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
  g.imageSmoothingQuality = "high";
  g.translate(P.x, P.feet); g.rotate(P.sway); g.scale(P.k, P.k); g.translate(-404, -1774);
  const liftL = Math.max(0, P.sn) * P.amp, liftR = Math.max(0, -P.sn) * P.amp;
  const reach = 1 - P.bob / 814; // la pierna de apoyo se estira para que el pie no se despegue del suelo
  const leg = (im, px, lift, other) => {
    g.save(); g.translate(px, 960 + P.bob);
    g.transform(1, 0, .045 * lift * P.dir, reach - .05 * lift, 0, 0);
    g.translate(-px, -960); g.drawImage(im, 0, 0); g.restore();
  };
  g.save(); g.translate(0, 960 + P.bob); g.scale(1, reach); g.translate(0, -960); g.drawImage(IMG["rig-piernas-fondo"], 0, 0); g.restore();
  leg(IMG["rig-pierna-der"], 545, liftR, liftL);
  leg(IMG["rig-pierna-izq"], 330, liftL, liftR);
  g.drawImage(IMG["rig-cuerpo"], 0, P.bob);
  // cara: parpadeo / guiño y labios de beso
  const B = P.bob;
  drawLid(g, 429, 151 + B, 25, 12, .36, P.eyeL);
  drawLid(g, 514, 172 + B, 28, 11, .07, P.eyeR);
  if (P.pucker > 0) {
    const pk = P.pucker;
    const sk = g.createRadialGradient(447, 244 + B, 20, 447, 244 + B, 46);
    sk.addColorStop(0, "rgba(250,152,94,1)"); sk.addColorStop(.7, "rgba(250,152,94,.95)"); sk.addColorStop(1, "rgba(250,152,94,0)");
    g.globalAlpha = clamp(pk * 3); g.fillStyle = sk; g.beginPath(); g.ellipse(447, 244 + B, 46, 30, .2, 0, 7); g.fill(); g.globalAlpha = 1;
    g.save(); g.translate(450, 244 + B); g.scale(1 - .34 * pk, 1 + .14 * pk); g.translate(-447, -244 - B);
    g.drawImage(IMG["rig-labios"], 0, B); g.restore();
  }
  // brazo izquierdo de la pantalla: antebrazo (mano en el bolsillo o sosteniendo)
  const fore = (im, ex, ey, ang, ox, oy) => { g.save(); g.translate(ex, ey); g.rotate(ang); g.translate(-ox, -oy); g.drawImage(im, 0, 0); g.restore(); };
  fore(IMG["rig-antebrazo-izq"], 222, 640 + B, -P.aL, 222, 640);
  if (P.handL > .5) { // mano izquierda cuando sostiene (queda casi oculta por el regalo)
    const a = -P.aL + Math.atan2(175, 23);
    drawHand(g, 222 + 176 * Math.cos(a), 640 + B + 176 * Math.sin(a), a, .3, -1);
  }
  // brazo derecho de la pantalla: cinemática inversa hombro → codo → muñeca
  const S = [650, 490 + B], L1 = 150, L2 = 188.3, T = P.rT;
  let dx = T[0] - S[0], dy = T[1] - S[1], d = Math.hypot(dx, dy);
  d = clamp(d, Math.abs(L1 - L2) + 1, L1 + L2 - .5);
  const base = Math.atan2(dy, dx), al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
  const e1 = base - al, e2 = base + al;
  const ea = Math.cos(e1) > Math.cos(e2) ? e1 : e2; // codo hacia afuera
  const E = [S[0] + L1 * Math.cos(ea), S[1] + L1 * Math.sin(ea)];
  const Tr = [E[0] + L2 * Math.cos(Math.atan2(T[1] - E[1], T[0] - E[0])), E[1] + L2 * Math.sin(Math.atan2(T[1] - E[1], T[0] - E[0]))];
  const r1 = ea - Math.PI / 2;
  const fa = Math.atan2(Tr[1] - E[1], Tr[0] - E[0]), r2 = fa - Math.atan2(185, -35);
  g.save(); g.translate(S[0], S[1]); g.rotate(r1); g.translate(-650, -490); g.drawImage(IMG["rig-brazo-der"], 0, 0); g.restore();
  g.drawImage(IMG["rig-manga-der"], 0, B);
  fore(IMG["rig-antebrazo-der"], E[0], E[1], r2, 650, 640);
  drawHand(g, Tr[0], Tr[1], fa + P.handRot, 1, 1);
  if (P.prop) P.prop(g, Tr, fa);
  ctx.save(); paperShadow(shadow); ctx.drawImage(BZC, 0, 0); ctx.restore();
}

// corazón de beso (acuarela burgundy/rojo)
function heart(x, y, s, rot = 0, a = 1) {
  if (s <= 1 || a <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s / 100, s / 100); ctx.globalAlpha *= a;
  const p = new Path2D("M0,35 C-55,0 -60,-40 -30,-48 C-12,-52 -2,-40 0,-28 C2,-40 12,-52 30,-48 C60,-40 55,0 0,35 Z");
  paperShadow(.6);
  const gr = ctx.createRadialGradient(-15, -25, 5, 0, 0, 70);
  gr.addColorStop(0, "#e9505a"); gr.addColorStop(.6, "#c41f34"); gr.addColorStop(1, BURG);
  ctx.fillStyle = gr; ctx.fill(p); noShadow();
  ctx.fillStyle = "rgba(255,235,225,.6)"; ctx.beginPath(); ctx.ellipse(-26, -30, 10, 6, -.6, 0, 7); ctx.fill();
  ctx.restore();
}



# Genera index.html y compositions/*.html. Uso: python3 tools/gen.py
# Si editas una escena a mano en Studio, no vuelvas a ejecutar este script.
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)

CSS = """
  @font-face { font-family: "PoppinsSB"; src: url('assets/fonts/Poppins-SemiBold.ttf'); font-weight: 600; }
  @font-face { font-family: "PlayfairIt"; src: url('assets/fonts/PlayfairDisplay-Italic.ttf'); font-style: italic; }
  #root { position: absolute; inset: 0; overflow: hidden; font-family: "Poppins", sans-serif; color: var(--ink); background: var(--cream);
    --cream:#F6F1E8; --paper:#FFFDF8; --ink:#171513; --gold:#B08D4E; --goldt:#8C6D35; --sand:#E7D5B6; --mute:#7C746B; }
  .ground { position:absolute; inset:0; background: radial-gradient(1200px 900px at 50% 38%, #FBF8F2 0%, #F6F1E8 55%, #EFE7DA 100%); }
  .rings { position:absolute; left:540px; top:960px; width:0; height:0; }
  .rings i { position:absolute; border:2px solid rgba(176,141,78,.16); border-radius:50%; }
  .kick { position:absolute; left:120px; top:300px; font-family:"PoppinsSB"; font-weight:600; font-size:30px; letter-spacing:.24em; color:var(--goldt); display:flex; align-items:center; gap:22px; white-space:nowrap; }
  .kick b { display:block; width:70px; height:3px; background:var(--gold); }
  .h { position:absolute; z-index:5; left:120px; width:780px; margin:0; font-family:"PoppinsSB"; font-weight:600; font-size:96px; line-height:1.02; letter-spacing:-.025em; }
  .h .ln { display:block; overflow:hidden; padding-bottom:10px; margin-bottom:-10px; }
  .h .ln > span { display:inline-block; }
  .it { font-family:"PlayfairIt"; font-style:italic; font-weight:400; color:var(--goldt); letter-spacing:-.01em; }
  .sub { position:absolute; left:120px; width:660px; margin:0; font-family:"Poppins"; font-weight:400; font-size:40px; line-height:1.25; color:var(--mute); }
  .card { position:absolute; background:var(--paper); border-radius:28px; box-shadow:0 24px 50px rgba(23,21,19,.12), 0 2px 0 rgba(23,21,19,.06); }
  svg { overflow:visible; }
  .stk { fill:none; stroke:var(--ink); stroke-width:5; stroke-linecap:round; stroke-linejoin:round; }
"""

PERSON = '<svg viewBox="0 0 60 80" width="{w}" height="{h}"><circle class="stk" cx="30" cy="20" r="14" style="{st}"/><path class="stk" d="M5 76c0-17 11-28 25-28s25 11 25 28" style="{st}"/></svg>'
def person(w=60, st=""):
    return PERSON.format(w=w, h=int(w*80/60), st=st)

MAGNET = '''<svg viewBox="0 0 200 200" width="{w}" height="{w}">
  <path d="M50 30 V100 A50 50 0 0 0 150 100 V30" fill="none" stroke="#171513" stroke-width="36" stroke-linecap="butt"/>
  <rect x="32" y="16" width="36" height="34" fill="#B08D4E"/><rect x="132" y="16" width="36" height="34" fill="#B08D4E"/>
</svg>'''

def rings(prefix):
    return f'<div class="rings" id="{prefix}-rings">' + "".join(
        f'<i style="left:{-r}px;top:{-r}px;width:{2*r}px;height:{2*r}px"></i>' for r in (360, 520, 700, 900)) + '</div>'

def comp(cid, dur, body, script):
    return f'''<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
    <div id="{cid}-ground" class="clip ground" data-start="0" data-duration="{dur}"></div>
    {body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const q = (s) => "#{cid}-" + s;
    // fondo: anillos de tambor que respiran
    tl.fromTo(q("rings"), {{ scale: 0.94, rotation: 0 }}, {{ scale: 1.06, rotation: 8, duration: {dur}, ease: "none" }}, 0);
{script}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
'''

def H(cid, idn, start, dur, top, lines, extra=""):
    spans = "".join(f'<span class="ln"><span>{l}</span></span>' for l in lines)
    return f'<h1 id="{cid}-{idn}" class="clip h" data-start="{start}" data-duration="{dur}" style="top:{top}px;{extra}">{spans}</h1>'

def KICK(cid, dur, text):
    return f'<div id="{cid}-kick" class="clip kick" data-start="0" data-duration="{dur}"><b></b><span data-var-text="{cid}Kick">{text}</span></div>'

# Animaciones reutilizables (JS)
def lines_in(sel, t, stagger=0.09):
    return f'    tl.fromTo("{sel} .ln > span", {{ yPercent: 110 }}, {{ yPercent: 0, duration: 0.55, ease: "expo.out", stagger: {stagger} }}, {t});\n'
def kick_in(cid, t=0.05):
    return (f'    tl.fromTo(q("kick") + " b", {{ scaleX: 0, transformOrigin: "0 50%" }}, {{ scaleX: 1, duration: 0.45, ease: "expo.out" }}, {t});\n'
            f'    tl.fromTo(q("kick") + " span", {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }}, {t+0.08});\n')
def out_all(sel_list, t):
    s = ", ".join(f'"{x}"' for x in sel_list)
    return f'    tl.to([{s}], {{ y: -90, opacity: 0, duration: 0.3, ease: "power2.in", stagger: 0.02 }}, {t});\n'

scenes = []

# ---------- 1 · HOOK (0 – 2.5) ----------
cid, D = "hook", 2.6
people = "".join(
    f'<div id="{cid}-p{i}" class="pp" style="position:absolute;left:{x}px;top:{y}px">{person(64)}</div>'
    for i, (x, y) in enumerate([(150, 930), (850, 900), (120, 1150), (880, 1160), (500, 1300)]))
body = rings(cid) + f'''
    <div id="{cid}-tag" class="clip kick" data-start="0" data-duration="{D}"><b></b><span data-var-text="hookKick">CAPÍTULO 1 · DESDE CERO</span></div>
    {H(cid, "t", 0, D, 360, ['Crea contenido', 'que atraiga', '<span class="it" style="font-size:132px" data-var-text="hookWord">clientes.</span>'])}
    <div id="{cid}-mag" class="clip" data-start="0" data-duration="{D}" style="position:absolute;left:430px;top:900px;width:220px;height:220px">
      <div id="{cid}-magi" style="transform-origin:50% 0%">{MAGNET.format(w=220)}</div>
    </div>
    <div id="{cid}-ppl" class="clip" data-start="0" data-duration="{D}" style="position:absolute;inset:0">{people}</div>
'''
js = (f'    tl.fromTo(q("tag") + " b", {{ scaleX: 0.3, transformOrigin: "0 50%" }}, {{ scaleX: 1, duration: 0.4, ease: "expo.out" }}, 0);\n'
      '    tl.fromTo(q("t") + " .ln:nth-child(1) > span", { yPercent: 0, scale: 1.08, transformOrigin: "0 100%" }, { scale: 1, duration: 0.4, ease: "power3.out" }, 0);\n'
      '    tl.fromTo(q("t") + " .ln:nth-child(2) > span", { yPercent: 110 }, { yPercent: 0, duration: 0.5, ease: "expo.out" }, 0.12);\n'
      '    tl.fromTo(q("t") + " .ln:nth-child(3) > span", { yPercent: 110, rotation: 4 }, { yPercent: 0, rotation: 0, duration: 0.6, ease: "expo.out" }, 0.3);\n'
      '    tl.fromTo(q("magi"), { scale: 0, rotation: -25 }, { scale: 1, rotation: 0, duration: 0.55, ease: "back.out(2)" }, 0.35);\n'
      '    tl.to(q("magi"), { rotation: 6, duration: 0.12, yoyo: true, repeat: 5, ease: "sine.inOut" }, 0.9);\n'
      '    [0,1,2,3,4].forEach((i) => {\n'
      '      const el = "#hook-p" + i; const tx = [ [190,20], [-170,40], [230,-70], [-210,-70], [8,-150] ][i];\n'
      '      tl.fromTo(el, { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, 0.55 + i * 0.07);\n'
      '      tl.to(el, { x: tx[0], y: tx[1], scale: 0.85, duration: 0.75, ease: "power3.in" }, 0.95 + i * 0.06);\n'
      '      tl.to(el + " .stk", { stroke: "#B08D4E", duration: 0.2 }, 1.55 + i * 0.06);\n'
      '    });\n'
      + out_all([f"#{cid}-tag", f"#{cid}-t", f"#{cid}-mag", f"#{cid}-ppl"], D - 0.3))
scenes.append((cid, 0, D, body, js))

# ---------- 2 · REGLA 01: hablar a cámara (2.5 – 8.5) ----------
cid, D = "regla1", 6.1
def fcard(i, x, rot, icon, label):
    return f'''<div id="{cid}-c{i}" class="card" style="left:{x}px;top:760px;width:200px;height:270px;transform:rotate({rot}deg)">
        <div style="position:absolute;left:20px;top:28px;width:160px;height:150px;border-radius:16px;background:#F1E8D9;overflow:hidden">{icon}</div>
        <div style="position:absolute;left:0;right:0;top:196px;text-align:center;font-family:'PoppinsSB';font-weight:600;font-size:32px">{label}</div>
        <div class="x" style="position:absolute;left:-20px;top:120px;width:240px;height:8px;border-radius:4px;background:var(--ink);transform:rotate(-24deg);transform-origin:0 50%"></div>
      </div>'''
ic_photo = '<svg viewBox="0 0 160 150" width="160" height="150"><circle cx="112" cy="44" r="16" fill="#B08D4E"/><path d="M0 150 L52 76 L88 118 L112 92 L160 150Z" fill="#171513" opacity=".85"/></svg>'
ic_flyer = '<svg viewBox="0 0 160 150" width="160" height="150"><rect x="28" y="22" width="104" height="22" rx="4" fill="#171513"/><rect x="28" y="56" width="80" height="10" rx="5" fill="#B08D4E"/><rect x="28" y="78" width="104" height="8" rx="4" fill="#171513" opacity=".35"/><rect x="28" y="94" width="92" height="8" rx="4" fill="#171513" opacity=".35"/><rect x="28" y="110" width="98" height="8" rx="4" fill="#171513" opacity=".35"/></svg>'
ic_vid = '<svg viewBox="0 0 160 150" width="160" height="150"><path d="M64 46 L104 75 L64 104Z" fill="#171513"/><rect x="70" y="108" width="84" height="38" rx="19" fill="#171513"/><text x="112" y="137" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="28" fill="#F6F1E8">0:07</text></svg>'
face = f'''<svg viewBox="0 0 440 520" width="440" height="520">
        <g class="corners" stroke="#171513" stroke-width="7" fill="none" stroke-linecap="round">
          <path d="M10 70 V10 H70"/><path d="M370 10 H430 V70"/><path d="M430 450 V510 H370"/><path d="M70 510 H10 V450"/>
        </g>
        <g id="{cid}-face"><circle class="stk" cx="220" cy="230" r="84" style="stroke-width:7"/>
          <path class="stk" d="M96 470 C 96 380 150 340 220 340 S 344 380 344 470" style="stroke-width:7"/>
          <path class="stk" d="M190 255 Q220 278 250 255" style="stroke-width:6"/>
          <circle cx="190" cy="215" r="7" fill="#171513"/><circle cx="250" cy="215" r="7" fill="#171513"/></g>
        <g id="{cid}-waves" stroke="#B08D4E" stroke-width="7" fill="none" stroke-linecap="round">
          <path d="M325 210 q16 26 0 52"/><path d="M350 192 q26 44 0 88"/><path d="M375 174 q36 62 0 124"/></g>
      </svg>'''
body = rings(cid) + f'''
    {KICK(cid, D, "REGLA 01")}
    {H(cid, "no", 0, 3.0, 360, ['No valen:'])}
    <p id="{cid}-nos" class="clip sub" data-start="0" data-duration="3.0" style="top:500px">fotos, flyers ni vídeos de 7 segundos.</p>
    <div id="{cid}-cards" class="clip" data-start="0" data-duration="3.0" style="position:absolute;inset:0">
      {fcard(0, 120, -6, ic_photo, "Fotos")}{fcard(1, 350, 2, ic_flyer, "Flyers")}{fcard(2, 580, 6, ic_vid, "Vídeos 7 s")}
    </div>
    {H(cid, "si", 2.9, 3.1, 360, ['Habla', '<span class="it">a cámara.</span>'])}
    <div id="{cid}-cam" class="clip" data-start="2.9" data-duration="3.1" style="position:absolute;left:320px;top:640px;width:440px;height:520px">
      {face}
      <div id="{cid}-rec" style="position:absolute;left:34px;top:30px;display:flex;align-items:center;gap:12px;font-family:'PoppinsSB';font-weight:600;font-size:30px;letter-spacing:.1em"><i style="display:block;width:22px;height:22px;border-radius:50%;background:#C9472E"></i>REC</div>
    </div>
    <p id="{cid}-conf" class="clip sub" data-start="2.9" data-duration="3.1" style="top:1180px;color:var(--ink)">Así generas <b style="font-family:'PoppinsSB';font-weight:600;color:var(--goldt)">confianza</b>.</p>
'''
js = (kick_in(cid) + lines_in(q := f"#{cid}-no", 0.1) +
      '    tl.fromTo(q("nos"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, 0.3);\n'
      '    ["c0","c1","c2"].forEach((c, i) => {\n'
      '      tl.fromTo(q(c), { y: 260, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, ease: "back.out(1.5)" }, 0.2 + i * 0.25);\n'
      '      tl.fromTo(q(c) + " .x", { scaleX: 0 }, { scaleX: 1, duration: 0.22, ease: "power3.out" }, 1.55 + i * 0.22);\n'
      '      tl.to(q(c), { y: 900, rotation: (i - 1) * 30, duration: 0.55, ease: "power3.in" }, 2.35 + i * 0.06);\n'
      '    });\n'
      '    tl.to([q("no"), q("nos")], { opacity: 0, y: -60, duration: 0.3, ease: "power2.in" }, 2.6);\n'
      + lines_in(f"#{cid}-si", 3.0, 0.12) +
      '    tl.fromTo(q("cam"), { scale: 0.7, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.6, ease: "expo.out" }, 3.0);\n'
      '    tl.fromTo(q("cam") + " .corners", { scale: 1.25, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.5, ease: "expo.out" }, 3.05);\n'
      '    tl.fromTo(q("rec") + " i", { opacity: 1 }, { opacity: 0.15, duration: 0.25, yoyo: true, repeat: 5, ease: "steps(1)" }, 3.4);\n'
      '    tl.fromTo(q("waves") + " path", { opacity: 0, x: -14 }, { opacity: 1, x: 0, duration: 0.3, stagger: 0.12, ease: "power2.out" }, 3.5);\n'
      '    tl.to(q("waves") + " path", { opacity: 0.25, duration: 0.25, stagger: 0.12, yoyo: true, repeat: 3, ease: "sine.inOut" }, 3.9);\n'
      '    tl.fromTo(q("conf"), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, 3.9);\n'
      + out_all([f"#{cid}-kick", f"#{cid}-si", f"#{cid}-cam", f"#{cid}-conf"], D - 0.3))
scenes.append((cid, 2.6, D, body, js))

# ---------- 3 · audiencia = clientes (8.5 – 11) ----------
cid, D = "audiencia", 2.6
row_a = "".join(f'<div class="pa" style="position:absolute;left:{170 + i*150}px;top:0">{person(84)}</div>' for i in range(5))
row_b = "".join(f'<div class="pb" style="position:absolute;left:{170 + i*150}px;top:0">{person(84, "stroke:#B08D4E")}</div>' for i in range(5))
body = rings(cid) + f'''
    {H(cid, "t", 0, D, 340, ['Tu audiencia'])}
    <div id="{cid}-ra" class="clip" data-start="0" data-duration="{D}" style="position:absolute;left:0;top:520px;width:1080px;height:120px">{row_a}</div>
    <div id="{cid}-eq" class="clip" data-start="0" data-duration="{D}" style="position:absolute;left:470px;top:690px;width:140px;height:100px">
      <i style="position:absolute;left:0;top:18px;width:140px;height:16px;border-radius:8px;background:var(--gold)"></i>
      <i style="position:absolute;left:0;top:62px;width:140px;height:16px;border-radius:8px;background:var(--gold)"></i></div>
    <div id="{cid}-rb" class="clip" data-start="0" data-duration="{D}" style="position:absolute;left:0;top:840px;width:1080px;height:120px">{row_b}</div>
    {H(cid, "c", 0, D, 1010, ['<span class="it">tus clientes</span>', '<span style="font-size:64px">potenciales.</span>'])}
'''
js = (lines_in(f"#{cid}-t", 0.0) +
      '    tl.fromTo(q("ra") + " .pa", { y: 60, opacity: 0 }, { y: 0, opacity: 1, duration: 0.4, ease: "back.out(2)", stagger: 0.06 }, 0.15);\n'
      '    tl.fromTo(q("eq") + " i", { scaleX: 0 }, { scaleX: 1, duration: 0.35, ease: "expo.out", stagger: 0.08 }, 0.6);\n'
      '    tl.fromTo(q("rb") + " .pb", { y: -320, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "back.out(1.6)", stagger: 0.06 }, 0.85);\n'
      '    tl.to(q("rb") + " .pb", { scale: 1.12, duration: 0.18, yoyo: true, repeat: 1, ease: "sine.inOut", stagger: 0.05 }, 1.45);\n'
      + lines_in(f"#{cid}-c", 1.0, 0.12)
      + out_all([f"#{cid}-t", f"#{cid}-ra", f"#{cid}-eq", f"#{cid}-rb", f"#{cid}-c"], D - 0.3))
scenes.append((cid, 8.7, D, body, js))

# ---------- 4 · REGLA 02: estructura (11 – 17.5) ----------
cid, D = "estructura", 6.1
def blk(idn, x, w, bg, fg, label):
    return f'<div id="{cid}-{idn}" style="position:absolute;left:{x}px;top:0;width:{w}px;height:110px;border-radius:20px;background:{bg};color:{fg};display:flex;align-items:center;justify-content:center;font-family:\'PoppinsSB\';font-weight:600;font-size:36px;letter-spacing:.08em">{label}</div>'
def row(i, top, tag, txt):
    return f'<div id="{cid}-r{i}" style="position:absolute;left:120px;top:{top}px;width:660px;font-size:38px;line-height:1.25"><b style="font-family:\'PoppinsSB\';font-weight:600;color:var(--goldt)">{tag}</b> {txt}</div>'
def kind(i, x, title, art):
    return f'<div id="{cid}-k{i}" class="card" style="left:{x}px;top:960px;width:200px;height:250px"><div style="position:absolute;left:20px;top:30px;width:160px;height:110px">{art}</div><div style="position:absolute;left:0;right:0;top:168px;text-align:center;font-family:\'PoppinsSB\';font-weight:600;font-size:30px">{title}</div></div>'
art_lin = '<svg viewBox="0 0 160 110" width="160" height="110"><rect x="8" y="44" width="144" height="22" rx="11" fill="#E7D5B6"/><path d="M118 34 L150 55 L118 76" fill="none" stroke="#171513" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
art_list = '<svg viewBox="0 0 160 110" width="160" height="110">' + "".join(f'<rect x="{6+i*52}" y="30" width="44" height="50" rx="10" fill="#E7D5B6"/><text x="{28+i*52}" y="66" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="28" fill="#171513">{i+1}</text>' for i in range(3)) + '</svg>'
art_cmp = '<svg viewBox="0 0 160 110" width="160" height="110"><rect x="4" y="30" width="62" height="50" rx="10" fill="#E7D5B6"/><rect x="94" y="30" width="62" height="50" rx="10" fill="#B08D4E"/><text x="80" y="64" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="28" fill="#171513">vs</text><text x="35" y="64" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="30" fill="#171513">A</text><text x="125" y="64" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="30" fill="#FFFDF8">B</text></svg>'
body = rings(cid) + f'''
    {KICK(cid, D, "REGLA 02")}
    {H(cid, "t", 0, D, 360, ['La estructura', 'de un <span class="it">vídeo.</span>'])}
    <div id="{cid}-bar" class="clip" data-start="0" data-duration="{D}" style="position:absolute;left:196px;top:640px;width:688px;height:110px">
      {blk("bh", 0, 180, "#B08D4E", "#FFFDF8", "HOOK")}
      <div id="{cid}-bbw" style="position:absolute;left:194px;top:0;width:300px;height:110px">
        {blk("bb", 0, 300, "#E7D5B6", "#171513", "BODY")}
        <div id="{cid}-bl" style="position:absolute;inset:0;opacity:0">{"".join(f'<div style="position:absolute;left:{i*102}px;top:0;width:96px;height:110px;border-radius:20px;background:#E7D5B6;display:flex;align-items:center;justify-content:center;font-family:PoppinsSB;font-weight:600;font-size:40px">{i+1}</div>' for i in range(3))}</div>
        <div id="{cid}-bc" style="position:absolute;inset:0;opacity:0"><div style="position:absolute;left:0;top:0;width:146px;height:110px;border-radius:20px;background:#E7D5B6;display:flex;align-items:center;justify-content:center;font-family:PoppinsSB;font-weight:600;font-size:40px">A</div><div style="position:absolute;left:154px;top:0;width:146px;height:110px;border-radius:20px;background:#E7D5B6;display:flex;align-items:center;justify-content:center;font-family:PoppinsSB;font-weight:600;font-size:40px">B</div></div>
      </div>
      {blk("bt", 508, 180, "#171513", "#F6F1E8", "CTA")}
      <i id="{cid}-ph" style="position:absolute;left:-10px;top:-22px;width:6px;height:154px;border-radius:3px;background:#171513"></i>
    </div>
    <div id="{cid}-rows" class="clip" data-start="0" data-duration="3.7" style="position:absolute;inset:0">
      {row(0, 820, "Hook ·", "los primeros segundos: se queda o se va.")}
      {row(1, 940, "Body ·", "la información del vídeo.")}
      {row(2, 1060, "CTA ·", "el cierre: qué hacer después.")}
    </div>
    <p id="{cid}-kt" class="clip sub" data-start="3.6" data-duration="2.9" style="top:830px">Tres formas de contar el body:</p>
    <div id="{cid}-kinds" class="clip" data-start="3.6" data-duration="2.9" style="position:absolute;inset:0">
      {kind(0, 120, "Lineal", art_lin)}{kind(1, 350, "Lista", art_list)}{kind(2, 580, "Comparación", art_cmp)}
    </div>
'''
js = (kick_in(cid) + lines_in(f"#{cid}-t", 0.1) +
      '    ["bh","bbw","bt"].forEach((b, i) => tl.fromTo(q(b), { scale: 0.3, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2.2)" }, 0.4 + i * 0.3));\n'
      '    tl.fromTo(q("ph"), { x: 0, opacity: 0 }, { x: 700, opacity: 1, duration: 1.3, ease: "none" }, 0.95);\n'
      '    tl.to(q("ph"), { opacity: 0, duration: 0.2 }, 2.3);\n'
      '    [0,1,2].forEach((i) => tl.fromTo(q("r" + i), { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }, 0.95 + i * 0.4));\n'
      '    [["bh",0.95],["bbw",1.4],["bt",1.85]].forEach(([b,t]) => tl.to(q(b), { y: -12, duration: 0.15, yoyo: true, repeat: 1, ease: "sine.out" }, t));\n'
      '    tl.to(q("rows"), { opacity: 0, y: -40, duration: 0.25, ease: "power2.in" }, 3.4);\n'
      '    tl.fromTo(q("kt"), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 3.65);\n'
      '    [0,1,2].forEach((i) => tl.fromTo(q("k" + i), { y: 200, opacity: 0, rotation: (i-1)*6 }, { y: 0, opacity: 1, rotation: 0, duration: 0.5, ease: "back.out(1.6)" }, 3.75 + i * 0.55));\n'
      '    // el bloque BODY cambia de forma con cada tipo\n'
      '    tl.to(q("bb"), { scaleX: 1.04, duration: 0.15, yoyo: true, repeat: 1 }, 3.75);\n'
      '    tl.to(q("bb"), { opacity: 0, duration: 0.15 }, 4.3); tl.to(q("bl"), { opacity: 1, duration: 0.15 }, 4.3);\n'
      '    tl.fromTo(q("bl") + " > div", { scaleY: 0.4 }, { scaleY: 1, duration: 0.3, ease: "back.out(2)", stagger: 0.05 }, 4.3);\n'
      '    tl.to(q("bl"), { opacity: 0, duration: 0.15 }, 4.85); tl.to(q("bc"), { opacity: 1, duration: 0.15 }, 4.85);\n'
      '    tl.fromTo(q("bc") + " > div", { scaleY: 0.4 }, { scaleY: 1, duration: 0.3, ease: "back.out(2)", stagger: 0.05 }, 4.85);\n'
      '    [0,1,2].forEach((i) => tl.to(q("k" + i), { y: -14, boxShadow: "0 30px 60px rgba(176,141,78,.35)", duration: 0.2, yoyo: true, repeat: 1, ease: "sine.out" }, 4.15 + i * 0.55));\n'
      + out_all([f"#{cid}-kick", f"#{cid}-t", f"#{cid}-bar", f"#{cid}-kt", f"#{cid}-kinds"], D - 0.3))
scenes.append((cid, 11.3, D, body, js))

# ---------- 5 · EL HOOK (17.5 – 21) ----------
cid, D = "hooks", 3.4
def chk(i, top, txt):
    return f'''<div id="{cid}-q{i}" style="position:absolute;left:120px;top:{top}px;width:660px;display:flex;align-items:center;gap:26px;font-size:40px">
      <svg viewBox="0 0 56 56" width="56" height="56" style="flex:none"><circle cx="28" cy="28" r="26" fill="#B08D4E"/><path d="M16 29 L25 38 L41 20" fill="none" stroke="#FFFDF8" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg><span>{txt}</span></div>'''
body = rings(cid) + f'''
    {KICK(cid, D, "REGLA 03 · EL HOOK")}
    {H(cid, "t", 0, D, 360, ['Se queda…', '<span class="it">o lo salta.</span>'])}
    <div id="{cid}-clk" class="clip" data-start="0" data-duration="{D}" style="position:absolute;left:120px;top:620px;width:220px;height:220px">
      <svg viewBox="0 0 220 220" width="220" height="220"><circle cx="110" cy="110" r="96" fill="none" stroke="#E7D5B6" stroke-width="16"/>
        <circle id="{cid}-arc" cx="110" cy="110" r="96" fill="none" stroke="#B08D4E" stroke-width="16" stroke-linecap="round" stroke-dasharray="603.2" stroke-dashoffset="603.2" transform="rotate(-90 110 110)"/></svg>
      <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:'PoppinsSB';font-weight:600;font-size:60px"><span id="{cid}-sec">1 s</span></div>
    </div>
    <div id="{cid}-trg" class="clip" data-start="0" data-duration="{D}" style="position:absolute;left:380px;top:660px;width:400px;font-size:38px;line-height:1.2"><b style="font-family:'PoppinsSB';font-weight:600">Triggers psicológicos</b><br><span style="color:var(--mute)">en los primeros segundos.</span></div>
    <div id="{cid}-qs" class="clip" data-start="0" data-duration="{D}" style="position:absolute;inset:0">
      {chk(0, 920, "¿Qué va a obtener?")}{chk(1, 1020, "¿Le genera curiosidad?")}{chk(2, 1120, "¿Es para él o ella?")}
    </div>
'''
js = (kick_in(cid) + lines_in(f"#{cid}-t", 0.1, 0.15) +
      '    tl.fromTo(q("clk"), { scale: 0.5, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.45, ease: "back.out(2)" }, 0.3);\n'
      '    tl.to(q("arc"), { strokeDashoffset: 0, duration: 2.6, ease: "none" }, 0.4);\n'
      '    tl.set(q("sec"), { textContent: "2 s" }, 1.27); tl.set(q("sec"), { textContent: "3 s" }, 2.13);\n'
      '    tl.fromTo(q("trg"), { opacity: 0, x: 30 }, { opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }, 0.55);\n'
      '    [0,1,2].forEach((i) => {\n'
      '      tl.fromTo(q("q" + i), { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }, 1.0 + i * 0.35);\n'
      '      tl.fromTo(q("q" + i) + " svg", { scale: 0 }, { scale: 1, duration: 0.35, ease: "back.out(3)" }, 1.05 + i * 0.35);\n'
      '    });\n'
      + out_all([f"#{cid}-kick", f"#{cid}-t", f"#{cid}-clk", f"#{cid}-trg", f"#{cid}-qs"], D - 0.3))
scenes.append((cid, 17.4, D, body, js))

# ---------- 6 · No publiques por publicar (21 – 25.5) ----------
cid, D = "iman", 5.2
tiles = []
import random
rnd = random.Random(4)
for i in range(9):
    r, c = divmod(i, 3)
    gx, gy = 300 + c * 164, 760 + r * 164
    sx, sy, rot = rnd.randint(200, 720), rnd.randint(620, 860), rnd.randint(-40, 40)
    bg = ["#E7D5B6", "#171513", "#B08D4E"][(i * 2) % 3] if i != 4 else "#B08D4E"
    tiles.append((i, gx, gy, sx, sy, rot, bg))
tile_html = "".join(f'<div id="{cid}-g{i}" data-g="{gx},{gy}" data-s="{sx},{sy},{rot}" style="position:absolute;left:{gx}px;top:{gy}px;width:150px;height:150px;border-radius:18px;background:{bg}"></div>' for i, gx, gy, sx, sy, rot, bg in tiles)
clients = "".join(f'<div id="{cid}-cl{i}" style="position:absolute;left:{x}px;top:{y}px">{person(70, "stroke:#B08D4E")}</div>' for i, (x, y) in enumerate([(-40, 840), (1050, 900), (-40, 1120), (1050, 1160)]))
awn = "".join(f'<path d="M{i*82} 0 h82 v40 a41 41 0 0 1 -82 0z" fill="{["#B08D4E", "#FFFDF8"][i % 2]}" stroke="#171513" stroke-width="5"/>' for i in range(6))
body = rings(cid) + f'''
    {KICK(cid, D, "POR ÚLTIMO")}
    {H(cid, "a", 0, 1.7, 360, ['No publiques', '<span class="it">por publicar.</span>'])}
    {H(cid, "b", 1.65, 1.75, 360, ['Tus redes son', 'tu <span class="it">negocio online.</span>'], "font-size:90px")}
    {H(cid, "c", 3.4, 1.8, 360, ['Cada contenido,', 'un <span class="it">imán de clientes.</span>'], "font-size:84px")}
    <div id="{cid}-box" class="clip" data-start="0" data-duration="2.0" style="position:absolute;left:250px;top:900px;width:580px;height:300px">
      <svg viewBox="0 0 580 300" width="580" height="300"><path d="M10 40 L60 290 H520 L570 40" fill="#FFFDF8" stroke="#171513" stroke-width="7" stroke-linejoin="round"/></svg>
      <div style="position:absolute;left:0;right:0;top:228px;text-align:center;font-family:'PoppinsSB';font-weight:600;font-size:34px;letter-spacing:.2em;color:var(--mute)">AL AZAR</div>
    </div>
    <div id="{cid}-awn" class="clip" data-start="1.65" data-duration="3.55" style="position:absolute;left:294px;top:660px;width:492px;height:90px">
      <svg viewBox="0 0 492 90" width="492" height="90">{awn}</svg></div>
    <div id="{cid}-grid" class="clip" data-start="0" data-duration="{D}" style="position:absolute;inset:0">{tile_html}</div>
    <div id="{cid}-mg" class="clip" data-start="3.2" data-duration="2.0" style="position:absolute;left:477px;top:937px;width:126px;height:126px">{MAGNET.format(w=126).replace('#171513', '#FFFDF8').replace('#B08D4E', '#171513')}</div>
    <div id="{cid}-cls" class="clip" data-start="3.2" data-duration="2.0" style="position:absolute;inset:0">{clients}</div>
    '''
js = (kick_in(cid) + lines_in(f"#{cid}-a", 0.05, 0.12) +
      f'    const T = {json.dumps([[i, gx, gy, sx, sy, rot] for i, gx, gy, sx, sy, rot, bg in tiles])};\n'
      '    T.forEach(([i, gx, gy, sx, sy, rot]) => {\n'
      '      const el = "#iman-g" + i;\n'
      '      // caen desordenadas al trastero\n'
      '      tl.fromTo(el, { x: sx - gx, y: sy - gy - 700, rotation: rot, scale: 0.8, opacity: 0 }, { y: sy - gy + 260, opacity: 1, duration: 0.7, ease: "bounce.out" }, 0.15 + i * 0.07);\n'
      '      // y se ordenan en el escaparate\n'
      '      tl.to(el, { x: 0, y: 0, rotation: 0, scale: 1, duration: 0.6, ease: "expo.inOut" }, 1.65 + (i % 3) * 0.04 + Math.floor(i / 3) * 0.06);\n'
      '    });\n'
      '    tl.fromTo(q("box"), { y: 300, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }, 0.05);\n'
      '    tl.to(q("box"), { y: 500, opacity: 0, duration: 0.35, ease: "power2.in" }, 1.6);\n'
      '    tl.to(q("a"), { opacity: 0, y: -50, duration: 0.2, ease: "power2.in" }, 1.45);\n'
      + lines_in(f"#{cid}-b", 1.7, 0.1) + lines_in(f"#{cid}-c", 3.45, 0.1) +
      '    tl.fromTo(q("awn"), { scaleY: 0, transformOrigin: "50% 0%" }, { scaleY: 1, duration: 0.45, ease: "back.out(2)" }, 2.15);\n'
      '    tl.fromTo(q("mg"), { scale: 0, rotation: -30 }, { scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.5)" }, 3.25);\n'
      '    tl.to(q("g4"), { scale: 1.12, duration: 0.3, ease: "back.out(2)" }, 3.25);\n'
      '    [[0, 230, 0], [1, -230, -40], [2, 230, -200], [3, -230, -240]].forEach(([i, dx, dy]) => {\n'
      '      tl.fromTo(q("cl" + i), { x: 0, y: 0, opacity: 0 }, { opacity: 1, duration: 0.15 }, 3.35 + i * 0.07);\n'
      '      tl.to(q("cl" + i), { x: dx, y: dy, duration: 0.6, ease: "power3.out" }, 3.35 + i * 0.07);\n'
      '    });\n'
      '    tl.to(q("b"), { opacity: 0, y: -50, duration: 0.2, ease: "power2.in" }, 3.2);\n'
      + out_all([f"#{cid}-kick", f"#{cid}-c", f"#{cid}-awn", f"#{cid}-grid", f"#{cid}-mg", f"#{cid}-cls"], D - 0.18))
scenes.append((cid, 20.8, D, body, js))

# ---------- 7 · Cierre Tambor Media (25.5 – 30) ----------
cid, D = "cierre", 4.0
hit = '<div id="cierre-hit" style="position:absolute;left:543px;top:453px;width:0;height:0">' + "".join(
    f'<i class="hr" style="position:absolute;left:-{r}px;top:-{r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;border:3px solid #B08D4E"></i>' for r in (150, 150, 150)) + '</div>'
body = rings(cid) + f'''
    <div id="{cid}-hits" class="clip" data-start="0" data-duration="{D}" style="position:absolute;inset:0">{hit}</div>
    <div id="{cid}-logo" class="clip" data-start="0" data-duration="{D}" style="position:absolute;left:280px;top:330px;width:520px;height:459px">
      <img src="assets/tambor-logo.png" alt="Tambor Media" style="width:520px;height:459px;display:block">
    </div>
    {H(cid, "t", 1.0, 3.5, 850, ['Publica pensando', 'en lo que verá', '<span class="it">tu cliente.</span>'], "font-size:64px;text-align:center;left:160px;width:760px")}
    <p id="{cid}-cta" class="clip sub" data-start="1.55" data-duration="2.45" style="top:1150px;left:160px;width:760px;text-align:center;font-size:36px">¿Dudas? <b style="font-family:'PoppinsSB';font-weight:600;color:var(--ink)">Escríbenos en comentarios.</b></p>
'''
js = ('    tl.fromTo(q("logo"), { scale: 0.6, opacity: 0, y: 40 }, { scale: 1, opacity: 1, y: 0, duration: 0.7, ease: "expo.out" }, 0.0);\n'
      '    // golpe de tambor: el logo late y salen ondas en cada pulso\n'
      '    [0.3, 0.8, 1.3].forEach((t, i) => {\n'
      '      tl.fromTo("#cierre-hit .hr:nth-child(" + (i + 1) + ")", { scale: 0.6, opacity: 0.9 }, { scale: 3.2, opacity: 0, duration: 1.2, ease: "power2.out" }, t);\n'
      '      tl.to(q("logo"), { scale: 1.035, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.out" }, t);\n'
      '    });\n'
      + lines_in(f"#{cid}-t", 1.05, 0.12) +
      '    tl.fromTo(q("cta"), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, 1.6);\n'
      '    tl.to([q("logo"), q("t"), q("cta")], { opacity: 0, duration: 0.3, ease: "power1.in" }, 3.72);\n')
scenes.append((cid, 26.0, D, body, js))

TOTAL = 30.0
for cid, start, dur, body, js in scenes:
    with open(os.path.join(ROOT, "compositions", f"{cid}.html"), "w") as f:
        f.write(comp(cid, dur, body, js))

# ---------- sonido ----------
SFX = [  # (id, archivo, tiempo, volumen)
    ("sx-hit0", "impact-bass-1.mp3", 0.0, 0.5),
    ("sx-pop0", "pop.mp3", 0.38, 0.55), ("sx-wh0", "whoosh-short.mp3", 1.0, 0.45), ("sx-spk0", "sparkle.mp3", 1.55, 0.4),
    ("sx-wh1", "whoosh.mp3", 2.3, 0.5),
    ("sx-pop1", "pop.mp3", 2.78, 0.5), ("sx-pop2", "pop.mp3", 3.03, 0.45), ("sx-pop3", "pop.mp3", 3.28, 0.5),
    ("sx-x1", "click-soft.mp3", 4.07, 0.7), ("sx-x2", "click-soft.mp3", 4.29, 0.7), ("sx-x3", "click-soft.mp3", 4.51, 0.7),
    ("sx-wh2", "whoosh-cinematic.mp3", 5.3, 0.45), ("sx-rec", "click.mp3", 5.92, 0.6),
    ("sx-wh3", "whoosh-short.mp3", 8.25, 0.5), ("sx-pop4", "pop.mp3", 8.7, 0.45), ("sx-spk1", "sparkle.mp3", 9.4, 0.45),
    ("sx-wh4", "whoosh.mp3", 10.8, 0.5),
    ("sx-pop5", "pop.mp3", 11.45, 0.5), ("sx-pop6", "pop.mp3", 11.75, 0.45), ("sx-pop7", "pop.mp3", 12.05, 0.5),
    ("sx-wh5", "whoosh-short.mp3", 14.3, 0.4),
    ("sx-pop8", "pop.mp3", 14.6, 0.45), ("sx-pop9", "pop.mp3", 15.2, 0.5), ("sx-pop10", "pop.mp3", 15.8, 0.45),
    ("sx-wh6", "whoosh.mp3", 17.3, 0.5),
    ("sx-c1", "click-soft.mp3", 18.55, 0.7), ("sx-c2", "click-soft.mp3", 18.9, 0.7), ("sx-c3", "click-soft.mp3", 19.25, 0.7),
    ("sx-wh7", "whoosh-short.mp3", 20.8, 0.5),
    ("sx-err", "error.mp3", 21.6, 0.18),
    ("sx-wh8", "whoosh-cinematic.mp3", 22.35, 0.45),
    ("sx-pop11", "pop.mp3", 23.82, 0.55), ("sx-spk2", "sparkle.mp3", 24.1, 0.4),
    ("sx-rise", "riser.mp3", None, 0.35),
    ("sx-hit1", "impact-bass-1.mp3", 25.8, 0.6),
]
os.system(f"cp /root/.claude/plugins/cache/hyperframes/hyperframes/0.9.90/skills/media-use/audio/assets/sfx/click.mp3 {ROOT}/assets/sfx/ 2>/dev/null")
import subprocess
# tiempos de los efectos escritos sobre el montaje anterior; se trasladan a las escenas nuevas
def shift(t):
    if t >= 25.3: return t + 0.5
    if t >= 23.5: return t + 0.23   # imán (fase c de iman, movida para la voz)
    if t >= 22.3: return t + 0.1    # escaparate (fase b)
    if t >= 20.7: return t - 0.2
    if t >= 17.2: return t - 0.1
    if t >= 10.7: return t + 0.3
    if t >= 8.2: return t + 0.2
    if t >= 2.2: return t + 0.1
    return t
def dur(fn):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(ROOT, "assets/sfx", fn)]).decode().strip())
audio = []
for sid, fn, t, v in SFX:
    d = dur(fn)
    if t is None:  # riser termina en el golpe del logo
        d = min(d, 2.4); t = 26.3 - d
    else:
        t = shift(t)
    d = min(d, TOTAL - t, 1.2 if "whoosh" in fn else 1.0 if fn in ("sparkle.mp3", "error.mp3") else 99)
    audio.append(f'      <audio id="{sid}" src="assets/sfx/{fn}" data-start="{t:.3f}" data-duration="{d:.3f}" data-track-index="{5 + len(audio) % 4}" data-volume="{round(v * 0.6, 2)}"></audio>')

VO = []
for l in json.load(open(os.path.join(ROOT, "assets/vo/lines.json"))):
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(ROOT, "assets/vo", l["id"] + ".wav")]).decode().strip())
    VO.append(f'      <audio id="vo-{l['id']}" src="assets/vo/{l['id']}.wav" data-start="{l['at']}" data-duration="{d:.3f}" data-track-index="3" data-volume="1"></audio>')
variables = [
    {"id": "hookKick", "type": "string", "label": "Hook · etiqueta", "default": "CAPÍTULO 1 · DESDE CERO", "maxLength": 30},
    {"id": "hookWord", "type": "string", "label": "Hook · palabra clave", "default": "clientes.", "maxLength": 14},
]
hosts = "\n".join(
    f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{start}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>'
    for cid, start, dur, _, _ in scenes)
index = f'''<!doctype html>
<html lang="es" data-composition-variables='{json.dumps(variables, ensure_ascii=False)}'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #F6F1E8; }}
      #root {{ width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <!-- Tambor Media · «Crea contenido que atraiga clientes» — vertical 1080×1920, 30 fps, {TOTAL} s. Ver STORYBOARD.md -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{hosts}
      <audio id="music" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-volume="0.22"></audio>\n{chr(10).join(VO)}
{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
with open(os.path.join(ROOT, "index.html"), "w") as f:
    f.write(index)
print("ok", len(scenes), "escenas")

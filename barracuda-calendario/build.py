"""Arma web/index.html a partir de posts.py y guiones.py."""
import datetime as dt, html, os
from PIL import Image
from posts import P, RES, REF, IG, DRIVE
from guiones import G
E = html.escape
DIA = "Lunes Martes Miércoles Jueves Viernes Sábado Domingo".split(); MES = {12: "diciembre", 1: "enero"}
REPO = "https://github.com/britzellebri-dev/brizellebritzyi/blob/claude/great-mccarthy-d1nwqd/barracuda-calendario/"
LUGAR = "📍 Paseo Real Marina, Aguadilla"
def f(p): d = dt.date.fromisoformat(p["d"]); return d, f"{DIA[d.weekday()]} {d.day} de {MES[d.month]}", f"{d.day} {MES[d.month][:3]}"
def img(n, alt, lazy=True):
    w, h = Image.open(f"web/img/{n}.jpg").size
    return f'<img src="img/{n}.jpg" width="{w}" height="{h}" alt="{E(alt)}"{" loading=lazy" if lazy else ""}>'
feed = tabla = arts = reserva = ""
for p in P + RES:
    es_res = p in RES
    if es_res: largo, sid = "De reserva", p["d"]
    else: d, largo, corto = f(p); sid = "d" + p["d"][5:]
    k, a = p["src"].split(":")[:2]
    if not es_res: feed += f'<a href="#{sid}"><img src="img/{p["d"]}-t.jpg" width="400" height="400" alt="{E(p["t"])}"><span>{corto}</span></a>'
    if not es_res: tabla += f'<tr><td><b>{largo}</b></td><td>{p["tipo"]}</td><td><a href="#{sid}">{E(p["t"])}</a></td><td>{p["meta"]}</td><td>{p["hora"]}</td></tr>'
    if k == "reel":
        media = f'<video controls playsinline preload="none" poster="img/{p["d"]}.jpg" src="reels/{p["d"]}.mp4" width="720" height="1280" aria-label="{E(p["t"])}"></video>'
        arch = f'<a href="{REPO}reels-finales/{p["d"]}_{a}.mp4">Video original en alta calidad</a>'
    elif k == "car":
        n = len([x for x in os.listdir("web/img") if x.startswith(p["d"] + "-") and "-t" not in x])
        media = '<div class="car" tabindex="0" aria-label="Carrusel">' + "".join(img(f'{p["d"]}-{i}', f'Lámina {i} de {n}: {p["t"]}') for i in range(1, n + 1)) + f'</div><div class="nav"><button data-d="-1">Anterior</button><button data-d="1">Siguiente</button><small>{n} láminas</small></div>'
        arch = f'<a href="{REPO.replace("/blob/","/tree/")}fuentes/{a}">Láminas finales</a>'
    else:
        media = img(p["d"], p["t"]); arch = f'<a href="{REPO}' + (f'fuentes/{"piezas" if k == "pieza" else "flyers"}/{a}.jpg' if k in ("pieza", "flyer") else f'fotos-finales/{p["d"]}_{a}.jpg') + '">Imagen final</a>'
    if p.get("drive"):
        arch += "<br>Foto" + ("s" if len(p["drive"]) > 1 else "") + " en Drive: " + ", ".join(f'<a href="{DRIVE % x}">{"original" if len(p["drive"]) == 1 else i}</a>' for i, x in enumerate(p["drive"], 1))
    cuerpo = "\n\n".join(p["cap"] + [p["cta"], LUGAR]); tg = p["tags"].split()
    ig, fb = cuerpo + "\n\n" + p["tags"], cuerpo + "\n\n" + " ".join(tg[:2])
    br = lambda s: E(s).replace("\n", "<br>")
    voz = "<details><summary>Guion para tu voz</summary><ul class=voz>" + "".join(f"<li><b>{t}</b> {E(x)}</li>" for t, x in G[a]) + "</ul></details>" if a in G else ""
    dl = f'<dt>Qué buscamos</dt><dd>{ {"Guardar":"Que lo guarden","Compartir":"Que lo manden a alguien","Comentar":"Que comenten y etiqueten"}[p["meta"]] }</dd><dt>Por qué funciona</dt><dd>{E(p["why"])}</dd>'
    if p["ref"]:
        r = REF[p["ref"]]; dl += f'<dt>Inspirado en</dt><dd><a href="{IG % r[2]}">{r[0]}</a>. {E(r[5])}.</dd>'
    dl += (f'<dt>Hora sugerida</dt><dd>{p["hora"]}</dd>' if p["hora"] else "") + f'<dt>Archivo</dt><dd>{arch}</dd>'
    if p["nota"]: dl += f'<dt>Antes de publicar</dt><dd class="nota">{E(p["nota"])}</dd>'
    art = f'''<article id="{sid}"><div class="m{" v" if k == "reel" else ""}">{media}</div><div class="t">
<p class="k"><b>{largo}</b> {p["tipo"]} · {E(p["t"])}</p><h3>{br(p["cap"][0])}</h3>{"".join(f"<p>{br(x)}</p>" for x in p["cap"][1:])}<p class="cta">{br(p["cta"])}</p><p>{LUGAR}</p><p class="tags">{E(p["tags"])}</p>
<div class="b"><button data-c="ig{sid}">Copiar para Instagram</button><button class="s" data-c="fb{sid}">Copiar para Facebook</button></div>
<details><summary>Ver los dos textos completos</summary><h4>Instagram</h4><pre id="ig{sid}">{E(ig)}</pre><h4>Facebook</h4><pre id="fb{sid}">{E(fb)}</pre></details>{voz}
<dl>{dl}</dl></div></article>
'''
    if es_res: reserva += art
    else: arts += art
def num(n): return f"{n/1e6:.1f} millones" if n >= 1e6 else f"{round(n/1000)} mil"
mx = max(r[4] for r in REF.values())
refs = "".join(f'<li><a href="{IG % r[2]}">{r[0]}</a> <small>{r[1]} · {num(r[3])} de vistas</small><div class="bar"><i style="width:{r[4]/mx*100:.1f}%"></i><b>{r[4]:,} compartidos</b></div><p>{E(r[5])}.</p></li>' for r in sorted(REF.values(), key=lambda r: -r[4]))
n = {t: sum(p["tipo"] == t for p in P) for t in ("Reel", "Carrusel", "Foto", "Diseño")}
pag = open("plantilla.html").read()
for a, b in dict(FEED=feed, TABLA=tabla, ARTS=arts, RES=reserva, REFS=refs, NR=n["Reel"], NC=n["Carrusel"], NF=n["Foto"], ND=n["Diseño"]).items(): pag = pag.replace("{{" + a + "}}", str(b))
open("web/index.html", "w").write(pag); assert len(P) == 24 and "{{" not in pag; print(n, len(pag))

"""python3 build.py CARPETA_ARTES  → web/"""
import datetime as dt, glob, html, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from posts import *
ART = sys.argv[1]; E = html.escape; os.makedirs("web/img", exist_ok=True); os.makedirs("web/reels", exist_ok=True)
REPO = "https://github.com/britzellebri-dev/brizellebritzyi/blob/claude/great-mccarthy-d1nwqd/barracuda-calendario-v2/piezas/"
DIA = "Lunes Martes Miércoles Jueves Viernes Sábado Domingo".split(); MES = {12: "diciembre", 1: "enero"}; LUGAR = "📍 Paseo Real Marina, Aguadilla"
QB = dict(Ir="Que vengan", Antojar="Que se antojen", Comentar="Que comenten", Compartir="Que lo manden", Guardar="Que lo guarden", Conversar="Que cuenten algo suyo")
def fuente(k): return [x for x in glob.glob(f"{ART}/*{A[k][0]}*")][0]
def corte(im, r, fy=.6):
    w, h = im.size
    if w / h < r: n = w / r; y = (h - n) * fy; return im.crop((0, int(y), w, int(y + n)))
    n = h * r; return im.crop((int((w - n) / 2), 0, int((w + n) / 2), h))
def media(p):
    d, (k, a) = p["d"], p["src"].split(":")
    if k == "video":
        if not os.path.exists(f"web/reels/{d}.mp4"): subprocess.run(["ffmpeg","-v","error","-y","-i",fuente(a),"-vf","scale=720:1280,fps=30","-c:v","libx264","-preset","veryfast","-crf","25","-maxrate","3M","-bufsize","6M","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",f"web/reels/{d}.mp4"], check=True)
        subprocess.run(["ffmpeg","-v","error","-y","-ss","1.2","-i",f"web/reels/{d}.mp4","-frames:v","1","-q:v","3",f"web/img/{d}.jpg"], check=True); ims = []
    elif k == "arte":
        im = Image.open(fuente(a)).convert("RGB"); im = corte(im, .75) if im.width / im.height < .74 else im; ims = [im]
    else: ims = [Image.open(x) for x in sorted(glob.glob(f"piezas/{a}*.jpg"))]
    for i, im in enumerate(ims, 1): im.resize((1080, round(1080 * im.height / im.width)), 3).save(f"web/img/{d}{'-%d' % i if len(ims) > 1 else ''}.jpg", quality=87)
    p["n"] = len(ims); t = Image.open(f"web/img/{d}{'-1' if len(ims) > 1 else ''}.jpg")
    corte(t, 1, .5 if k != "video" else .55).resize((400, 400), 3).save(f"web/img/{d}-t.jpg", quality=80)
with ThreadPoolExecutor(2) as ex: list(ex.map(media, P))
def img(n, alt):
    w, h = Image.open(f"web/img/{n}.jpg").size; return f'<img src="img/{n}.jpg" width="{w}" height="{h}" alt="{E(alt)}" loading=lazy>'
feed = tabla = arts = ""; br = lambda s: E(s).replace("\n", "<br>"); fases = iter(FASES); lim = ""
for p in P:
    d = dt.date.fromisoformat(p["d"]); largo = f"{DIA[d.weekday()]} {d.day} de {MES[d.month]}"; sid = "d" + p["d"][5:]; k, a = p["src"].split(":")
    if p["d"] > lim: fa = next(fases); lim = fa[3]; arts += f'<div class=fase><h3>{fa[1]}</h3><p><b>{fa[0]}.</b> {fa[2]}</p></div>'
    feed += f'<a href="#{sid}"{" class=e" if p["tipo"] == "Dinámica" else ""}><img src="img/{p["d"]}-t.jpg" width="400" height="400" alt="{E(p["t"])}"><span>{d.day} {MES[d.month][:3]}</span></a>'
    tabla += f'<tr><td><b>{largo}</b></td><td>{p["tipo"]}</td><td><a href="#{sid}">{E(p["t"])}</a></td><td>{QB[p["meta"]]}</td><td>{E(p["hist"])}</td><td>{p["hora"]}</td></tr>'
    if k == "video": m = f'<video controls playsinline preload="none" poster="img/{p["d"]}.jpg" src="reels/{p["d"]}.mp4" width="720" height="1280" aria-label="{E(p["t"])}"></video>'
    elif p["n"] > 1: m = '<div class="car" tabindex="0" aria-label="Carrusel">' + "".join(img(f'{p["d"]}-{i}', f'Lámina {i}: {p["t"]}') for i in range(1, p["n"] + 1)) + f'</div><div class="nav"><button data-d="-1">Anterior</button><button data-d="1">Siguiente</button><small>{p["n"]} láminas</small></div>'
    else: m = img(p["d"], p["t"])
    ar = []
    if k == "pieza":
        fs = sorted(os.path.basename(x) for x in glob.glob(f"piezas/{a}*.jpg")); ar.append("Final: " + ", ".join(f'<a href="{REPO}{x}">{"imagen" if len(fs) == 1 else "lámina %d" % i}</a>' for i, x in enumerate(fs, 1)))
    if p["artes"]: ar.append(("Tu arte en Drive: " if k != "pieza" else "Hecho con: ") + ", ".join(f'<a href="{DRIVE % A[x][1]}">{A[x][0].split("_-_")[0]}</a>' for x in p["artes"]))
    cuerpo = "\n\n".join(p["cap"] + [p["cta"], LUGAR]); ig = cuerpo + "\n\n" + p["tags"]; fb = cuerpo + "\n\n" + " ".join(p["tags"].split()[:2])
    dl = f'<dt>En la historia</dt><dd>{E(p["hist"])}</dd><dt>Qué buscamos</dt><dd>{QB[p["meta"]]}. {E(p["why"])}</dd><dt>Hora sugerida</dt><dd>{p["hora"]}</dd><dt>Archivo</dt><dd>{"<br>".join(ar)}</dd>' + (f'<dt>Antes de publicar</dt><dd class="nota">{E(p["nota"])}</dd>' if p["nota"] else "")
    arts += f'''<article id="{sid}"><div class="m{" v" if k == "video" else ""}">{m}</div><div class="t">
<p class="k"><b>{largo}</b> {p["tipo"]} · {E(p["t"])}</p><h3>{br(p["cap"][0])}</h3>{"".join(f"<p>{br(x)}</p>" for x in p["cap"][1:])}<p class="cta">{br(p["cta"])}</p><p>{LUGAR}</p><p class="tags">{E(p["tags"])}</p>
<div class="b"><button data-c="ig{sid}">Copiar para Instagram</button><button class="s" data-c="fb{sid}">Copiar para Facebook</button></div>
<details><summary>Ver los dos textos completos</summary><h4>Instagram</h4><pre id="ig{sid}">{E(ig)}</pre><h4>Facebook</h4><pre id="fb{sid}">{E(fb)}</pre></details><dl>{dl}</dl></div></article>
'''
num = lambda n: f"{n/1e6:.1f} millones" if n >= 1e6 else f"{round(n/1000)} mil"
refs = "".join(f'<li><a href="{IG % r[2]}">{r[0]}</a> <small>{r[1]} · {num(r[3])} de vistas</small><div class="bar"><i style="width:{r[4]/REF[0][4]*100:.1f}%"></i><b>{r[4]:,} compartidos</b></div><p>{E(r[5])}.</p></li>' for r in REF)
pag = open("plantilla.html").read()
for x, y in dict(FEED=feed, TABLA=tabla, ARTS=arts, REFS=refs).items(): pag = pag.replace("{{" + x + "}}", y)
assert "{{" not in pag and [p["d"] for p in P] == [str(dt.date(2026, 12, 23) + dt.timedelta(i)) for i in range(24)]
usados = {x for p in P for x in p["artes"]}; print("artes sin usar:", set(A) - usados, {t: sum(p["tipo"] == t for p in P) for t in {p["tipo"] for p in P}})
open("web/index.html", "w").write(pag)

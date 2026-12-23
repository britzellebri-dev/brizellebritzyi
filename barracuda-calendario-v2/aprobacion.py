"""python3 aprobacion.py NUMERO_WHATSAPP → web-aprobacion/ (correr build.py primero)"""
import datetime as dt, glob, html, os, shutil, sys
from PIL import Image
from posts import P
TEL = sys.argv[1]; E = html.escape; OUT = "web-aprobacion"
DIAS = "12-23 12-25 12-28 12-31 01-01 01-02 01-06 01-07 01-08 01-09 01-10 01-11 01-13 01-15".split()
DIA = "Lunes Martes Miércoles Jueves Viernes Sábado Domingo".split(); MES = {12: "diciembre", 1: "enero"}
for x in ("img", "reels"): shutil.rmtree(f"{OUT}/{x}", ignore_errors=True); os.makedirs(f"{OUT}/{x}")
def img(f, alt):
    shutil.copy(f"web/img/{f}", f"{OUT}/img/{f}"); w, h = Image.open(f"web/img/{f}").size
    return f'<img src="img/{f}" width="{w}" height="{h}" alt="{E(alt)}" loading="lazy">'
arts = ""; sel = [p for p in P if p["d"][5:] in DIAS]; assert len(sel) == len(DIAS) == 14
for p in sel:
    d = dt.date.fromisoformat(p["d"]); i = p["d"][5:]; t = E(p["t"]); corto = f"{d.day} de {MES[d.month]}"; br = lambda s: E(s).replace("\n", "<br>")
    car = sorted(os.path.basename(x) for x in glob.glob(f'web/img/{p["d"]}-[0-9].jpg'))
    if p["src"].startswith("video"):
        img(p["d"] + ".jpg", ""); shutil.copy(f'web/reels/{p["d"]}.mp4', f"{OUT}/reels/")
        m = f'<video controls playsinline preload="none" poster="img/{p["d"]}.jpg" src="reels/{p["d"]}.mp4" aria-label="{t}"></video>'
    elif car: m = f'<div class="car" tabindex="0" aria-label="Carrusel de {len(car)} imágenes">' + "".join(img(f, f'{p["t"]}, imagen {k}') for k, f in enumerate(car, 1)) + f'</div><div class="nav"><button type="button" data-d="-1">Anterior</button><span>1 de {len(car)}</span><button type="button" data-d="1">Siguiente</button></div>'
    else: m = img(p["d"] + ".jpg", p["t"])
    cap = "".join(f"<p>{br(x)}</p>" for x in p["cap"] + [p["cta"], "📍 Paseo Real Marina, Aguadilla"])
    arts += f'''<article id="p-{i}" data-n="{corto}" data-t="{t}"><div class="m">{m}</div><div class="t"><p class="k"><b>{DIA[d.weekday()]} {corto}</b> {"Carrusel" if car else p["tipo"]}</p><h2>{t}</h2><div class="cap">{cap}<p class="tags">{E(p["tags"])}</p></div>
<fieldset><legend>¿La publicamos así?</legend><div class="op"><label class="si"><input type="radio" name="r-{i}" value="si"><span>Aprobado</span></label><label class="no"><input type="radio" name="r-{i}" value="no"><span>No aprobado</span></label></div>
<label class="c" for="c-{i}">Comentario (opcional)</label><textarea id="c-{i}" rows="2" maxlength="600"></textarea><p class="er" hidden>Cuéntanos por qué, para poder corregirla.</p></fieldset></div></article>
'''
pag = open("plantilla-aprobacion.html").read().replace("{{ARTS}}", arts).replace("{{N}}", str(len(sel))).replace("{{TEL}}", TEL).replace("{{TELV}}", f"{TEL[1:4]}-{TEL[4:7]}-{TEL[7:]}")
assert "{{" not in pag; open(f"{OUT}/index.html", "w").write(pag)

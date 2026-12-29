"""Construye web/index.html a partir de guias/*.md y las láminas. Requiere: pip install markdown"""
import markdown, re, os, html
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def guia(n):
    s=open(f'{R}/guias/{n}.md').read()
    s=re.sub(r'^# .*\n','',s)
    s=re.sub(r'\n(#{2,3}) ',lambda m:'\n'+m[1]+'# ',s)
    h=markdown.markdown(s,extensions=['tables','fenced_code','sane_lists'])
    h=h.replace('<li>[ ] ','<li class="chk">').replace('<table>','<div class="scroll"><table class="stack">').replace('</table>','</table></div>')
    h=re.sub(r'<code>(#[0-9A-F]{6})</code>',r'<button class="hex" type="button" data-hex="\1"><i style="background:\1"></i>\1</button>',h)
    return h.replace('<pre>','<div class="pre"><button class="copy" type="button">Copiar</button><pre>').replace('</pre>','</pre></div>')
def figs(d,pre):
    N={'riendose':'Riéndose','guino':'Guiñando un ojo','senalando':'Señalando','sosteniendo-objeto':'Sosteniendo un objeto','mirando-a-camara':'Mirando a cámara','saludando':'De pie, saludando'}
    o=''
    for f in sorted(os.listdir(f'{R}/laminas/{d}')):
        k=f[3:-4]; t=N.get(k,k.capitalize())
        o+=f'<figure><img src="img/{pre}_{f[:-4]}.jpg" alt="Briti: {t.lower()}" loading="lazy"><figcaption>{t}</figcaption></figure>'
    return o
def lam(f,t): return f'<figure><img src="img/{f}.jpg" alt="{t}" loading="lazy"><figcaption>{t}</figcaption></figure>'
CSS='''*{box-sizing:border-box;min-width:0}html{scroll-padding-top:70px}
body{margin:0;color-scheme:light;background:#fff;color:#2b1140;font:17px/1.55 Nunito,system-ui,sans-serif;overflow-x:clip}
h1,h2,h3,h4{font-family:"Baloo 2",Nunito,sans-serif;color:#580d91;line-height:1.1;text-wrap:balance}h2{font-size:clamp(32px,5vw,46px);margin:0 0 20px}h3{font-size:27px;margin:36px 0 10px}h4{font-size:21px;margin:26px 0 8px}
img{max-width:100%;display:block}p,li{max-width:70ch}
header{background:#580d91;color:#fff;display:grid;grid-template-columns:1fr 1fr;align-items:center}
header .t{padding:clamp(24px,5vw,72px)}header img.r{width:100%;height:100%;object-fit:cover;object-position:35% 50%}header .logo{width:min(400px,80%)}
h1{color:#fff;font-size:clamp(34px,5vw,52px);margin:24px 0 10px}header p{font-size:19px;margin:0}
nav{position:sticky;top:0;z-index:2;background:#fcde0a;display:flex;gap:4px;overflow-x:auto;padding:0 max(3vw,12px)}nav a{flex:none;color:#3c0866;font-weight:800;text-decoration:none;padding:12px;min-height:44px}
nav a:hover{text-decoration:underline}a:focus-visible,button:focus-visible{outline:3px solid #e92996;outline-offset:2px}
section{padding:clamp(36px,5vw,72px) max(5vw,16px)}section>*{max-width:1240px;margin-inline:auto}section.c{background:#fff1e8}section.m{background:#f3e6fd}
figure{margin:0}figcaption{font-weight:800;color:#580d91;padding:8px 2px}
.g5,.g2,.g3{display:grid;gap:18px;grid-template-columns:repeat(5,minmax(0,1fr))}.g3{grid-template-columns:repeat(3,minmax(0,1fr))}.g2{grid-template-columns:repeat(2,minmax(0,1fr))}
li .hex{min-height:0;gap:5px;vertical-align:middle}li .hex i{width:18px;height:18px;border-radius:5px}.g5 img{background:#fff;border-radius:16px;width:100%;aspect-ratio:2/3;object-fit:contain}.g5.e img{aspect-ratio:5/8}.g2 img,.g3 img,.w img{border-radius:18px}
.g3{margin-top:18px}
table{border-collapse:collapse;width:100%;margin:10px 0 18px}th{text-align:start;color:#580d91;border-bottom:3px solid #fcde0a}th,td{padding:9px 14px 9px 0;vertical-align:top}td{border-bottom:1px solid #58109126}
.scroll{overflow-x:auto}blockquote{margin:14px 0;padding:14px 20px;background:#fcde0a;border-radius:16px;max-width:70ch}blockquote p{white-space:pre-line;margin:0}
code{font-size:.9em;background:#58109114;padding:1px 5px;border-radius:5px;overflow-wrap:anywhere}
.pre{position:relative;margin:12px 0 20px}pre{margin:0;background:#2f0b4d;color:#fff;border-radius:16px;padding:56px 20px 20px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:15px}pre code{background:none;padding:0;font-size:1em}
.copy{position:absolute;top:8px;right:8px;background:#fcde0a;color:#3c0866;border:0;border-radius:12px;font:800 15px Nunito,sans-serif;padding:0 16px;min-height:44px;cursor:pointer}
.hex{display:inline-flex;align-items:center;gap:10px;border:0;background:none;color:inherit;font:700 16px ui-monospace,monospace;padding:0;min-height:44px;cursor:pointer}.hex i{width:44px;height:44px;border-radius:12px;border:1px solid #0002}
.chk{list-style:none;margin-left:-1.1em}.chk::before{content:"";display:inline-block;width:15px;height:15px;border:2px solid #580d91;border-radius:4px;margin-right:9px;vertical-align:-2px}
@media(max-width:800px){header{grid-template-columns:1fr}header img.r{aspect-ratio:1}.g5{grid-template-columns:repeat(2,minmax(0,1fr))}.g3{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.g2{grid-template-columns:1fr}.stack thead{display:none}.stack tr{display:block;padding:10px 0;border-bottom:1px solid #58109126}.stack td{display:block;border:0;padding:2px 0}.stack td:first-child{font-weight:800}}
@media print{nav,.copy{display:none}section{break-before:page}section#vistas,section#poses{break-before:auto}body{font-size:12px}section{padding:22px 30px}h2{font-size:28px}h3{font-size:19px;break-after:avoid}h4{break-after:avoid}figure,tr,.pre{break-inside:avoid}pre{padding:14px;font-size:10.5px}.hex{min-height:0;font-size:11px}.hex i{width:22px;height:22px;border-radius:6px}header,section,pre,blockquote,.hex i{print-color-adjust:exact;-webkit-print-color-adjust:exact}header{grid-template-columns:1fr 1fr}.g5{grid-template-columns:repeat(5,1fr)}h1{font-size:34px}}'''
S=[('vistas','Vistas oficiales','','<div class="w">'+lam('01_vistas','Frontal, tres cuartos, lateral y posterior')+lam('12_accesorios','Accesorios y objetos propios')+'</div>'),
('expresiones','Diez expresiones, la misma cara','c','<div class="g5 e">'+figs('expresiones','exp')+'</div>'),
('poses','Diez poses','','<div class="g5">'+figs('poses','pos')+'</div>'),
('ficha','Ficha de personaje','m',f'<div>{guia("01_ficha-de-personaje")}</div>'),
('colores','Paleta oficial','',f'<div>{guia("02_paleta")}</div>'),
('voz','Voz y personalidad','c',f'<div>{guia("03_voz-y-personalidad")}</div>'),
('mundo','El mundo: Destelia','','<div>'+lam('07_mundo_claro-del-portal','Claro del Portal, escenario principal')+'<div class="g3">'+''.join(lam(a,b) for a,b in [('08_mundo_sala-de-los-destellos','Sala de los Destellos'),('09_mundo_bosque-susurro','Bosque Susurro'),('10_mundo_playa-maraca','Playa Maraca'),('11_mundo_colina-dormilona','Colina Dormilona'),('13_mundo_casa-caracola','Casa Caracola'),('14_objetos','Objetos interactivos')])+'</div>'+guia('04_mundo')+'</div>'),
('prompts','Prompts maestros','m',f'<div>{guia("05_prompts")}</div>')]
nav=''.join(f'<a href="#{i}">{n}</a>' for i,n in zip([s[0] for s in S],['Vistas','Expresiones','Poses','Ficha','Colores','Voz','Mundo','Prompts']))
body=''.join(f'<section id="{i}" class="{c}"><h2>{t}</h2>{h}</section>' for i,t,c,h in S)
open(f'{R}/web/index.html','w').write(f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Briti: biblia de personaje</title>
<meta name="claude:search" content="Biblia de personaje de Briti, una criatura de peluche morado para una serie infantil 3D. Reúne vistas, expresiones, poses, paleta HEX, voz, escenarios y prompts que se copian con un botón. También: character bible, hoja de personaje, guía de estilo.">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@800&family=Nunito:wght@400;700;800&display=swap"><style>{CSS}</style></head><body>
<header><div class="t"><img class="logo" src="img/logo.png" alt="Briti"><h1>Biblia de personaje</h1><p>¡Descubre, juega y aprende!</p></div><img class="r" src="img/ref.jpg" alt="Referencia oficial de Briti, con alas, audífonos y tenis de colores"></header>
<nav aria-label="Secciones">{nav}</nav>{body}
<script>{{document.addEventListener('click',async e=>{{const b=e.target.closest('.copy,.hex');if(!b)return;const x=b.dataset.hex||b.nextElementSibling.textContent.trim(),n=b.lastChild,o=n.textContent;if(o==='Copiado')return;try{{await navigator.clipboard.writeText(x);n.textContent='Copiado'}}catch{{n.textContent='No se pudo'}}setTimeout(()=>n.textContent=o,1300)}})}}</script></body></html>''')

"""Monta los dos videos de almuerzo de Survival a partir de los originales 4K.
Uso: python3 montar.py <carpeta_originales> <carpeta_temporal> [carne|arroz]"""
import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
RAW,TMP=sys.argv[1],sys.argv[2]; ONLY=sys.argv[3:] or ["carne","arroz"]
H=os.path.dirname(os.path.abspath(__file__)); os.makedirs(TMP,exist_ok=True)
AZUL,TURQ,ARENA=(13,45,77),(47,167,199),(242,230,209)
# toma: clip, inicio, duración final (s), velocidad, zoom, cx, cy, inicio del audio (None = igual que la imagen)
V={
"carne":{"nombre":"Survival_Almuerzo-Carne-Frita","gan":0,"tomas":[
 ("7981",1.30,2.6,.5,1,.5,.5,8.2),
 ("7994",1.0,1.2,1,1,.5,.5,None),
 ("7976",0.55,1.8,1.2,1.25,.42,.62,None),
 ("7979",2.2,1.3,1,1.15,.5,.75,None),
 ("7980",0.15,1.5,1,1.25,.5,.75,None),
 ("7981",9.0,1.5,1,1,.5,.5,None),
 ("7982",0.9,1.5,.7,1,.5,.5,None),
 ("7982",3.8,1.2,1,1,.5,.5,None),
 ("7982",18.2,1.8,.6,1.1,.5,.6,None),
 ("7989",0.85,2.2,1.15,1,.40,.5,None),
 ("7990",0.9,1.3,1,1,.5,.5,None),
 ("7990",4.4,1.4,1,1,.5,.5,None),
 ("7990",11.8,2.3,.7,1,.5,.5,None),
 ("7993",1.5,2.6,.7,1,.5,.5,None),
 ("7991",1.4,3.4,.95,1,.5,.5,None)],
 "textos":[
 (0,2.6,"gancho",["Cómo sobrevivir","la hora de almuerzo"]),
 (3.8,5.5,"paso",["Paso 1","Arroz blanco"]),
 (5.65,14.35,"paso",["Paso 2","Carne frita con cebolla"]),
 (14.45,16.5,"paso",["Paso 3","Tostones"]),
 (16.6,21.5,"paso",["Paso 4","Habichuelas por encima"]),
 (21.6,24.1,"frase",["Sobreviviste."]),
 (24.9,27.6,"cta",["Hoy se almuerza","en Survival"])]},
"arroz":{"nombre":"Survival_Almuerzo-Arroz-Carne-Guisada","gan":0,"tomas":[
 ("8083",3.45,2.2,.5,2.7,.42,.93,None),
 ("8089",0.05,2.4,.5,1,.5,.5,None),
 ("8083",1.7,1.8,.5,1.7,.40,.42,None),
 ("8088",0.1,1.8,.5,2.1,.55,.70,None),
 ("8083",0.35,1.8,.5,2.3,.22,.98,None),
 ("8088",3.6,3.0,.95,1,.5,.5,None),
 ("8096",1.2,3.2,.9,1,.5,.5,None)],
 "textos":[
 (0,2.2,"gancho",["“Hoy voy a","almorzar liviano”"]),
 (2.3,4.5,"frase",["Y llegó esto."]),
 (4.65,6.35,"paso",["","Carne guisada"]),
 (6.45,8.15,"paso",["","Arroz"]),
 (8.25,9.95,"paso",["","Amarillos"]),
 (10.9,12.95,"frase",["La ensalada","también me la comí."],1370),
 (13.1,16.2,"cta",["Hoy se almuerza","en Survival"])]}}
def run(c): 
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode: sys.exit(r.stderr[-1500:])
def toma(v,i,t):
    clip,ss,d,sp,z,cx,cy,as_=t; o=f"{TMP}/{v}_{i:02d}.mp4"; f=f"{RAW}/IMG_{clip}.MOV"
    cw=f"min(iw\\,ih*9/16)/{z}"; ch=f"min(ih\\,iw*16/9)/{z}"
    vf=(f"setpts=(PTS-STARTPTS)/{sp},fps=30,crop=w={cw}:h={ch}:x=(iw-ow)*{cx}:y=(ih-oh)*{cy},scale=1080:1920:flags=lanczos,"
        "eq=contrast=1.04:saturation=1.06,colorbalance=rm=.015:bm=-.015,unsharp=3:3:.35,setsar=1,format=yuv420p")
    a=as_ if as_ is not None else ss
    n=round(d*30); d=n/30; o=o.replace(".mp4",".mov"); firma=repr((t,vf))
    if os.path.exists(o) and os.path.exists(o+".txt") and open(o+".txt").read()==firma: return o,n
    run(["ffmpeg","-y","-nostdin","-v","error","-ss",str(ss),"-t",str(d*sp+.2),"-i",f,"-ss",str(a),"-t",str(d),"-i",f,
     "-filter_complex",f"[0:v]{vf}[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=90,apad=whole_dur={d},atrim=0:{d},afade=t=in:d=0.03,afade=t=out:st={d-.04}:d=0.04[a]",
     "-map","[v]","-map","[a]","-frames:v",str(n),"-c:v","libx264","-preset","veryfast","-crf","14","-c:a","pcm_s16le",o])
    open(o+".txt","w").write(firma); return o,n
F=lambda w,s:ImageFont.truetype(f"{H}/fonts/Montserrat-{w}.ttf",s)
def cartel(tipo,ls,out,y0=330):
    im=Image.new("RGBA",(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    def sombra(items):
        nonlocal im,d
        sh=Image.new("RGBA",im.size,(0,0,0,0)); s=ImageDraw.Draw(sh)
        for p,t,f,c in items: s.text((p[0],p[1]+4),t,font=f,fill=(5,18,32,255),anchor="mm",stroke_width=5,stroke_fill=(5,18,32,200))
        sh=sh.filter(ImageFilter.GaussianBlur(9)); im=Image.alpha_composite(Image.alpha_composite(im,sh),sh); d=ImageDraw.Draw(im)
        for p,t,f,c in items: d.text(p,t,font=f,fill=c,anchor="mm")
    if tipo in("gancho","frase"):
        f=F(800,84 if tipo=="gancho" else 76); sombra([((540,y0+i*98),l,f,"white") for i,l in enumerate(ls)])
    if tipo=="paso":
        k,l=ls; f=F(800,62); y=330
        if k:
            g=F(700,38); w=d.textlength(k,font=g)
            d.rounded_rectangle((540-w/2-28,y-32,540+w/2+28,y+32),32,fill=ARENA+(255,)); d.text((540,y),k,font=g,fill=AZUL,anchor="mm"); y+=84
        sombra([((540,y),l,f,"white")])
    if tipo=="cta":
        f=F(800,74); sombra([((540,430+i*88),l,f,"white") for i,l in enumerate(ls)])
        lg=Image.open(f"{H}/assets/survival-logo.png").convert("RGB"); w=200; lg=lg.resize((w,int(lg.height*w/lg.width)),Image.LANCZOS)
        W,Hh=w+36,lg.height+24; x,y=540-W//2,170
        bg=lg.getpixel((2,2)); d.rounded_rectangle((x,y,x+W,y+Hh),28,fill=bg+(255,)); im.paste(lg,(x+18,y+12))
    im.save(out)
def montar(v):
    c=V[v]
    with ThreadPoolExecutor(2) as ex: R=list(ex.map(lambda q:toma(v,*q),enumerate(c["tomas"])))
    tot=sum(n for _,n in R)/30; print(v,"duración",round(tot,2)); acc=0
    for (p,n),t in zip(R,c["tomas"]): print("  %.2f"%acc,t[0],t[1]); acc+=n/30
    open(f"{TMP}/{v}.txt","w").writelines(f"file '{p}'\n" for p,_ in R)
    base=f"{TMP}/{v}_base.mov"; run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{TMP}/{v}.txt","-c","copy",base])
    enc=["-c:v","libx264","-preset","fast","-crf","19","-maxrate","16M","-bufsize","24M","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart","-c:a","aac","-b:a","192k","-ar","48000","-t",f"{tot:.3f}"]
    af="loudnorm=I=-16:TP=-1.5:LRA=11" if v=="carne" else "loudnorm=I=-24:TP=-2:LRA=11"
    limpia=f"{H}/entregas/{c['nombre']}_Limpia_SinVoz_9x16.mp4"; txt=f"{H}/entregas/{c['nombre']}_Textos_SinVoz_9x16.mp4"
    cmd=["ffmpeg","-y","-nostdin","-v","error","-i",base]; fc=f"[0:a]{af}[a];[0:v]null[v0]"
    for i,(a,b,t,ls,*y) in enumerate(c["textos"]):
        b=min(b,tot); png=f"{TMP}/{v}_t{i}.png"; cartel(t,ls,png,*y); cmd+=["-loop","1","-framerate","30","-t",f"{b-a:.3f}","-i",png]
        fi="" if a==0 else "fade=t=in:st=0:d=0.12:alpha=1,"
        fo="" if b>=tot-.05 else f"fade=t=out:st={b-a-.12:.3f}:d=0.12:alpha=1,"
        fc+=f";[{i+1}:v]format=rgba,{fi}{fo}setpts=PTS+{a}/TB[o{i}];[v{i}][o{i}]overlay=eof_action=pass[v{i+1}]"
    A=lambda:run(cmd+["-filter_complex",fc,"-map",f"[v{len(c['textos'])}]","-map","[a]"]+enc+[txt])
    B=lambda:run(["ffmpeg","-y","-nostdin","-v","error","-i",base,"-af",af]+enc+[limpia])
    with ThreadPoolExecutor(2) as ex: [x.result() for x in (ex.submit(A),ex.submit(B))]
for v in ONLY: montar(v)

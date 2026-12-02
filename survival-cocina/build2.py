# Survival Bistro Bar · Food cinematic reel con ASMR · 9:16, 1080x1920, 30 fps
# Regla de sonido: cada toma lleva SOLO su propio sonido original. Si el clip tiene voces
# o viene mudo, va en silencio y la música lo sostiene. Nunca se presta sonido de otra toma.
import subprocess, glob, os, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
RAW = "../raw"; FONTS = "../fonts"; FPS = 30
def src(c): return glob.glob(f"{RAW}/{c}.*")[0]

# (clip, entrada, duración_en_pantalla, velocidad, audio "own"|"mute", nota)
EDL = [
    # 0–3 s · gancho
    ("IMG_9195", 0.2, 1.6, 0.5, "own",  "freidora, cámara lenta"),
    ("IMG_9197", 2.9, 1.2, 1.0, "own",  "tostones cayendo al bowl"),
    # 3–8 s · preparación y fuego
    ("IMG_9199", 1.4, 1.0, 1.0, "own",  "tostones salteados en el bowl"),
    ("IMG_9205", 6.2, 0.9, 1.0, "own",  "tortillas en la plancha"),
    ("IMG_4235", 0.0, 1.0, 1.0, "own",  "chef salteando en la sartén"),
    ("IMG_4241", 0.0, 1.0, 1.0, "mute", "sartenes al fuego (clip sin sonido)"),
    ("IMG_4261", 1.0, 1.3, 0.7, "mute", "queso sobre la carne, cámara lenta (clip con voces)"),
    # 8–14 s · salsas y detalles
    ("copy_739B9617-0995-490E-B3AA-4F1DBE01DA01", 6.0, 1.5, 1.0, "mute", "salsa sobre croquetas (clip sin sonido)"),
    ("IMG_9254", 1.5, 1.3, 1.0, "mute", "crema de ajo sobre el lomo (clip con voces)"),
    ("IMG_6753", 0.0, 1.2, 1.0, "own",  "hielo en la barra"),
    ("IMG_6754", 1.0, 1.2, 0.5, "own",  "batida de chocolate, cámara lenta"),
    ("IMG_4185", 0.4, 1.0, 1.0, "own",  "cóctel en capas"),
    # 14–21 s · emplatado
    ("IMG_9235", 0.0, 1.4, 1.0, "own",  "ensalada al plato con guantes"),
    ("IMG_4256", 2.0, 1.3, 1.0, "mute", "emplatado desde la sartén (clip con voces)"),
    ("IMG_9232", 0.0, 1.3, 1.0, "own",  "pargo con ensalada"),
    ("IMG_6811", 3.0, 1.4, 1.0, "own",  "cuchillo cortando en la mesa"),
    # 21–27 s · hero y cierre
    ("IMG_4305", 2.4, 2.0, 0.6, "own",  "hero: waffle con pollo, cámara lenta"),
    ("IMG_4314", 3.6, 1.6, 1.0, "mute", "plato frente al logo"),
    ("IMG_6826", 5.2, 4.1, 1.0, "mute", "cierre: letrero neón (clip sin sonido)"),
]
TOTAL = round(sum(e[2] for e in EDL), 3)

# Tonos cálidos y naturales, contraste elegante, viñeta suave
GRADE = ("eq=contrast=1.10:brightness=-0.03:saturation=1.05:gamma=0.95,"
         "colorbalance=rs=-0.015:bs=0.02:rm=0.02:bm=-0.01:rh=0.03:gh=0.01:bh=-0.025,"
         "vignette=angle=PI/5,unsharp=5:5:0.3")
def run(cmd): subprocess.run(cmd, check=True)

os.makedirs("segs2", exist_ok=True)
for i, (c, t, d, sp, au, _) in enumerate(EDL):
    sd = d * sp
    vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,"
          f"crop=1080:1920,{GRADE},format=yuv420p,trim=duration={d}")
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(t), "-t", str(sd + 0.2), "-i", src(c),
         "-an", "-vf", vf, "-r", str(FPS), "-c:v", "libx264", "-crf", "15", "-preset", "medium", f"segs2/v{i:02d}.mp4"])
    if au == "mute":
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
             "-t", str(d), f"segs2/a{i:02d}.wav"])
        continue
    # limpieza, EQ, compresión moderada y volumen parejo sobre el sonido original de la toma
    af = "aresample=48000,aformat=channel_layouts=stereo,"
    if sp != 1: af += f"atempo={sp},"
    af += ("highpass=f=70,afftdn=nr=10:nf=-45,equalizer=f=250:t=q:w=1:g=-2,"
           "equalizer=f=4500:t=q:w=1.2:g=3,acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=4,"
           "dynaudnorm=f=150:g=7:p=0.7:m=10,"
           f"apad,atrim=0:{d},afade=t=in:d=0.02,afade=t=out:st={d-0.04}:d=0.04")
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(t), "-t", str(sd + 0.1), "-i", src(c),
         "-vn", "-af", af, f"segs2/a{i:02d}.wav"])

with open("segs2/v.txt", "w") as f:
    f.writelines(f"file 'v{i:02d}.mp4'\n" for i in range(len(EDL)))
run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "segs2/v.txt", "-c", "copy", "video2.mp4"])
ins = sum((["-i", f"segs2/a{i:02d}.wav"] for i in range(len(EDL))), [])
run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex",
     "".join(f"[{i}:a]" for i in range(len(EDL))) + f"concat=n={len(EDL)}:v=0:a=1[o]", "-map", "[o]", "asmr2.wav"])
run(["python3", "-I", "music2.py", str(TOTAL), "music2.wav"])
# la música baja sola cuando suena la comida (ducking por el ASMR)
run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", "asmr2.wav", "-i", "music2.wav", "-filter_complex",
     "[0:a]asplit[a][sc];[1:a]volume=0.30[m];[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=250[md];"
     "[a][md]amix=inputs=2:normalize=0,alimiter=limit=0.9[o]", "-map", "[o]", "mix2.wav"])

SB = f"{FONTS}/Poppins-SemiBold.ttf"; RG = f"{FONTS}/Poppins-Regular.ttf"; PF = f"{FONTS}/Playfair-Italic.ttf"
end0 = TOTAL - 3.0
def dt(text, font, size, y, t0, color="0xF7F5F2", spacing=0):
    a = f"if(lt(t,{t0}),0,min(1,(t-{t0})/0.6))"
    return (f"drawtext=fontfile={font}:text='{text}':fontsize={size}:fontcolor={color}:x=(w-text_w)/2:y={y}:"
            f"alpha='{a}':shadowcolor=black@0.5:shadowx=0:shadowy=2")
grad = ",".join(f"drawbox=x=0:y={1920-800+k*80}:w=iw:h=80:color=black@{0.055*(k+1):.3f}:t=fill:enable='gte(t,{end0})'" for k in range(10))
line = f"drawbox=x=(iw-120)/2:y=h-468:w=120:h=2:color=0xC8A96A@0.9:t=fill:enable='gte(t,{end0+0.5})'"
texts = ",".join([
    dt("SURVIVAL BISTRO BAR", SB, 58, "h-560", end0 + 0.2),
    line,
    dt("Una experiencia que se disfruta", PF, 50, "h-440", end0 + 0.7, color="0xE8D8B5"),
])
fade = f"fade=t=in:st=0:d=0.12,fade=t=out:st={TOTAL-0.6}:d=0.6"
for name, vf in [("Textos", f"{grad},{texts},{fade}"), ("Limpia", fade)]:
    out = f"../Survival_FoodReel_{name}_9x16.mp4"
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", "video2.mp4", "-i", "mix2.wav", "-vf", vf,
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-profile:v", "high",
         "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k",
         "-af", f"afade=t=out:st={TOTAL-0.7}:d=0.7", "-shortest", "-movflags", "+faststart", out + ".tmp.mp4"])
    m = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", out + ".tmp.mp4", "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", out + ".tmp.mp4", "-c:v", "copy", "-af", ln + ",aresample=48000",
         "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out])
    os.remove(out + ".tmp.mp4")
print("TOTAL", TOTAL)

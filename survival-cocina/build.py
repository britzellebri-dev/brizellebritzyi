# Survival Bistro Bar · "Un día en la cocina" · 9:16, 30 fps
import subprocess, glob, os, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
RAW = "../raw"; FONTS = "../fonts"
FPS = 30
def src(c): return glob.glob(f"{RAW}/{c}.*")[0]

# (clip, entrada, duración_en_pantalla, velocidad, audio, nota)
# audio: "own" = sonido original; ("CLIP", t) = sonido real de otro clip sin voces
SIZZLE = "IMG_9195"; AMB = "IMG_9194"
EDL = [
    ("IMG_9194", 3.0, 1.2, 1.0, "own", "comanda a la ventana"),
    ("IMG_4270", 1.2, 0.6, 1.0, (AMB, 0.2), "tickets"),
    ("IMG_9195", 0.2, 1.2, 0.5, "own", "freidora (cámara lenta)"),
    ("IMG_9197", 2.9, 1.2, 1.0, "own", "tostones al bowl"),
    ("IMG_4245", 0.3, 1.2, 1.0, (SIZZLE, 0.0), "parrilla"),
    ("IMG_4241", 0.0, 0.6, 1.0, (SIZZLE, 1.0), "sartenes al fuego"),
    ("IMG_4261", 1.0, 1.2, 1.0, (SIZZLE, 0.4), "queso sobre la carne"),
    ("IMG_9205", 6.2, 0.6, 1.0, "own", "tortillas"),
    ("IMG_4256", 1.7, 1.2, 1.0, (SIZZLE, 0.9), "emplatado de sartén"),
    ("copy_739B9617-0995-490E-B3AA-4F1DBE01DA01", 6.0, 1.2, 1.0, (AMB, 6.0), "salsa sobre croquetas"),
    ("IMG_9254", 1.5, 1.2, 1.0, ("IMG_9199", 1.4), "salsa sobre el pollo"),
    ("IMG_4268", 1.0, 1.2, 1.0, (AMB, 1.4), "sopa"),
    ("IMG_6753", 0.0, 1.2, 1.0, "own", "hielo"),
    ("IMG_6754", 1.0, 1.2, 0.5, "own", "batida de chocolate (cámara lenta)"),
    ("IMG_4186", 1.0, 1.2, 1.0, ("IMG_4183", 0.0), "cóctel en capas"),
    ("IMG_4299", 1.0, 1.2, 1.0, (AMB, 4.4), "servicio a la mesa"),
    ("IMG_4314", 3.6, 1.8, 1.0, "own", "plato frente al logo"),
    ("IMG_6826", 5.7, 3.6, 1.0, None, "cierre: letrero neón"),
]
TOTAL = round(sum(e[2] for e in EDL), 3)

GRADE = ("eq=contrast=1.12:brightness=-0.035:saturation=1.07:gamma=0.94,"
         "colorbalance=rs=-0.03:gs=0:bs=0.035:rh=0.035:gh=0.01:bh=-0.03,"
         "vignette=angle=PI/4.6,unsharp=5:5:0.35")

def run(cmd): subprocess.run(cmd, check=True)

os.makedirs("segs", exist_ok=True)
for i, (c, t, d, sp, au, _) in enumerate(EDL):
    sd = d * sp  # segundos de fuente
    vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,"
          f"crop=1080:1920,{GRADE},format=yuv420p,trim=duration={d}")
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(t), "-t", str(sd + 0.2), "-i", src(c),
         "-an", "-vf", vf, "-r", str(FPS), "-c:v", "libx264", "-crf", "15", "-preset", "medium", f"segs/v{i:02d}.mp4"])
    # audio
    if au is None:
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
             "-t", str(d), f"segs/a{i:02d}.wav"])
        continue
    ac, at = (c, t) if au == "own" else au
    asp = sp if au == "own" else 1.0
    need = d * asp
    af = (f"aresample=48000,aformat=channel_layouts=stereo,atempo={asp}," if asp != 1 else "aresample=48000,aformat=channel_layouts=stereo,")
    af += f"apad,atrim=0:{d},afade=t=in:d=0.03,afade=t=out:st={d-0.04}:d=0.04"
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-stream_loop", "3", "-ss", str(at), "-t", str(need + 0.1),
         "-i", src(ac), "-vn", "-af", af, f"segs/a{i:02d}.wav"])

with open("segs/v.txt", "w") as f:
    f.writelines(f"file 'v{i:02d}.mp4'\n" for i in range(len(EDL)))
run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "segs/v.txt", "-c", "copy", "video.mp4"])

# ASMR: normalizar cada toma para que suene parejo y al frente
asmr_in = []; flt = []
for i in range(len(EDL)):
    asmr_in += ["-i", f"segs/a{i:02d}.wav"]
    flt.append(f"[{i}:a]dynaudnorm=f=150:g=7:p=0.7:m=12[s{i}]")
flt.append("".join(f"[s{i}]" for i in range(len(EDL))) + f"concat=n={len(EDL)}:v=0:a=1,highpass=f=40[out]")
run(["ffmpeg", "-nostdin", "-v", "error", "-y", *asmr_in, "-filter_complex", ";".join(flt), "-map", "[out]", "asmr.wav"])

run(["python3", "-I", "music.py", str(TOTAL), "music.wav"])

# Mezcla: ASMR al frente, música baja (~ -14 dB por debajo)
run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", "asmr.wav", "-i", "music.wav", "-filter_complex",
     "[0:a]volume=1.0[a];[1:a]volume=0.20[m];[a][m]amix=inputs=2:normalize=0,alimiter=limit=0.9[o]",
     "-map", "[o]", "mix.wav"])

# Textos (versión con textos)
SB = f"{FONTS}/Poppins-SemiBold.ttf"; RG = f"{FONTS}/Poppins-Regular.ttf"; PF = f"{FONTS}/Playfair-Italic.ttf"
end0 = TOTAL - 2.3
def dt(text, font, size, y, t0, t1, alpha_max=1.0, color="0xF7F5F2"):
    a = f"if(lt(t,{t0}),0,if(lt(t,{t0}+0.35),(t-{t0})/0.35,if(lt(t,{t1}-0.3),1,if(lt(t,{t1}),({t1}-t)/0.3,0))))*{alpha_max}"
    text = text.replace(":", "\\:").replace("'", "’")
    return (f"drawtext=fontfile={font}:text='{text}':fontsize={size}:fontcolor={color}:x=(w-text_w)/2:y={y}:"
            f"alpha='{a}':shadowcolor=black@0.55:shadowx=0:shadowy=3")
dark_end = f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.55:t=fill:enable='gte(t,{end0})'"
fade_end = f"fade=t=in:st=0:d=0.15,fade=t=out:st={TOTAL-0.5}:d=0.5"
texts = ",".join([
    dt("Un día en la cocina", SB, 66, 300, 0.15, 2.3),
    dt("de Survival", PF, 70, 382, 0.25, 2.3),
    dt("Te esperamos", PF, 76, "h-560", end0 + 0.2, TOTAL + 1),
    dt("SURVIVAL BISTRO BAR", RG, 34, "h-462", end0 + 0.45, TOTAL + 1, color="0xE8D8B5"),
])
# degradado oscuro abajo para leer el cierre sin tapar el letrero
dark_end = ",".join(f"drawbox=x=0:y={1920-760+k*76}:w=iw:h=76:color=black@{0.06*(k+1):.2f}:t=fill:enable='gte(t,{end0})'" for k in range(10))
for name, vf in [("Textos", f"{dark_end},{texts},{fade_end}"), ("Limpia", fade_end)]:
    out = f"../Survival_Cocina_{name}_9x16.mp4"
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", "video.mp4", "-i", "mix.wav", "-vf", vf,
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-profile:v", "high",
         "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-af", f"afade=t=out:st={TOTAL-0.6}:d=0.6",
         "-shortest", "-movflags", "+faststart", out + ".tmp.mp4"])
    # -14 LUFS para redes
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

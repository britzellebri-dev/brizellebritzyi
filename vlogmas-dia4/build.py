import subprocess, os, sys
U = "/root/.claude/uploads/10e56014-4740-5dba-8e88-fa0f314cbc49/"
S = "/tmp/claude-0/s/115852419966/scratchpad/"
F = S + "fonts/"
SEG = S + "seg/"
os.makedirs(SEG, exist_ok=True)
CLEAN = len(sys.argv) > 1 and sys.argv[1] == "clean"

def g(prefix):
    return next(U + f for f in os.listdir(U) if f.startswith(prefix))

COVER = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1"
GRADE = "eq=contrast=1.04:saturation=1.06"

# (kind, src, start, dur, texts, extra_vf)
# texts: list of (text, font, size, y_expr)
T = lambda txt, font="Poppins-SemiBold", size=64, y="h*0.10", dark=False: (txt, font, size, y, dark)
D = lambda *a, **k: T(*a, dark=True, **k)
segs = [
    ("v", g("19bd3843"), 0.0, 3.0, [D("VLOGMAS", size=118, y="h*0.06"), D("día 4", "PlayfairDisplay-Italic", 84, "h*0.06+140")], ""),
    ("v", g("a48e6d23"), 0.0, 1.8, [T("cafecito navideño")], ""),
    ("v", g("5509879a"), 1.2, 3.2, [T("el menú de temporada", "Poppins-Regular", 56, "h*0.10")], ""),
    ("i", U + "5befa08f-image.jpg", 0, 3.0,
        [T("mi antojo de hoy", "PlayfairDisplay-Italic", 76, "h*0.76")], "menu"),
    ("v", g("1d52324a"), 0.0, 1.2, [], ""),
    ("v", g("bd9bbb94"), 0.0, 1.5, [T("+ galleta de muñeco de nieve", size=54, y="h*0.12")], ""),
    ("v", g("22e58e0f"), 0.3, 4.2, [T("ugly sweater: obligatorio", size=56, y="h*0.80")], ""),
    ("v", g("1ff07844"), 0.0, 3.8, [], ""),
    ("v", g("d77f48d8"), 0.5, 3.8, [T("modo navidad: ON", size=60, y="h*0.82")], ""),
    ("i", U + "368daf65-image.png", 0, 2.6, [T("y de paso... al carrito", size=58, y="h*0.05"), T("skincare para piel grasa", "Poppins-Regular", 46, "h*0.05+100")], "amazon"),
    ("v", g("19bd3843"), 7.2, 2.8, [D("¿qué hago mañana?", "PlayfairDisplay-Italic", 80, "h*0.06"), D("nos vemos en el día 5", "Poppins-Regular", 52, "h*0.06+115")], ""),
]

def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")

def drawtexts(texts, dur):
    out = []
    for txt, font, size, y, dark in texts:
        a = f"if(lt(t,0.25),t/0.25,if(gt(t,{dur-0.2}),({dur}-t)/0.2,1))"
        out.append(f"drawtext=fontfile={F}{font}.ttf:text='{esc(txt)}':fontsize={size}:" + ("fontcolor=0x4A1410:" if dark else "fontcolor=white:box=1:boxcolor=0x0F0F0F@0.55:boxborderw=22:") +
                   f"x=(w-text_w)/2:y={y}:alpha='{a}'")
    return out

files = []
for i, (kind, src, st, dur, texts, extra) in enumerate(segs):
    out = f"{SEG}{i:02d}.mp4"
    vf = []
    if kind == "v":
        inp = ["-ss", str(st), "-t", str(dur), "-i", src]
        vf += ["fps=30", COVER, GRADE]
        has_audio = True
    else:
        inp = ["-loop", "1", "-framerate", "30", "-t", str(dur), "-i", src,
               "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"]
        if extra == "menu":
            # pan slowly across the three posters
            vf += ["scale=-2:2500:flags=lanczos", f"crop=1080:1920:x='(iw-1080)*0.25+(iw-1080)*0.45*t/{dur}':y=230"]
        else:
            vf += ["scale=1080:-2:flags=lanczos", f"crop=1080:1920:x=0:y='min(ih-1920,20+120*t/{dur})'"]
        vf += ["setsar=1", "fps=30"]
        has_audio = False
    if not CLEAN:
        vf += drawtexts(texts, dur)
    vf += ["format=yuv420p"]
    norm = "loudnorm=I=-18:TP=-1.5:LRA=11," if has_audio else ""
    af = f"aresample=48000,aformat=channel_layouts=stereo,{norm}afade=t=in:d=0.04,afade=t=out:st={dur-0.06}:d=0.06,apad,atrim=0:{dur}"
    cmd = ["ffmpeg", "-v", "error", "-y", *inp, "-vf", ",".join(vf),
           "-map", "0:v:0", "-map", ("0:a:0" if has_audio else "1:a:0"),
           "-af", af, "-t", str(dur), "-r", "30",
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out]
    subprocess.run(cmd, check=True)
    files.append(out)
    print("ok", i)

lst = SEG + "list.txt"
open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
final = S + ("Vlogmas_Dia4_Starbucks_Limpio_9x16.mp4" if CLEAN else "Vlogmas_Dia4_Starbucks_9x16.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", final], check=True)
print(final)

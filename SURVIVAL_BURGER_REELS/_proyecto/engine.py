"""Minimal edit engine: segments -> graded 1080x1920@30 -> concat -> text/logo overlays + music mix."""
import subprocess, json, os, shlex
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = '/tmp/claude-0/s/529375697356/scratchpad'
RAW = f'{S}/raw'; F = f'{S}/fonts'; B = f'{S}/brand'
W, H, FPS = 1080, 1920, 30

FONTS = {
    'bold': f'{F}/Poppins-Bold.ttf', 'semi': f'{F}/Poppins-SemiBold.ttf', 'reg': f'{F}/Poppins-Regular.ttf',
    'play': f'{F}/PlayfairDisplay-Italic-VF.ttf', 'cinzel': f'{F}/Cinzel-VF.ttf', 'mont': f'{F}/Montserrat-VF.ttf',
}
NAVY = (13, 45, 77); TURQ = (47, 167, 199); SAND = (242, 230, 209); WOOD = (217, 182, 140)

GRADES = {
    # warm, natural, appetizing — no heavy saturation
    'food': "eq=contrast=1.07:saturation=1.10:gamma=0.98,colorbalance=rs=0.02:gs=0.0:bs=-0.03:rm=0.03:bm=-0.03:rh=0.02:bh=-0.02,unsharp=5:5:0.45",
    # commercial: deeper contrast, cool shadows / warm highlights, vignette
    'cine': "eq=contrast=1.13:saturation=1.08:gamma=0.95,colorbalance=rs=-0.02:bs=0.04:rm=0.03:bm=-0.03:rh=0.05:gh=0.02:bh=-0.04,unsharp=5:5:0.5,vignette=PI/4.5",
    # outdoor / table: lift warmth a touch
    'out': "eq=contrast=1.05:saturation=1.08:gamma=1.0,colorbalance=rm=0.02:bm=-0.02:rh=0.02:bh=-0.02,unsharp=5:5:0.35",
}

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(cmd[:300] + '\n' + r.stderr[-2000:])
    return r

def dur(path):
    return float(run(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{path}"').stdout)

def seg(out, src, t_in, d, speed=1.0, z0=1.0, z1=1.0, cx=0.5, cy=0.5, grade='food',
        vol=1.0, mute=False, fadein=0.0, fadeout=0.0, flash_end=False, reverse=False):
    """Render one shot. d = output duration; source span = d*speed."""
    span = d * speed
    path = f'{RAW}/{src}' if not src.startswith('/') else src
    z = f"({z0}+({z1}-{z0})*min(t/{span:.4f},1))"
    zf = ''
    if z0 != 1.0 or z1 != 1.0:
        zf = (f",scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame,"
              f"crop={W}:{H}:x='(iw-{W})*{cx}':y='(ih-{H})*{cy}'")
    vf = (f"trim=start={t_in}:duration={span + 0.05},setpts=PTS-STARTPTS,"
          f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}{zf},"
          f"{GRADES[grade]},setpts=PTS/{speed},fps={FPS},trim=duration={d},setpts=PTS-STARTPTS")
    if reverse: vf += ',reverse'
    if fadein: vf += f",fade=in:st=0:d={fadein}"
    if fadeout: vf += f",fade=out:st={d - fadeout}:d={fadeout}"
    if flash_end: vf += f",fade=out:st={d - 0.1}:d=0.1:color=white"
    vf += ',format=yuv420p'
    # audio: clean kitchen hum lightly, keep transients (ASMR)
    tempo = 1 / speed
    tf = []
    while tempo < 0.5: tf.append('atempo=0.5'); tempo /= 0.5
    while tempo > 2.0: tf.append('atempo=2.0'); tempo /= 2.0
    tf.append(f'atempo={tempo:.5f}')
    af = (f"atrim=start={t_in}:duration={span + 0.05},asetpts=PTS-STARTPTS,highpass=f=70,"
          f"afftdn=nf=-30:nr=8,{','.join(tf)},atrim=duration={d},asetpts=PTS-STARTPTS,"
          f"volume={0 if mute else vol},afade=t=in:d=0.03,afade=t=out:st={max(d - 0.04, 0)}:d=0.04,"
          f"aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={d}")
    run(f'ffmpeg -v error -y -i "{path}" -filter_complex "[0:v]{vf}[v];[0:a]{af}[a]" -map "[v]" -map "[a]" '
        f'-c:v libx264 -preset fast -crf 12 -c:a pcm_s16le -t {d} "{out}"')

def concat(parts, out):
    lst = out + '.txt'
    with open(lst, 'w') as f:
        for p in parts: f.write(f"file '{p}'\n")
    run(f'ffmpeg -v error -y -f concat -safe 0 -i "{lst}" -c copy "{out}"')

# ---------------- text cards ----------------
def _font(kind, size, weight=None):
    f = ImageFont.truetype(FONTS[kind], size)
    if weight and kind in ('play', 'cinzel', 'mont'):
        try: f.set_variation_by_axes([weight])
        except Exception: pass
    return f

def text_png(path, lines, y, kind='bold', size=78, color=(255, 255, 255), weight=None,
             pill=None, shadow=True, align='center', x=None, spacing=12, stroke=0):
    """lines: list of str or (str, kind, size, color, weight). y = top of block."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    spec = []
    for ln in lines:
        if isinstance(ln, str): ln = (ln, kind, size, color, weight)
        t, k, s, c, w = ln; fnt = _font(k, s, w)
        bb = fnt.getbbox(t); spec.append((t, fnt, c, bb))
    hs = [bb[3] - bb[1] for *_, bb in spec]
    total_h = sum(hs) + spacing * (len(spec) - 1)
    maxw = max(bb[2] - bb[0] for *_, bb in spec)
    if pill:
        px, py = 44, 26
        x0 = (W - maxw) / 2 - px if x is None else x - px
        box = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([x0, y - py, x0 + maxw + 2 * px, y + total_h + py], radius=38, fill=pill)
        im = Image.alpha_composite(im, box)
    if shadow and not pill:  # soft scrim so text reads on bright backgrounds
        import numpy as np
        yy = np.arange(H)[:, None]; c0 = y + total_h / 2; half = total_h / 2 + 150
        a = np.clip(1 - np.abs(yy - c0) / half, 0, 1) ** 1.6 * 120
        scr = np.zeros((H, W, 4), np.uint8); scr[..., 3] = np.repeat(a, W, 1).astype(np.uint8)
        im = Image.alpha_composite(im, Image.fromarray(scr))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    fg = Image.new('RGBA', (W, H), (0, 0, 0, 0)); df = ImageDraw.Draw(fg)
    cy = y
    for (t, fnt, c, bb), h in zip(spec, hs):
        tw = bb[2] - bb[0]
        tx = (W - tw) / 2 - bb[0] if x is None else x - bb[0]
        ty = cy - bb[1]
        if shadow and not pill:
            ds.text((tx + 3, ty + 5), t, font=fnt, fill=(0, 0, 0, 170))
        df.text((tx, ty), t, font=fnt, fill=c + (255,) if len(c) == 3 else c,
                stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
        cy += h + spacing
    if shadow and not pill:
        sh = sh.filter(ImageFilter.GaussianBlur(9))
        im = Image.alpha_composite(im, sh)
    im = Image.alpha_composite(im, fg)
    im.save(path)
    return path

def logo_png(path, which='white', width=300, y=1440, tagline=None, tag_color=(255, 255, 255)):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ic = Image.open(f'{B}/icon_{which}.png'); r = width / ic.width
    ic = ic.resize((width, int(ic.height * r)), Image.LANCZOS)
    im.alpha_composite(ic, ((W - width) // 2, y))
    col = (255, 255, 255) if which == 'white' else NAVY
    d = ImageDraw.Draw(im)
    f1 = _font('cinzel', 92, 600); f2 = _font('mont', 34, 500)
    yy = y + ic.height + 10
    for t, f, sp in (('SURVIVAL', f1, 0), ('B I S T R O   B A R', f2, 14)):
        bb = f.getbbox(t); d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], yy - bb[1]), t, font=f, fill=col)
        yy += bb[3] - bb[1] + 22
    if tagline:
        f3 = _font('play', 46, 400); bb = f3.getbbox(tagline)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], yy + 10 - bb[1]), tagline, font=f3, fill=tag_color)
    sh = Image.new('RGBA', (W, H)); sh.paste((0, 0, 0, 0), (0, 0, W, H))
    a = im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55))
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 255)); shadow.putalpha(a)
    out = Image.alpha_composite(shadow, im) if which == 'white' else im
    out.save(path); return path

def finish(base, out, overlays, music=None, music_db=-20, duck=None, clean_out=None, lufs=-14):
    """overlays: list of (png, start, end, anim) anim in {'fade','up','none'}"""
    D = dur(base)
    def build(ovs):
        inputs = f'-i "{base}" '
        fc = []; last = '0:v'; idx = 1
        for png, st, en, anim in ovs:
            inputs += f'-loop 1 -framerate {FPS} -t {en - st + 0.1:.3f} -i "{png}" '
            fd = 0.18
            fc.append(f"[{idx}:v]format=rgba,fade=in:st=0:d={fd}:alpha=1,"
                      f"fade=out:st={en - st - fd:.3f}:d={fd}:alpha=1,setpts=PTS+{st}/TB[o{idx}]")
            yexp = f"'if(lt(t-{st},0.25),40*(1-(t-{st})/0.25),0)'" if anim == 'up' else '0'
            fc.append(f"[{last}][o{idx}]overlay=x=0:y={yexp}:enable='between(t,{st},{en})'[v{idx}]")
            last = f'v{idx}'; idx += 1
        midx = idx
        if music:
            inputs += f'-i "{music}" '
            mus = f"[{midx}:a]atrim=duration={D},volume={music_db}dB,afade=t=out:st={D - 1.2}:d=1.2"
            if duck:  # (start,end,db) windows where music dips further
                for a0, a1, db in duck:
                    mus += f",volume=enable='between(t,{a0},{a1})':volume={db}dB"
            fc.append(mus + '[mus]')
            fc.append(f"[0:a][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I={lufs}:TP=-1.5:LRA=11[aout]")
        else:
            fc.append(f"[0:a]loudnorm=I={lufs}:TP=-1.5:LRA=11[aout]")
        return inputs, ';'.join(fc), last
    for target, ovs in ((out, overlays), (clean_out, [])):
        if not target: continue
        inputs, fc, last = build(ovs)
        vmap = f'[{last}]' if ovs else '0:v'
        script = f'{S}/work/' + os.path.basename(target) + '.fc'
        open(script, 'w').write(fc)
        run(f'ffmpeg -v error -y {inputs} -filter_complex_script "{script}" -map "{vmap}" -map "[aout]" '
            f'-c:v libx264 -preset slow -crf 17 -profile:v high -level 4.2 -pix_fmt yuv420p -r {FPS} '
            f'-c:a aac -b:a 192k -ar 48000 -movflags +faststart "{target}"')

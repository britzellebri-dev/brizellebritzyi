# Survival Bistro Bar · 5 Reels

These are five vertical videos (1080×1920, 9:16) made from Survival Bistro Bar's real photos and videos in Drive. All editing is done in code: Python + ffmpeg, with no templates.

**Finished deliverables:** `entregas/`. That folder has the five MP4s and five covers, plus `ENTREGA_Survival_Reels.md`, which holds the concept, objective, captions, cover phrases, Bri's voiceover scripts and the items to confirm.

## Structure

| File | What it does |
|---|---|
| `lib/reel.py` | Compositor: video/photo shots (crop and zoom on 4K originals), transitions, text in the brand fonts, grading via ffmpeg, timeline → H.264, mixer with −14 LUFS normalization |
| `lib/music.py` | Original music and synthesized effects, in a different style per video (no third-party rights) |
| `v1_interrogatorio.py` … `v5_mandaselo.py` | One script per video: shots, graphics, audio |
| `portadas.py` | The five covers |
| `tools/strip.py` | Frame strips for choosing in and out points |
| `assets/` | Logo (color and white) cropped from the brand guide |

## Rendering

The raw material (Drive copies) is expected in `$SURVIVAL_RAW/raw/`; `$SURVIVAL_RAW` defaults to the session's scratchpad. Files are named `<driveId>_<originalName>`.

```bash
pip install numpy opencv-python-headless scipy pillow pillow-heif
python3 v1_interrogatorio.py --preview   # quick 540x960 preview
python3 v1_interrogatorio.py             # final 1080x1920 in entregas/
python3 portadas.py
```

Fonts: Cinzel and Montserrat (`@fontsource`, converted to TTF in `~/.fonts`). Bundled SFX come from the HyperFrames `media-use` package (Pixabay license).

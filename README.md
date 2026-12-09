# mini_auto_bruso

Brushography on a small machine: a camera watches a **mini brushograph** (openBrushograph / mini_brushograph:
ESP32 + FluidNC, ULN2003 + 28BYJ-48 steppers, **no end stops**) and paints a drawing with a real brush and real paint.
The machine finds the paper, paints probe lines to learn where the brush really touches it, and then paints
the drawing stroke by stroke, dipping in paint as needed.

This is the small, standalone part of [Auto_Brushography](https://github.com/MihaNormalen/Auto_Brushography).
It needs **no ComfyUI and no GPU**: give it any drawing (PNG/JPG, dark lines on white) and it paints it.

## What you need

- A mini brushograph running FluidNC with Wi-Fi (telnet port 23) on the same network as the computer
  (a phone hotspot on **2.4 GHz** works).
- A USB camera above the machine, looking down at the paper and the paint.
- A brush in the holder, black paint (or ink) in the dish, a sheet of white paper taped down.
- Python 3.10 or newer.

## Install

```
git clone https://github.com/MihaNormalen/mini_auto_bruso.git
cd mini_auto_bruso
pip install -r requirements.txt
```

If the machine is not reachable as `doms.local`, give its name or IP address:
`set MINI_HOST=192.168.x.y` (Windows) or `export MINI_HOST=192.168.x.y` (Linux/macOS).

## First time

```
python bruso.py home         # drives to the frame (-X -Y), zero there; the head waits beside the paper
python bruso.py camera       # live picture: turn the lens until the sharpness number is highest; leave it open
python bruso.py calibrate    # the head visits 4 points; click the brush tip in each picture
python bruso.py z -5         # lower the brush step by step (+ = up) until it just touches the paper
python bruso.py zero         # this height is Z 0
```

## Paint

```
python bruso.py paint drawing.png            # paint it as it is
python bruso.py paint drawing.png --min 10   # simplify it first to about 10 minutes of painting
```

The painting starts with two short probe lines in the margin (they measure the touch height and the brush's
real offset), shows you the plan and asks before it paints. Keep `python bruso.py camera` open: the painting
reads its pictures, so you can watch the whole time.

## Settings

Everything about the machine is in `machines/mini.py`: working area (150 x 150 mm), speeds, backlash,
where the paint dish is (`DIP_X`, `DIP_Y`), where the head waits for photos (`SNAPSHOT_X`, `SNAPSHOT_Y`).
**Measure `DIP_X` / `DIP_Y` on your own machine**: move the head over your black dish (`python bruso.py z`
moves only Z; use FluidNC's web page to jog X/Y) and write the numbers there.
The general painting settings are in `settings.py`.

## The 12-cup palette (`paleta/`)

`paleta/paleta_mini.py` makes the printable palette (12 cups, rinser, blotter; 1.2 mm floor). Ready to print:
`paleta/paleta_mini.stl` (the palette) and `paleta/paleta_mini_drzalo.stl` (the holders it drops into). Printed for
the original in PLA: 0.2 mm layers, 15 % infill, 5 mm brim, supports on (about 40 minutes on a Prusa MK4S).
Prime it (a coat of varnish or primer inside the cups) before use so it does not leak. The front row holds the opaque colours, and **behind each opaque cup sits the same colour,
transparent** (`CUP_ROW_SAME_COLOUR`). Write what you filled into `CUP_ROWS` in `machines/mini.py` (front row only)
and the white cups into `CUP_WHITE_CUPS`. Copy `paleta/paleta_mini_polozaj.json` into `ko/` (the measured cup
places; re-measure them on your machine). With `PALETTE_FOLLOW` every job matches the camera's view to the
reference view, so a zoom or a bumped camera does not move the cups; the sheet is never searched on the
palette's side.

## Safety

The machine has no end stops and no soft limits: homing drives the steppers into the frame on purpose
(the small geared steppers just slip). Keep fingers and cables out of the frame while it moves.

## License

MIT, Dominik Mahnič. Brushography (brushology) is an artistic practice and research by Dominik Mahnič.

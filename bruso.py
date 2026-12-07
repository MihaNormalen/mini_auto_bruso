"""bruso.py - the mini brushograph (openBrushograph / mini_brushograph: ESP32 + FluidNC, no end stops) in a few commands.

    python bruso.py home                  drive to the frame (-X -Y), zero there, wait at the camera place
    python bruso.py camera                live camera window (focus, the working area); other commands read its frames
    python bruso.py calibrate             the head goes to 4 points, you click the BRUSH TIP in each picture -> calibration
    python bruso.py z -2                  move the brush up/down (mm, + = up) to find the paper
    python bruso.py zero                  this height = Z 0 (the brush just touching the paper)
    python bruso.py paint drawing.png     paint it (probe lines first, then the strokes); --min 10 = simplify to ~10 minutes
    python bruso.py park                  back to the camera place

Order the first time: home -> camera (focus) -> calibrate -> z / zero -> paint. Settings: machines/mini.py.
The machine's address: MINI_HOST (environment) or doms.local; the last address found is kept in ko/doms_ip.txt."""
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
os.makedirs(os.path.join(HERE, "ko"), exist_ok=True)

import settings as S      # noqa: E402  (loads machines/mini.py)
import machine as M       # noqa: E402


def lift():
    return float(getattr(S, "HOME_LIFT_Z", 12.0))


def park(m):
    M.park(m, float(S.SNAPSHOT_X), float(S.SNAPSHOT_Y), lift())
    m.send_line("M400", timeout=120)


def cmd_home():
    m = M.open_machine(home=True)
    park(m)
    print("home done; the head waits at the camera place")


def cmd_park():
    m = M.open_machine(home=False)
    park(m)


def cmd_z(d):
    m = M.open_machine(home=False)
    for l in ("G91", f"G0 Z{float(d):g} F{int(getattr(S, 'PLUNGE_FEED', 600))}", "G90", "M400"):
        m.send_line(l, timeout=60)
    print(f"Z moved {float(d):+g} mm")


def cmd_zero():
    m = M.open_machine(home=False)
    m.send_line("G10 L20 P0 Z0")
    print("Z 0 is here now (the brush touching the paper)")


def cmd_calibrate():
    """4 points of the working area; at each the camera picture opens and you click the brush tip (Esc = skip)."""
    import cv2
    import numpy as np
    import vision as V
    mx, my = float(S.MACHINE_X_MAX), float(S.MACHINE_Y_MAX)
    pts = [(0.07 * mx, 0.07 * my), (0.93 * mx, 0.07 * my), (0.93 * mx, 0.93 * my), (0.07 * mx, 0.93 * my)]
    m = M.open_machine(home=False)
    m.send_line(f"G0 Z{lift():g} F600")
    cap = V.open_camera()
    px, mm = [], []
    for x, y in pts:
        m.send_line(f"G0 X{x:.1f} Y{y:.1f} F{int(S.FEED_TRAVEL)}", timeout=60)
        m.send_line("M400", timeout=60)
        time.sleep(1.0)
        for _ in range(3):
            ok, f = cap.read()
        click = []
        win = f"click the BRUSH TIP (machine {x:.0f}, {y:.0f}) - Esc skips"
        cv2.namedWindow(win, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(win, 1280, 720)
        cv2.setMouseCallback(win, lambda e, a, b, fl, p: click.append((a, b)) if e == cv2.EVENT_LBUTTONDOWN else None)
        cv2.imshow(win, f)
        while not click and cv2.getWindowProperty(win, cv2.WND_PROP_VISIBLE) >= 1:
            if (cv2.waitKey(30) & 0xFF) == 27:
                break
        cv2.destroyWindow(win)
        if click:
            px.append(click[-1])
            mm.append((x, y))
            print(f"  machine {x:.0f},{y:.0f} -> picture {click[-1]}")
    cap.release()
    park(m)
    if len(px) < 4:
        sys.exit("all 4 points are needed - run again")
    px, mm = np.float32(px), np.float32(mm)
    H, Hi = cv2.getPerspectiveTransform(px, mm), cv2.getPerspectiveTransform(mm, px)
    size = np.int32([f.shape[1], f.shape[0]])
    out = S.CALIBRATION_FILE
    if os.path.isfile(out):
        shutil.copy(out, out.replace(".npz", time.strftime("_backup_%Y%m%d_%H%M.npz")))
    np.savez(out, H=H, H_inv=Hi, pixel_pts=px, mm_pts=mm, image_size=size)
    print(f"calibration saved: {out}  (rough, a few mm: the probe lines at the start of every painting correct the rest)")


def cmd_paint(args):
    src = args[0]
    rest = args[1:]
    if "--min" in rest:
        i = rest.index("--min")
        minutes = float(rest[i + 1])
        rest = rest[:i] + rest[i + 2:]
        import risba_poenostavi as RP
        out = os.path.join("ko", os.path.splitext(os.path.basename(src))[0] + "_simple.png")
        RP.simplify(src, out, minutes)
        print(f"simplified for ~{minutes:g} min: {out}")
        src = out
    sys.exit(subprocess.call([sys.executable, "paint.py", src] + rest))


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help", "help"):
        print(__doc__)
        return
    c = a[0]
    if c == "home":
        cmd_home()
    elif c == "park":
        cmd_park()
    elif c == "camera":
        sys.exit(subprocess.call([sys.executable, "kamera.py"]))
    elif c == "calibrate":
        cmd_calibrate()
    elif c == "z" and len(a) > 1:
        cmd_z(a[1])
    elif c == "zero":
        cmd_zero()
    elif c == "paint" and len(a) > 1:
        cmd_paint(a[1:])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()

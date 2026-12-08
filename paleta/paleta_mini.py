"""paleta_mini.py - the mini brushograph's palette in ONE printable piece (2026-12-08):
12 paint cups (2 rows of 6) + along the front a rinser and a BLOTTER (a bed for folded paper towel: after rinsing the
brush is pressed dry there), 150 x 50 mm inside, 10 mm high (the X gantry passes over it), with a dovetail tongue at each end.

    python paleta_mini.py            -> paleta_mini.stl (print flat, no supports) + paleta_mini_drzalo.stl (a holder: print TWO,
                                        one for each end, screwed or glued to the board) + paleta_mini_top.png (a drawing from above)

Every size is a number below: change it and run again. Machine X runs along the 150 mm side.
Design rules for a brush machine:
  - square cups, 21.8 x 14.2 mm inside: room for the dip's spiral (3 mm) and the wipe (6 mm from the centre)
  - the cups are SHALLOW (6 mm: little paint, the brush reaches the bottom), the rinser DEEP (10.8 mm: lots of water)
  - the rims are all ONE height (H), so one safe height clears everything; H is low so the X gantry passes over
  - ribs in the rinser's floor scrub the brush clean; a small ramp on each cup's back wall to wipe on
  - a notch at every corner of the base gives the camera fixed points (and a rounded outside corner the hand)."""
import os

import numpy as np
from manifold3d import Manifold, Mesh

L, D, H = 150.0, 50.0, 10.0          # the body: length (machine X), depth (machine Y), height - low: the X gantry passes over
WALL, INNER, FLOOR = 1.6, 1.2, 1.2   # outside wall, walls between, floor of the rinser
COLS, ROWS = 6, 2
RINSE_D = 12.0                       # the front row's inside depth (rinser + blotter)
BLOT_L = 25.0                        # the blotter's length (right end of the front row); the rinser takes the rest
BLOT_DEPTH = 8.0                     # how deep its bed is: folded paper towel - the brush presses into it, never onto plastic
CUP_DEPTH = 6.0                      # how deep a cup is (from the rim)
RIB_H, RIB_W, RIB_N = 5.0, 1.2, 9    # obstacles across the rinser: 5 mm high, the brush goes through them in the water
NOTCH = 3.0                          # corner marks for the camera
# MOUNTING (2026-12-08, user: "slide in and out, a tail on the sides, one left and one right"): each END of the palette has a
# dovetail TONGUE (seen from above: narrow at the palette, wide at its tip). Two equal HOLDERS are screwed or glued to the
# board; each has the matching dovetail slot, open at the top. The palette drops into both from above and is locked in X and Y
# - always the same place, so the cup positions stay valid. Lift it out for cleaning.
TONGUE_L, TONGUE_ROOT, TONGUE_TIP, TONGUE_H = 8.0, 14.0, 20.0, 4.0   # out from the end, width at the palette, at the tip, height
GAP = 0.25                                                   # play in the slot (0.2-0.3 for a normal FDM print)
HOLD_WALL, HOLD_W, HOLD_FLANGE = 3.0, 34.0, 9.0              # holder: wall around the slot, its width (Y), screw flange outwards
SCREW_D = 3.4                                                # screw hole in each flange (M3 / wood screw), countersunk


HERE = os.path.dirname(os.path.abspath(__file__))


def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def build():
    body = box(0, 0, 0, L, D, H)
    # the rinser: along the front (y = 0 side), deep
    rx0, rx1 = WALL, L - WALL - BLOT_L - INNER
    ry0, ry1 = WALL, WALL + RINSE_D
    body = body - box(rx0, ry0, FLOOR, rx1, ry1, H + 1)
    bx0, bx1 = rx1 + INNER, L - WALL                          # the blotter: a shallow bed for the paper towel
    body = body - box(bx0, ry0, H - BLOT_DEPTH, bx1, ry1, H + 1)
    for i in range(RIB_N):                                    # scrub ribs across it
        x = rx0 + (i + 1) * (rx1 - rx0) / (RIB_N + 1)
        body = body + box(x - RIB_W / 2, ry0, FLOOR - 0.01, x + RIB_W / 2, ry1, FLOOR + RIB_H)
    # the cups: behind the rinser, 2 rows x 6
    cy0 = ry1 + INNER
    cup_w = (L - 2 * WALL - (COLS - 1) * INNER) / COLS
    cup_d = (D - WALL - cy0 - (ROWS - 1) * INNER) / ROWS
    cups = []
    for r in range(ROWS):
        for c in range(COLS):
            x0 = WALL + c * (cup_w + INNER)
            y0 = cy0 + r * (cup_d + INNER)
            body = body - box(x0, y0, H - CUP_DEPTH, x0 + cup_w, y0 + cup_d, H + 1)
            # a little wiping ramp on the back wall (45 deg, 2 mm)
            ramp = Manifold.cube((cup_w, 2.0, 2.0)).rotate((45, 0, 0)).translate((x0, y0 + cup_d, H - 2.0))
            body = body + (ramp ^ box(x0, y0, H - CUP_DEPTH, x0 + cup_w, y0 + cup_d, H))
            cups.append((x0 + cup_w / 2, y0 + cup_d / 2))
    for x in (0, L):                                          # corner notches (camera marks)
        for y in (0, D):
            body = body - box(x - NOTCH, y - NOTCH, -1, x + NOTCH, y + NOTCH, 1.0)
    body = body + tongue(0.0, -1) + tongue(L, +1)              # the dovetail tongues at both ends
    return body, cups, cup_w, cup_d, (rx0, ry0, rx1, ry1, bx0, bx1)


def dovetail_plan(root, tip, length, h, gap=0.0):
    """a dovetail seen from above, standing on z 0: from x 0 (root wide) to x length (tip wide), centred on y 0."""
    from manifold3d import CrossSection
    r, t = root / 2 + gap, tip / 2 + gap
    return Manifold.extrude(CrossSection([[(0.0, -r), (length + gap, -t), (length + gap, t), (0.0, r)]]), h)


def tongue(x, side):
    """the tongue at the end x of the palette, pointing outwards (side -1 = left, +1 = right)."""
    m = dovetail_plan(TONGUE_ROOT, TONGUE_TIP, TONGUE_L + 0.01, TONGUE_H)
    if side < 0:
        m = m.mirror((1, 0, 0))
    return m.translate((x - side * 0.01, D / 2, 0))


def build_holder():
    """one holder (print two): coordinates as the RIGHT one, the palette's end at x 0, its centre line at y 0."""
    x1 = TONGUE_L + GAP + HOLD_WALL
    blk = box(0.0, -HOLD_W / 2, 0.0, x1, HOLD_W / 2, TONGUE_H)
    blk = blk + box(x1, -HOLD_W / 2, 0.0, x1 + HOLD_FLANGE, HOLD_W / 2, 2.0)                  # the screw flange
    blk = blk - dovetail_plan(TONGUE_ROOT, TONGUE_TIP, TONGUE_L, TONGUE_H + 2, GAP).translate((-0.3, 0, -1))
    blk = blk - box(-1.0, -TONGUE_ROOT / 2 - GAP, -1, 0.3, TONGUE_ROOT / 2 + GAP, TONGUE_H + 1)   # open towards the palette
    for sy in (-HOLD_W / 2 + 6, HOLD_W / 2 - 6):
        sx = x1 + HOLD_FLANGE / 2
        blk = blk - Manifold.cylinder(4, SCREW_D / 2, SCREW_D / 2, 32).translate((sx, sy, -1))
        blk = blk - Manifold.cylinder(1.6, SCREW_D / 2, SCREW_D / 2 + 1.6, 32).translate((sx, sy, 2.0 - 1.6 + 0.01))
    return blk


def save_stl(m, path):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    with open(path, "wb") as fh:
        fh.write(b"paleta_mini".ljust(80, b" "))
        fh.write(np.uint32(len(f)).tobytes())
        for a, b, c in f:
            p0, p1, p2 = v[a], v[b], v[c]
            n = np.cross(p1 - p0, p2 - p0)
            n = n / (np.linalg.norm(n) or 1)
            fh.write(np.float32(np.concatenate([n, p0, p1, p2])).tobytes() + b"\0\0")
    return len(f)


def drawing(cups, cup_w, cup_d, rinse, path, s=6):
    import cv2
    img = np.full((int(D * s) + 40, int((L + 2 * TONGUE_L) * s) + 40, 3), 255, np.uint8)
    P = lambda x, y: (int(20 + (x + TONGUE_L) * s), int(20 + (D - y) * s))
    cv2.rectangle(img, P(0, 0), P(L, D), (0, 0, 0), 2)
    for x0, sg in ((0.0, -1), (L, 1)):                        # the tongues
        pts = [P(x0, D / 2 - TONGUE_ROOT / 2), P(x0 + sg * TONGUE_L, D / 2 - TONGUE_TIP / 2),
               P(x0 + sg * TONGUE_L, D / 2 + TONGUE_TIP / 2), P(x0, D / 2 + TONGUE_ROOT / 2)]
        cv2.polylines(img, [np.int32(pts)], False, (120, 120, 120), 2)
    cv2.rectangle(img, P(rinse[0], rinse[1]), P(rinse[2], rinse[3]), (200, 120, 0), 2)
    cv2.putText(img, "rinser", P(rinse[0] + 3, rinse[1] + 5), 0, 0.7, (200, 120, 0), 2)
    cv2.rectangle(img, P(rinse[4], rinse[1]), P(rinse[5], rinse[3]), (0, 140, 0), 2)
    cv2.putText(img, "blotter", P(rinse[4] + 3, rinse[1] + 5), 0, 0.7, (0, 140, 0), 2)
    for i, (x, y) in enumerate(cups):
        cv2.rectangle(img, P(x - cup_w / 2, y - cup_d / 2), P(x + cup_w / 2, y + cup_d / 2), (0, 0, 0), 2)
        cv2.putText(img, str(i + 1), P(x - 2, y - 2), 0, 0.6, (0, 0, 200), 2)
    cv2.imwrite(path, img)


if __name__ == "__main__":
    m, cups, cw, cd, rinse = build()
    n = save_stl(m, os.path.join(HERE, "paleta_mini.stl"))
    hold = build_holder()
    nb = save_stl(hold, os.path.join(HERE, "paleta_mini_drzalo.stl"))
    hb = hold.bounding_box()
    print(f"paleta_mini_drzalo.stl (print TWO): {nb} triangles, {hb[3] - hb[0]:.0f} x {hb[4] - hb[1]:.0f} x {hb[5] - hb[2]:.0f} mm, "
          f"dovetail slot open at the top, 2 countersunk screw holes (or glue it)")
    print(f"outside with the tongues {L + 2 * TONGUE_L:.0f} mm, with both holders {L + 2 * (TONGUE_L + GAP + HOLD_WALL + HOLD_FLANGE):.0f} mm")
    drawing(cups, cw, cd, rinse, os.path.join(HERE, "paleta_mini_top.png"))
    print(f"paleta_mini.stl: {n} triangles, {L:g} x {D:g} x {H:g} mm (+ a {TONGUE_L:g} mm tongue at each end), volume {m.volume() / 1000:.1f} cm3")
    print(f"12 cups {cw:.1f} x {cd:.1f} mm inside, {CUP_DEPTH:g} mm deep; rinser {rinse[2] - rinse[0]:.0f} x {RINSE_D:g} mm, "
          f"{H - FLOOR:.1f} mm deep; blotter {rinse[5] - rinse[4]:.0f} x {RINSE_D:g} mm, {BLOT_DEPTH:g} mm deep")
    print(f"rinser centre ({(rinse[0] + rinse[2]) / 2:.1f}, {(rinse[1] + rinse[3]) / 2:.1f}), blotter centre "
          f"({(rinse[4] + rinse[5]) / 2:.1f}, {(rinse[1] + rinse[3]) / 2:.1f}) mm from the front-left corner")
    print("cup centres (mm from the palette's front-left corner):", [(round(x, 1), round(y, 1)) for x, y in cups])

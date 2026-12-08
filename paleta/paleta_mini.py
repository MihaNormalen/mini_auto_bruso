"""paleta_mini.py - the mini brushograph's palette in ONE printable piece (2026-12-08):
12 paint cups (2 rows of 6) + along the front a rinser and a BLOTTER (a bed for folded paper towel: after rinsing the
brush is pressed dry there), 140 x 50 mm.

    python paleta_mini.py            -> paleta_mini.stl (print flat, no supports) + paleta_mini_podstavek.stl (the base with
                                        dovetail rails it slides onto, screwed or glued to the board) + paleta_mini_top.png (a drawing from above)

Every size is a number below: change it and run again. Machine X runs along the 140 mm side.
Design rules for a brush machine:
  - square cups, 21.8 x 14.2 mm inside: room for the dip's spiral (3 mm) and the wipe (6 mm from the centre)
  - the cups are SHALLOW (6 mm: little paint, the brush reaches the bottom), the rinser DEEP (10.8 mm: lots of water)
  - the rims are all ONE height (12 mm), so one safe height clears everything
  - ribs in the rinser's floor scrub the brush clean; a small ramp on each cup's back wall to wipe on
  - a notch at every corner of the base gives the camera fixed points (and a rounded outside corner the hand)."""
import os

import numpy as np
from manifold3d import Manifold, Mesh

L, D, H = 140.0, 50.0, 12.0          # outside: length (machine X), depth (machine Y), height
WALL, INNER, FLOOR = 1.6, 1.2, 1.2   # outside wall, walls between, floor of the rinser
COLS, ROWS = 6, 2
RINSE_D = 12.0                       # the front row's inside depth (rinser + blotter)
BLOT_L = 25.0                        # the blotter's length (right end of the front row); the rinser takes the rest
BLOT_DEPTH = 8.0                     # how deep its bed is: folded paper towel (about 8 mm) - the brush presses into it, never onto plastic
CUP_DEPTH = 6.0                      # how deep a cup is (from the rim)
RIB_H, RIB_W, RIB_N = 1.2, 1.0, 9    # scrub ribs across the rinser's floor
NOTCH = 3.0                          # corner marks for the camera
# THE BASE (2026-12-08, user: "attach and detach for cleaning - no magnets, a slide-in I can screw or glue"): a flat plate
# with two DOVETAIL rails along X, screwed or glued to the board once. The palette has the matching grooves underneath:
# it slides in from the left until it stops against the base's end wall - always the same place, so the cups' positions
# stay valid. Slide it out to the left for cleaning.
BASE_PLATE = 2.0                                             # the plate under the rails
RAIL_BOTTOM, RAIL_TOP, RAIL_H = 6.0, 9.0, 3.0                # dovetail: narrow at the plate, wide on top (that locks it)
GAP = 0.25                                                   # play in the grooves (0.2-0.3 for a normal FDM print)
STOP = 3.0                                                   # the end wall the palette stops against (right end)
SCREW_D = 3.4                                                # screw holes in the plate (M3 / wood screws), countersunk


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
    for y in rail_ys():                                       # the dovetail grooves underneath (slide in from the left)
        body = body - dovetail(L + 2, RAIL_BOTTOM + 2 * GAP, RAIL_TOP + 2 * GAP, RAIL_H + GAP, y, -0.01).translate((-1, 0, 0))
    return body, cups, cup_w, cup_d, (rx0, ry0, rx1, ry1, bx0, bx1)


def rail_ys():
    """the rails' centre lines (palette Y): under the two cup rows - 6 mm of solid plastic under a cup, so a 3 mm groove
    fits; under the rinser the floor is only 1.2 mm."""
    cup_d = (D - WALL - (WALL + RINSE_D + INNER) - (ROWS - 1) * INNER) / ROWS
    y1 = WALL + RINSE_D + INNER + cup_d / 2
    return [y1, y1 + cup_d + INNER]


def dovetail(length, bottom, top, h, y, z0):
    """a dovetail prism along X (x 0..length), centred on y, standing on z0: `bottom` wide at z0, `top` wide at z0 + h."""
    from manifold3d import CrossSection
    prof = CrossSection([[(-bottom / 2, 0.0), (bottom / 2, 0.0), (top / 2, h), (-top / 2, h)]])   # (y, z)
    m = Manifold.extrude(prof, length)                       # along +Z: (y, z, x)
    # (y, z, x) -> (x, y, z): a cyclic permutation of the axes (a rotation, so the solid stays right side out)
    T = np.array([[0, 0, 1, 0], [1, 0, 0, y], [0, 1, 0, z0]], dtype=np.float32)
    return m.transform(T)


def build_base():
    """the plate with the rails; palette coordinates: the palette's front-left corner sits at (0, 0, 0)."""
    base = box(0, 0, -BASE_PLATE, L + STOP, D, 0)
    base = base + box(L, 0, 0, L + STOP, D, H * 0.5)        # the end stop
    for y in rail_ys():
        base = base + dovetail(L, RAIL_BOTTOM, RAIL_TOP, RAIL_H, y, -0.01)
    for sx in (L * 0.25, L * 0.75):                           # screw holes between the rails, countersunk from the top
        sy = D * 0.15
        base = base - Manifold.cylinder(BASE_PLATE + 2, SCREW_D / 2, SCREW_D / 2, 32).translate((sx, sy, -BASE_PLATE - 1))
        base = base - Manifold.cylinder(1.6, SCREW_D / 2, SCREW_D / 2 + 1.6, 32).translate((sx, sy, -1.6 + 0.01))
    return base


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
    img = np.full((int(D * s) + 40, int(L * s) + 40, 3), 255, np.uint8)
    P = lambda x, y: (int(20 + x * s), int(20 + (D - y) * s))
    cv2.rectangle(img, P(0, 0), P(L, D), (0, 0, 0), 2)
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
    nb = save_stl(build_base(), os.path.join(HERE, "paleta_mini_podstavek.stl"))
    print(f"paleta_mini_podstavek.stl (the base): {nb} triangles, {L + STOP:.0f} x {D:.0f} mm plate, 2 dovetail rails, "
          f"end stop on the right, 2 countersunk screw holes (or glue it)")
    drawing(cups, cw, cd, rinse, os.path.join(HERE, "paleta_mini_top.png"))
    print(f"paleta_mini.stl: {n} triangles, {L:g} x {D:g} x {H:g} mm, volume {m.volume() / 1000:.1f} cm3")
    print(f"12 cups {cw:.1f} x {cd:.1f} mm inside, {CUP_DEPTH:g} mm deep; rinser {rinse[2] - rinse[0]:.0f} x {RINSE_D:g} mm, "
          f"{H - FLOOR:.1f} mm deep; blotter {rinse[5] - rinse[4]:.0f} x {RINSE_D:g} mm, {BLOT_DEPTH:g} mm deep")
    print(f"rinser centre ({(rinse[0] + rinse[2]) / 2:.1f}, {(rinse[1] + rinse[3]) / 2:.1f}), blotter centre "
          f"({(rinse[4] + rinse[5]) / 2:.1f}, {(rinse[1] + rinse[3]) / 2:.1f}) mm from the front-left corner")
    print("cup centres (mm from the palette's front-left corner):", [(round(x, 1), round(y, 1)) for x, y in cups])

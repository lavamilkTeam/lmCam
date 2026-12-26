"""lmCam 1226DEV1A mechanical envelopes. Run with FreeCAD's Python modules."""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

import FreeCAD as App
import Part
import Import

ROOT = Path(__file__).resolve().parent
THICKNESS = 1.6
OUTLINE = [(0, 0), (0, 83.9978), (30.734, 83.9978), (30.734, 77.5462),
           (81.026, 77.5462), (81.026, 83.9978), (91.44, 83.9978), (91.44, 0)]
MOUNTS = [(7.874, 25.6794), (81.153, 3.9624), (37.592, 74.1426), (78.994, 72.898)]
CAM_MOUNTS = [(8.4978, 35.0532), (32.4978, 35.0532)]
LOCATORS = [(4.9814, 56.8803, 1.6253), (4.9814, 81.0801, 1.6253),
            (1.1819, 3.3274, 1.0254), (7.1818, 3.3274, 1.0254),
            (78.094, 65.278, .6), (79.894, 65.278, .6)]
# Nominal mating geometry only, never a drill file.
THROUGH = {"J2": .8, "J1": 1.02, "IDC1": 1.02, "U6": 1.02, "U1": 1.0, "U4": 1.02}
V = App.Vector


@dataclass(frozen=True)
class Component:
    ref: str
    x: float
    y: float
    rotation: int
    bottom: bool


def _rows(name):
    with (ROOT.parent / "docs" / name).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def _parts():
    parts = {}
    for row in _rows("placement.csv"):
        ref = row["位号"]
        parts[ref] = Component(ref, float(row["原点 X (mm)"]), float(row["原点 Y (mm)"]),
                               round(float(row["EDA 角度 (deg)"])), row["安装面"] == "BOTTOM")
    pins = {key: [] for key in THROUGH}
    for row in _rows("terminals.csv"):
        if row["位号"] in pins:
            pins[row["位号"]].append((float(row["X (mm)"]), float(row["Y (mm)"])))
    if len(parts) != 97 or sum(map(len, pins.values())) != 120:
        raise ValueError("The footprint set no longer matches revision 1226DEV1A")
    return parts, pins


def _block(x, y, z, width, depth, height):
    return Part.makeBox(width, depth, height, V(x - width / 2, y - depth / 2, z))


def _disc(x, y, z, diameter, height):
    return Part.makeCylinder(diameter / 2, height, V(x, y, z))


def _slot(x, y):
    a = _disc(x, y - .3, -2, 2.8, 3)
    b = _disc(x, y + .3, -2, 2.8, 3)
    return a.fuse(b).fuse(_block(x, y, -2, 2.8, .6, 3)).removeSplitter()


def _board(pins):
    path = Part.makePolygon([V(x, y, 0) for x, y in OUTLINE + OUTLINE[:1]])
    slab = Part.Face(path).extrude(V(0, 0, -THICKNESS))
    cuts = [_disc(x, y, -2, 2.8, 3) for x, y in MOUNTS]
    cuts.extend(_slot(*p) for p in CAM_MOUNTS)
    cuts.extend(_disc(x, y, -2, d, 3) for x, y, d in LOCATORS)
    for ref, points in pins.items():
        cuts.extend(_disc(x, y, -2, THROUGH[ref], 3) for x, y in points)
    return slab.cut(Part.Compound(cuts))


def _horizontal_header(c, pins):
    left = c.ref == "J2"
    sign = -1 if left else 1
    pitch = 2 if left else 2.54
    stock = .5 if left else .64
    tip = -5.18 if left else (100.15 if c.ref == "U6" else 100.30)
    plastic = 2.0 if left else 2.54
    exposed = 4.3 if left else 6
    face = tip - sign * exposed
    back = face - sign * plastic
    body = _block((face + back) / 2, c.y, 0, plastic, len(pins) * pitch / 2, 2 * pitch)
    pieces = [body]
    for x, y in pins:
        z = pitch * (.5 if (x - c.x) * sign > 0 else 1.5)
        pieces.append(_block(x, y, -2.8, stock, stock, z + 2.8 + stock / 2))
        pieces.append(_block((x + back) / 2 + sign * stock / 4, y, z - stock / 2,
                             abs(back - x) - stock / 2, stock, stock))
        pieces.append(_block((face + tip) / 2, y, z - stock / 2, exposed, stock, stock))
    return Part.Compound(pieces)


def _socket(c, pins):
    z = -THICKNESS - 8.5
    body = _block(c.x, c.y, z, 22.86, 5, 8.5)
    mouths = [_block(x, y, z - .1, 1.2, 1.2, 5.6) for x, y in pins]
    result = [body.cut(Part.Compound(mouths))]
    result.extend(_block(x, y, -THICKNESS, .5, .5, 3) for x, y in pins)
    return Part.Compound(result)


def _power(c, pins):
    face = c.y - 4
    body = _block(c.x, face + 1.25, 0, 5.08, 2.5, 2.5)
    members = [body]
    for x, y in pins:
        members.append(_block(x, y, -3, .64, .64, 4.57))
        members.append(_block(x, face - 3, .93, .64, 6, .64))
        members.append(_block(x, y - .91, .93, .64, 1.18, .64))
    return Part.Compound(members)



def _card_slot(c):
    case = _block(14.25, c.y, 0, 29, 27.6, 2.95)
    mouth = _block(12.0, c.y, .35, 26, 24.4, 2.22)
    return case.cut(mouth)


def _mic(c):
    axis = V(1, 0, 0)
    housing = _block(c.x + .25, c.y, 0, 11.1, 6, 5)
    sleeve = Part.makeCylinder(2.5, 3.25, V(-3.15, c.y, 2.5), axis)
    jack = Part.makeCylinder(1.8, 12.0, V(-3.25, c.y, 2.5), axis)
    return housing.fuse(sleeve).cut(jack)


def _radio(c):
    board = _block(c.x, c.y + 3.63, 0, 18, 25.5, .85)
    shield = _block(c.x, c.y + .36, .85, 17, 18.6, 2.55)
    return Part.Compound([board, shield])


def _fpc(c):
    width = 8.2 if c.ref == "U5" else 5.15
    case = _block(c.x + .2, c.y, 0, 3.15, width, 1.05)
    opening = _block(c.x + 1.1, c.y, .25, 2, width - 1.5, .34)
    return case.cut(opening)


def _device(c, pins):
    if c.ref in ("J1", "J2", "U6", "IDC1"):
        return _horizontal_header(c, pins[c.ref])
    if c.ref == "U1":
        return _power(c, pins[c.ref])
    if c.ref == "U4":
        return _socket(c, pins[c.ref])
    if c.ref in ("CN1", "U5"):
        return _fpc(c)
    if c.ref == "SIM1":
        return _card_slot(c)
    if c.ref == "J3":
        return _mic(c)
    if c.ref == "U7":
        return _radio(c)
    if c.ref == "SW1":
        return Part.Compound([_block(c.x, c.y, 0, 4, 3, 1.5),
                                  _disc(c.x, c.y, 1.5, 1.9, 1.0)])
    cases = {"U3": (20, 20, 1.6), "U2": (22.22, 10.16, 1.2), "U8": (3, 1.7, 1.45),
             "D1": (1.7, 1.3, 1.25), "D2": (2.9, 1.6, 1.45), "D3": (2.9, 1.6, 1.45),
             "X1": (2.5, 2, .75), "C": (2, 1.25, 1.35), "R": (2, 1.25, .6)}
    key = c.ref[0] if c.ref[0] in "CR" else c.ref
    dx, dy, dz = cases[key]
    if c.rotation % 180:
        dx, dy = dy, dx
    return _block(c.x, c.y, -THICKNESS - dz if c.bottom else 0, dx, dy, dz)


def _camera(c):
    # 8.5 mm receptacle plus a nominal 2.54 mm insulator on the camera.
    base = -THICKNESS - 8.5 - 2.54
    cx, cy = c.x, c.y + 10.0
    panel = _block(cx, cy, base - 1.6, 30, 30, 1.6)
    for x, y in CAM_MOUNTS:
        panel = panel.cut(_disc(x, y, base - 2, 3.0, 3))
    header = _block(c.x, c.y, base, 22.86, 5, 2.54)
    # Lens axis is offset from the square PCB centre in the module front view.
    lens = _disc(cx, c.y + 15.05, base - 24.6, 14, 23)
    return Part.Compound([panel, header, lens])


def _display(c, bottom):
    # Projected module boundary, assuming centered optics and left exit.
    x, y = c.x + 43.6, c.y + 1.92
    glass = _block(x, y, bottom + 2.5, 57.59, 41.59, 1.5)
    backlight = _block(x - 1.6, y, bottom, 47.8, 34.6, 2.5)
    return Part.Compound([glass, backlight])


def _assembly(parts, pins, screen):
    yield "PCB", _board(pins)
    for c in parts.values():
        yield c.ref, _device(c, pins)
    yield "OV5640_envelope", _camera(parts["U4"])
    yield "LCD_TP_envelope", _display(parts["U5"], screen)
    for i, (x, y) in enumerate(MOUNTS + CAM_MOUNTS):
        yield f"Head_{i}", _disc(x, y, 0, 5.0, 1.2)
        if i >= len(MOUNTS):
            spacer = _disc(x, y, -12.64, 4.6, 11.04)
            yield f"Spacer_{i}", spacer.cut(_disc(x, y, -13, 2.7, 12))


def _verify(bodies):
    from itertools import combinations

    for key, body in bodies.items():
        if not body.isValid() or not body.Solids or body.Volume <= 0:
            raise ValueError(f"Invalid solid in {key}")
    clashes = []
    for (name, a), (other, b) in combinations(bodies.items(), 2):
        sa, sb = a.BoundBox, b.BoundBox
        if any(min(getattr(sa, axis + "Max"), getattr(sb, axis + "Max")) <=
               max(getattr(sa, axis + "Min"), getattr(sb, axis + "Min")) + 1e-6
               for axis in "XYZ"):
            continue
        volume = a.common(b).Volume
        if volume > 1e-5:
            clashes.append((name, other, round(volume, 5)))
    if clashes:
        raise ValueError(f"Intersection volumes in cubic millimetres: {clashes}")


def _write(bodies, path):
    doc = App.newDocument("lmCamFit")
    try:
        for label, shape in bodies.items():
            obj = doc.addObject("Part::Feature", "Envelope")
            obj.Label = label
            obj.Shape = shape
        doc.recompute()
        Import.export(doc.Objects, str(path))
    finally:
        App.closeDocument(doc.Name)

    restored = Part.read(str(path))
    expected_solids = sum(len(shape.Solids) for shape in bodies.values())
    if not restored.isValid() or len(restored.Solids) != expected_solids:
        raise ValueError("STEP validity or solid count changed")
    volume = sum(shape.Volume for shape in bodies.values())
    if not math.isclose(volume, restored.Volume, rel_tol=1e-6):
        raise ValueError("STEP solid volume changed")
    print(f"{path.name}: {len(bodies)} objects, {expected_solids} solids, {volume:.2f} mm3")


def main():
    parts, pins = _parts()
    bodies = dict(_assembly(parts, pins, screen=4.5))
    _verify(bodies)
    _write(bodies, ROOT / "lmCam-fit.step")


if __name__ == "__main__":
    main()

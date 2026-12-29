"""lmCam 1226DEV1A mechanical envelopes. Run with FreeCAD's Python modules."""
from __future__ import annotations

import argparse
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
MOUNTS = [(7.874, 25.6794), (81.153, 3.9624), (38.3032, 73.4822), (78.994, 72.898)]
CAM_MOUNTS = [(8.4978, 35.0532), (32.4978, 35.0532)]
LOCATORS = [(4.9814, 56.8803, 1.6253), (4.9814, 81.0801, 1.6253),
            (1.1819, 3.3274, 1.0254), (7.1818, 3.3274, 1.0254),
            (78.094, 65.278, .6), (79.894, 65.278, .6)]
# Nominal mating geometry only, never a drill file.
THROUGH = {"J2": .8, "J1": 1.02, "IDC1": 1.02, "U6": 1.02, "U1": 1.0, "U4": 1.02}
SCREEN_Z = 4.2
CONTACT_Z = .45
INSERTION = 1.30
MOUTH_OFFSET = 1.80
LCD_TAIL = 19.0
LCD_SHORT = LCD_TAIL - .3
STIFFENER = 8.0
RELIEF = 1.0  # Leave a straight section on both sides of the flexible span.
TP_CONTACT = 3.7
TP_WIDTH = 3.5
# Drawing A, measured from the glass edge. Samples, not vendor tolerances.
TP_SHORT = 26.0
TP_IC = (7.2, 16.2)
TP_IC_MARGIN = .5
TP_IC_WIDTH = 12.35
TP_ROOT_WIDTH = 5.0
TP_SLOPE = math.radians(75)  # Trial profile only. Not a material bend limit.
GLASS_WIDTH = 57.59
GLASS_HEIGHT = 41.59
GLASS_Z = 2.5  # Backlight thickness, also the assumed touch tail exit height above LCD.
LCD_OFFSET = 1.92
LCD_TO_GLASS = 1.6
BL_WIDTH = 47.8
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
    if len(parts) != 106 or sum(map(len, pins.values())) != 120:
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
    case = _block(c.x + MOUTH_OFFSET - 1.6, c.y, 0, 3.2, width, 1.05)
    opening = _block(c.x + 1.1, c.y, CONTACT_Z - .17, 2, width - 1.5, .34)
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
             # U9 includes the leads and 0.15 mm solder allowance (ME6210 V03, p.9).
             "Q1": (2.9, 1.6, 1.45), "U9": (3.0, 3.1, 1.35),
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


def _bend(length, rise):
    """Two opposite circular arcs with horizontal tangents at both ends."""
    if not 0 < rise < length * 2 / math.pi:
        raise ValueError("No monotone S bend fits between the flat sections")
    lo, hi = 0., math.pi / 2
    for _ in range(55):
        theta = (hi + lo) / 2
        if length * (1 - math.cos(theta)) < rise * theta:
            lo = theta
        else:
            hi = theta
    radius = length / (2 * theta)
    return radius, theta, 2 * radius * math.sin(theta)


def _lcd_geometry(c, bottom, length=LCD_TAIL):
    tip = c.x + MOUTH_OFFSET - INSERTION
    radius, theta, span = _bend(length - STIFFENER - 2 * RELIEF, bottom - CONTACT_Z)
    start = tip + STIFFENER + RELIEF
    return tip, start, start + span + RELIEF, radius, theta


def _lcd_tail(c, bottom, length=LCD_TAIL):
    # Only the central 6.5 mm of the ribbon. Branches and ICs are not dimensioned.
    tip, start, root, radius, angle = _lcd_geometry(c, bottom, length)
    y = c.y - 3.25
    end = root - RELIEF

    def section(x, z, d, phi, offset):
        r = radius - d * offset
        return V(x + d * r * math.sin(phi), y, z + d * (radius - r * math.cos(phi)))

    def arc(x, z, sign, offset, reverse):
        angles = (0., angle / 2, angle)
        if reverse:
            angles = angles[::-1]
        return Part.Arc(*(section(x, z, sign, a, offset) for a in angles)).toShape()

    # Nominal 0.15 mm flex and 0.30 mm reinforced contact. Use exact arc faces.
    t = .075
    edges = [arc(start, CONTACT_Z, 1, t, False), arc(end, bottom, -1, t, True),
             Part.makeLine(V(end, y, bottom + t), V(end, y, bottom - t)),
             arc(end, bottom, -1, -t, False), arc(start, CONTACT_Z, 1, -t, True),
             Part.makeLine(V(start, y, CONTACT_Z - t), V(start, y, CONTACT_Z + t))]
    bend = Part.Face(Part.Wire(edges)).extrude(V(0, 6.5, 0))
    flat = _block(tip + STIFFENER / 2, c.y, CONTACT_Z - .15, STIFFENER, 6.5, .30)
    front = _block(start - RELIEF / 2, c.y, CONTACT_Z - t, RELIEF, 6.5, 2 * t)
    back = _block(end + RELIEF / 2, c.y, bottom - t, RELIEF, 6.5, 2 * t)
    return flat.fuse(front).fuse(bend).fuse(back).removeSplitter()


def _display(c, bottom, length=LCD_TAIL):
    # Let the root follow the measured ribbon length. Do not stretch the cable.
    root = _lcd_geometry(c, bottom, length)[2]
    x, y = root + BL_WIDTH / 2 + LCD_TO_GLASS, c.y + LCD_OFFSET
    glass = _block(x, y, bottom + GLASS_Z, GLASS_WIDTH, GLASS_HEIGHT, 1.5)
    backlight = _block(x - LCD_TO_GLASS, y, bottom, BL_WIDTH, 34.6, GLASS_Z)
    return Part.Compound([glass, backlight])


def _touch_profile(c, left, bottom, length):
    """Solve a tangent arch with a straight IC island. Start at the seated tip."""
    tip = c.x + MOUTH_OFFSET - INSERTION
    dx = left - tip - TP_CONTACT - 2 * RELIEF
    dz = bottom + GLASS_Z - CONTACT_Z
    p = length - TP_CONTACT - RELIEF - TP_IC[1] - TP_IC_MARGIN
    q = TP_IC[0] - TP_IC_MARGIN - RELIEF
    island = length - TP_CONTACT - 2 * RELIEF - p - q
    h = TP_SLOPE
    # Four equal-radius bends, with straight runs at +h, tilt and -h.
    # Their combined arc projection is (4 R sin(h), 0).
    lo, hi = 0., h
    for _ in range(55):
        tilt = (lo + hi) / 2
        radius = ((dx - (p + q) * math.cos(h) - island * math.cos(tilt))
                  / (4 * (math.sin(h) - h * math.cos(h))))
        rise = (p - q + 2 * radius * tilt) * math.sin(h) + island * math.sin(tilt)
        if rise < dz:
            lo = tilt
        else:
            hi = tilt
    up = p - radius * (2 * h - tilt)
    down = q - radius * (2 * h + tilt)
    if min(up, down, radius - .075) <= 0 or abs(rise - dz) > 1e-7:
        raise ValueError("Touch ribbon does not fit the assumed arch")
    # (entry tangent, exit tangent, developed length, width)
    spans = [(0., 0., RELIEF, TP_WIDTH), (0., h, radius * h, TP_WIDTH),
             (h, h, up, TP_WIDTH), (h, tilt, radius * (h - tilt), TP_WIDTH),
             (tilt, tilt, TP_IC_MARGIN, TP_WIDTH),
             (tilt, tilt, TP_IC[1] - TP_IC[0], TP_IC_WIDTH),
             (tilt, tilt, TP_IC_MARGIN, TP_ROOT_WIDTH),
             (tilt, -h, radius * (tilt + h), TP_ROOT_WIDTH),
             (-h, -h, down, TP_ROOT_WIDTH), (-h, 0., radius * h, TP_ROOT_WIDTH),
             (0., 0., RELIEF, TP_ROOT_WIDTH)]
    if not math.isclose(TP_CONTACT + sum(s[2] for s in spans), length, abs_tol=1e-7):
        raise ValueError("Touch ribbon developed length changed")
    return tip, spans, radius


def _touch_span(start, a, b, length, width):
    """Extrude an exact straight or circular XZ section from the common lower edge."""
    def normal(t):
        return V(-math.sin(t), 0, math.cos(t))

    if a == b:
        end = start + V(math.cos(a), 0, math.sin(a)) * length
        middle = (start + end) * .5
    else:
        r = length / (b - a)
        middle = start + (normal(a) - normal((a + b) / 2)) * r
        end = start + (normal(a) - normal(b)) * r

    def edge(offset, reverse):
        pts = [start + normal(a) * offset, middle + normal((a + b) / 2) * offset,
               end + normal(b) * offset]
        if reverse:
            pts.reverse()
        if a == b:
            return Part.makeLine(pts[0], pts[2])
        return Part.Arc(*pts).toShape()

    t = .075
    edges = [edge(t, False), Part.makeLine(end + normal(b) * t, end - normal(b) * t),
             edge(-t, True), Part.makeLine(start - normal(a) * t, start + normal(a) * t)]
    return end, Part.Face(Part.Wire(edges)).extrude(V(0, width, 0))


def _touch_tail(c, left, bottom, length):
    tip, spans, radius = _touch_profile(c, left, bottom, length)
    strip = _block(tip + TP_CONTACT / 2, c.y, CONTACT_Z - .15, TP_CONTACT, TP_WIDTH, .30)
    pos = V(tip + TP_CONTACT, c.y - TP_WIDTH / 2, CONTACT_Z)
    for span in spans:
        pos, section = _touch_span(pos, *span)
        strip = strip.fuse(section)
    strip = strip.removeSplitter()
    if len(strip.Solids) != 1 or math.hypot(pos.x - left, pos.z - bottom - GLASS_Z) > 1e-6:
        raise ValueError("Touch strip is disconnected or misses the glass edge")
    return strip, radius


def _assembly(parts, pins, screen):
    yield "PCB", _board(pins)
    for c in parts.values():
        yield c.ref, _device(c, pins)
    yield "OV5640_envelope", _camera(parts["U4"])
    panel = _display(parts["U5"], screen, LCD_SHORT)
    yield "LCD_TP_envelope", panel
    yield "LCD_tail", _lcd_tail(parts["U5"], screen, LCD_SHORT)
    yield "TP_tail_estimate", _touch_tail(parts["CN1"], panel.BoundBox.XMin, screen, TP_SHORT)[0]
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


def _touch_limits(c, glass_left, bottom):
    """Length lower bounds before allowing for the bends and the IC island."""
    dx = glass_left - (c.x + MOUTH_OFFSET - INSERTION)
    dz = bottom + GLASS_Z - CONTACT_Z
    flat = TP_CONTACT + 2 * RELIEF
    if dx <= flat or dz <= 0:
        raise ValueError("Touch contact and straight relief do not fit")
    return math.hypot(dx, dz), flat + math.hypot(dx - flat, dz)


def _screen_sweep(parts, bodies):
    """Check movable-screen combinations, leaving the short-tail STEP untouched."""
    tp, lcd = parts["CN1"], parts["U5"]
    # In the clockwise landscape orientation glass drawing A puts pin 1 at the top.
    target = 25.73 + TP_WIDTH / 2 - GLASS_HEIGHT / 2 + LCD_OFFSET
    print(f"CN1-U5 spacing {tp.y - lcd.y:.4f}, drawing A {target:.4f} mm")
    print("LCD_z LCD_L glass_left R_LCD LCD_to_H5 screen_to_U3 TP_chord TP_with_flats "
          "TP_L R_TP TP_top TP_to_SD TP_to_H4 TP_to_LCD TP_to_U9 TP_to_C52 TP_to_C53 TP_to_R32 [mm]")
    for z in (SCREEN_Z - .2, SCREEN_Z, SCREEN_Z + .2):
        for length in (LCD_SHORT, LCD_TAIL, LCD_TAIL + .3):
            tail = _lcd_tail(lcd, z, length)
            screen = _display(lcd, z, length)
            left = screen.BoundBox.XMin
            radius = _lcd_geometry(lcd, z, length)[3]
            limits = _touch_limits(tp, left, z)
            values = (z, length, left, radius, tail.distToShape(bodies["Head_5"])[0],
                      screen.distToShape(bodies["U3"])[0], *limits)
            for tp_length in (TP_SHORT, 26.3, 28.):
                strip, tp_radius = _touch_tail(tp, left, z, tp_length)
                _verify(dict(bodies, LCD_tail=tail, LCD_TP_envelope=screen, TP_tail_estimate=strip))
                tp_values = (tp_length, tp_radius, strip.optimalBoundingBox().ZMax,
                             strip.distToShape(bodies["SIM1"])[0],
                             strip.distToShape(bodies["Head_4"])[0], strip.distToShape(tail)[0])
                rail_gaps = tuple(strip.distToShape(bodies[ref])[0]
                                  for ref in ("U9", "C52", "C53", "R32"))
                print(" ".join(f"{v:8.3f}" for v in values + tp_values + rail_gaps))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-fit", action="store_true",
                        help="check display variants in memory without writing STEP")
    args = parser.parse_args()
    parts, pins = _parts()
    bodies = dict(_assembly(parts, pins, screen=SCREEN_Z))
    _verify(bodies)
    if args.check_fit:
        _screen_sweep(parts, bodies)
    else:
        _write(bodies, ROOT / "lmCam-fit.step")


if __name__ == "__main__":
    main()

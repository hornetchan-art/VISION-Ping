#!/usr/bin/env python3
"""Build the single-file live ping page.

Measurements happen in the visitor's browser at runtime; the build only
decodes the Natural Earth 110m land topology (land-110m.json) into coastline
polylines and a sparse dot field, and inlines them into index.html so any
static host can serve the page as one file.

Usage:  python3 build.py
"""

import json
from pathlib import Path

here = Path(__file__).resolve().parent


def decode_land(path):
    t = json.loads(Path(path).read_text())
    sx, sy = t["transform"]["scale"]
    tx, ty = t["transform"]["translate"]
    arcs = t["arcs"]

    def decode(i):
        x = y = 0
        out = []
        for dx, dy in arcs[i if i >= 0 else ~i]:
            x += dx
            y += dy
            out.append((round(x * sx + tx, 2), round(y * sy + ty, 2)))
        return out if i >= 0 else out[::-1]

    def ring(idxs):
        out = []
        for k, i in enumerate(idxs):
            p = decode(i)
            out.extend(p if k == 0 else p[1:])
        return out

    rings = []
    for g in t["objects"]["land"]["geometries"]:
        for poly in g["arcs"]:
            for r in poly:
                rings.append(ring(r))
    return rings


def split_dateline(rings):
    """Split rings at the antimeridian so projected lines never cross the globe."""
    segments = []
    for ring in rings:
        cur = []
        for p in ring:
            if cur and abs(p[0] - cur[-1][0]) > 180:
                if len(cur) > 1:
                    segments.append(cur)
                cur = []
            cur.append(p)
        if len(cur) > 1:
            segments.append(cur)
    return segments


def land_dots(rings, step=3.0):
    """Sparse point field inside land polygons (even-odd rule, holes included)."""
    boxes = []
    for r in rings:
        xs = [p[0] for p in r]
        ys = [p[1] for p in r]
        boxes.append((min(xs), min(ys), max(xs), max(ys), r))

    def inside(x, y):
        crossings = 0
        for minx, miny, maxx, maxy, r in boxes:
            if x < minx or x > maxx or y < miny or y > maxy:
                continue
            for i in range(len(r) - 1):
                x1, y1 = r[i]
                x2, y2 = r[i + 1]
                if (y1 > y) != (y2 > y):
                    if x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                        crossings += 1
        return crossings % 2 == 1

    dots = []
    lat, row = -84.0, 0
    while lat <= 84.0:
        lng, col = -180.0, 0
        while lng <= 180.0:
            # Deterministic jitter so the dots don't read as a rigid grid.
            x = lng + ((row * 7 + col * 13) % 5 - 2) * 0.22
            y = lat + ((row * 11 + col * 3) % 5 - 2) * 0.22
            if inside(x, y):
                dots.append([round(x, 1), round(y, 1)])
            lng += step
            col += 1
        lat += step
        row += 1
    return dots


def main():
    rings = decode_land(here / "land-110m.json")
    land = {"lines": split_dateline(rings), "dots": land_dots(rings)}

    tpl = (here / "index.template.html").read_text(encoding="utf-8")
    if "__LAND_DATA__" not in tpl:
        raise SystemExit("placeholder __LAND_DATA__ not found in template")
    out = tpl.replace("__LAND_DATA__", json.dumps(land, separators=(",", ":")))
    (here / "index.html").write_text(out, encoding="utf-8")
    print(f"built index.html  coast segments={len(land['lines'])}  "
          f"land dots={len(land['dots'])}  bytes={len(out)}")


if __name__ == "__main__":
    main()

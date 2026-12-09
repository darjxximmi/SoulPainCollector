import math, os, sys

PATH = [(-8000, 0), (-6300, -100), (-4500, -200), (-4200, -500), (-3500, -1150),
        (-2400, -2100), (-1200, -2900), (200, -3400), (1500, -3600), (2680, -3600),
        (3700, -3500), (4900, -3450), (6300, -3100), (7300, -2500), (7450, -1450),
        (6700, -400), (5300, -150), (4100, -120), (2955, -60), (2200, 380),
        (1100, 820), (-200, 1150), (-1400, 1330), (-1550, 1900), (-1500, 2400),
        (-800, 2650), (400, 2720), (1560, 2760)]

HALF_W = 350.0      # road half width in units
TOP_Z = 50.0        # top of the road
SIDE_Z = 0.0        # bottom of the side skirt
TILE = 700.0        # texture repeats every 700 units
STEP = 60.0         # spacing along the curve


def cr(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
    y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
    return (x, y)


def smooth(points, per_seg=60):
    pts = []
    n = len(points)
    for i in range(n - 1):
        p0 = points[max(0, i - 1)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(n - 1, i + 2)]
        for s in range(per_seg):
            pts.append(cr(p0, p1, p2, p3, s / float(per_seg)))
    pts.append(points[-1])
    return pts


def resample(pts, step):
    out = [pts[0]]
    acc = 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d <= 0:
            continue
        t = step - acc
        while t <= d:
            f = t / d
            out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            t += step
        acc = d - (t - step)
    if out[-1] != pts[-1]:
        out.append(pts[-1])
    return out


def mirror_v(v):
    # Mirror every second repeat so the texture's top and bottom rows always meet
    # their own reflection. This removes the visible seam without a seamless texture.
    k = math.floor(v)
    f = v - k
    if f < 1e-4:
        f = 1e-4
    if int(k) % 2 != 0:
        f = 1.0 - f
    return k + f


def build():
    pts = resample(smooth(PATH), STEP)
    verts, uvs, faces = [], [], []
    arc = 0.0
    for i, p in enumerate(pts):
        if i > 0:
            arc += math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])
        if i < len(pts) - 1:
            dx, dy = pts[i + 1][0] - p[0], pts[i + 1][1] - p[1]
        else:
            dx, dy = p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln          # left normal
        lx, ly = p[0] + nx * HALF_W, p[1] + ny * HALF_W
        rx, ry = p[0] - nx * HALF_W, p[1] - ny * HALF_W
        v = mirror_v(arc / TILE)
        # 0: left top, 1: right top, 2: left bottom, 3: right bottom
        verts += [(lx, ly, TOP_Z), (rx, ry, TOP_Z), (lx, ly, SIDE_Z), (rx, ry, SIDE_Z)]
        uvs += [(0.0, v), (1.0, v), (0.0, v), (1.0, v)]
    for i in range(len(pts) - 1):
        a = i * 4 + 1
        b = (i + 1) * 4 + 1
        # top: left(i) right(i) right(i+1) left(i+1) -> CCW from above
        faces.append((a - 1, a, b, b - 1))
        # left skirt
        faces.append(((i + 1) * 4 + 1, (i + 1) * 4 + 3, i * 4 + 3, i * 4 + 1))
        # right skirt
        faces.append((i * 4 + 2, i * 4 + 4, (i + 1) * 4 + 4, (i + 1) * 4 + 2))
    return verts, uvs, faces, arc


def write_obj(path):
    verts, uvs, faces, arc = build()
    lines = ["# Soul Pain Collector - road ribbon"]
    for v in verts:
        # Unreal's OBJ import negates Y, so write it negated to land on the real path.
        lines.append("v %.3f %.3f %.3f" % (v[0], -v[1], v[2]))
    for t in uvs:
        lines.append("vt %.4f %.4f" % t)
    for f in faces:
        idx = []
        for k in reversed(f):   # Y is mirrored on import, so reverse the winding back to up.

            idx.append("%d/%d" % (k + 1, k + 1))
        lines.append("f " + " ".join(idx))
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return len(verts), len(faces), arc


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("TEMP", "."), "spc", "Road.obj")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    v, f, arc = write_obj(out)
    print(out)
    print("verts", v, "faces", f, "length_cm", int(arc))

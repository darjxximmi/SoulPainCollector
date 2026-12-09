import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_road

ROAD_HALF = 350.0


def road_points():
    return make_road.resample(make_road.smooth(make_road.PATH), 40.0)


def min_dist(A, B):
    return min(math.hypot(a[0] - b[0], a[1] - b[1]) for a in A for b in B)


def rect_outline(cx, cy, w, h, yaw_deg, step=100.0):
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    corners = [(-w / 2.0, -h / 2.0), (w / 2.0, -h / 2.0), (w / 2.0, h / 2.0), (-w / 2.0, h / 2.0)]
    pts = []
    for i in range(4):
        x1, y1 = corners[i]
        x2, y2 = corners[(i + 1) % 4]
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / step))
        for k in range(n):
            f = k / float(n)
            lx = x1 + (x2 - x1) * f
            ly = y1 + (y2 - y1) * f
            pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    return pts


def ellipse_outline(bx, by, rx, ry, tilt_deg, step=100.0):
    a = math.radians(tilt_deg)
    ca, sa = math.cos(a), math.sin(a)
    n = max(36, int(2 * math.pi * max(rx, ry) / step))
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        lx, ly = rx * math.cos(t), ry * math.sin(t)
        pts.append((bx + lx * ca - ly * sa, by + lx * sa + ly * ca))
    return pts


def circle_outline(cx, cy, r, step=100.0):
    n = max(24, int(2 * math.pi * r / step))
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def main():
    road = road_points()
    half = ROAD_HALF
    towns = [("TownWest", -6750, -1650, 2500, 1700, -3.7),
             ("TownMiddle", -3324, -3432, 4200, 1700, -34.0)]
    zones = [("Zone1", -4500, -200, 900), ("Zone2", 2680, -3600, 800), ("Zone3", 2955, -60, 800)]
    bazaar = ellipse_outline(4400, -1850, 2200, 750, -12)

    for name, cx, cy, w, h, yaw in towns:
        out = rect_outline(cx, cy, w, h, yaw)
        d = min_dist(out, road)
        print("%-11s to road: %6.0f  clearance beyond road edge %6.0f" % (name, d, d - half))

    d = min_dist(bazaar, road)
    print("%-11s to road: %6.0f  clearance beyond road edge %6.0f" % ("Bazaar", d, d - half))

    for name, x, y, r in zones:
        print("%-11s to road: %6.0f  gap to disc edge %6.0f" % (name, min_dist(circle_outline(x, y, r), road), min_dist(circle_outline(x, y, r), road) - half))
    for name, x, y, r in zones:
        print("%-11s to Bazaar: %6.0f" % (name, min_dist(circle_outline(x, y, r), bazaar)))
    for name, cx, cy, w, h, yaw in towns:
        print("%-11s to Bazaar: %6.0f" % (name, min_dist(rect_outline(cx, cy, w, h, yaw), bazaar)))

    ax, ay, aw = 4535.0, 2770.0, 5890.0
    west = ax - aw / 2.0
    end = make_road.PATH[-1]
    print("road end (%.0f, %.0f); arena west wall x=%.0f; road stops %.0f before the wall"
          % (end[0], end[1], west, west - end[0]))

    xs = [p[0] for p in road]
    ys = [p[1] for p in road]
    print("road extents: x %.0f..%.0f  y %.0f..%.0f" % (min(xs), max(xs), min(ys), max(ys)))
    print("nav bounds:   x -8775..8225  y -4495..4505")


if __name__ == "__main__":
    main()

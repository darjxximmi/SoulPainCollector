"""Fit the hero camera to the concept map's anchor pixels.

The anchors are the same landmarks build_layout.py placed: town row, bazaar,
arena, the three zones and the cathedral court. Their image pixels (1600x900
frame, 0.18 m per pixel, centre at 800/450) are the targets; this solves for
camera position, look-at point and focal length so those world points reproject
onto those pixels.

    uv run --with numpy --with scipy python Tools/blender/fit_camera.py

The printed CAM_LOC / CAM_TARGET / CAM_LENS values are what atmos.py uses.
"""

import numpy as np
from scipy.optimize import minimize

CX, CY, S = 800.0, 450.0, 0.18
FRAME = (1600.0, 900.0)


def P(px, py):
    return np.array([-(px - CX) * S, (py - CY) * S, 0.0])


ANCHORS = {
    "road_west": (0, 352), "road_bend": (640, 300), "town_row": (530, 250),
    "town_towerD": (700, 128), "water_tower": (120, 140),
    "zoneA": (655, 292), "zoneB": (410, 378), "shrine": (1000, 350),
    "bazaar": (1180, 230), "arena": (1000, 92),
    "cathedral": (1255, 552), "ritual": (1215, 690), "road_end": (1270, 505),
}
WORLD = {k: P(*v) for k, v in ANCHORS.items()}
TARGET = {k: np.array([v[0] / FRAME[0], 1.0 - v[1] / FRAME[1]]) for k, v in ANCHORS.items()}


def project(params):
    cx, cy, cz, tx, ty, tz, lens = params
    C = np.array([cx, cy, cz])
    f = np.array([tx, ty, tz]) - C
    f /= np.linalg.norm(f)
    r = np.cross(f, np.array([0.0, 0.0, 1.0]))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    th = 18.0 / lens
    tv = th * 9.0 / 16.0
    out = {}
    for k, w in WORLD.items():
        d = w - C
        z = d @ f
        if z <= 1e-6:
            return None
        out[k] = np.array([(d @ r) / z / th, (d @ u) / z / tv]) * 0.5 + 0.5
    return out


def cost(params):
    if params[2] <= 70 or not (12 <= params[6] <= 110):
        return 1e3
    pr = project(params)
    if pr is None:
        return 1e3
    e = sum(float(((pr[k] - TARGET[k]) ** 2).sum()) for k in ANCHORS) / len(ANCHORS)
    C = np.array(params[:3])
    d = C - np.array(params[3:6])
    elev = np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1])))
    pen = max(0.0, abs(elev - 50.0) - 7.0) ** 2 * 4
    return e + pen


def main():
    rng = np.random.default_rng(3)
    best = None
    for _ in range(24):
        x0 = np.array([rng.uniform(-40, 40), rng.uniform(140, 260),
                       rng.uniform(170, 320), rng.uniform(-20, 20),
                       rng.uniform(-30, 30), rng.uniform(-6, 6),
                       rng.uniform(28, 50)])
        res = minimize(cost, x0, method="Nelder-Mead",
                       options={"maxiter": 6000, "xatol": 1e-4, "fatol": 1e-9})
        if best is None or res.fun < best.fun:
            best = res
    p = best.x
    print("cost %.6f" % best.fun)
    print("CAM_LOC = (%.2f, %.2f, %.2f)" % (p[0], p[1], p[2]))
    print("CAM_TARGET = (%.2f, %.2f, %.2f)" % (p[3], p[4], p[5]))
    print("CAM_LENS = %.2f" % p[6])
    pr = project(p)
    errs = []
    for k in ANCHORS:
        w, g = TARGET[k], pr[k]
        errs.append(float(np.hypot((w - g)[0] * FRAME[0], (w - g)[1] * FRAME[1])))
        print("%-13s want (%6.1f,%6.1f)  got (%6.1f,%6.1f)" %
              (k, w[0] * FRAME[0], (1 - w[1]) * FRAME[1],
               g[0] * FRAME[0], (1 - g[1]) * FRAME[1]))
    print("mean pixel error %.1f  max %.1f" % (np.mean(errs), np.max(errs)))


if __name__ == "__main__":
    main()

import sys

path = sys.argv[1] if len(sys.argv) > 1 else "C:/Users/AumD/AppData/Local/Temp/spc/Road.obj"

vs = []
with open(path) as fh:
    for line in fh:
        if line.startswith("vt "):
            parts = line.split()
            vs.append((float(parts[1]), float(parts[2])))

# four UVs per cross section, all the same v
section_v = vs[0::4]
sampled = [v[1] % 1.0 for v in section_v]   # what the texture sampler actually reads
deltas = []
for i in range(len(sampled) - 1):
    d = abs(sampled[i + 1] - sampled[i])
    deltas.append(min(d, 1.0 - d))   # 1.0 and 0.0 are the same place on a wrapping texture
big = [d for d in deltas if d > 0.35]
print("cross sections:", len(section_v))
print("v range: %.3f .. %.3f" % (min(v[1] for v in section_v), max(v[1] for v in section_v)))
print("largest step between sections: %.3f" % max(deltas))
print("steps bigger than a third of the texture:", len(big))
print("u range: %.3f .. %.3f" % (min(v[0] for v in vs), max(v[0] for v in vs)))

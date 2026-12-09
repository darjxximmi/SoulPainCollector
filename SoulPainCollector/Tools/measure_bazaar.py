# Measure every static mesh in the Scene_Bazaar_Vol1 pack: size and pivot offset.
import unreal

EAL = unreal.EditorAssetLibrary
LOG = []


def P(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)


def measure(path):
    try:
        m = EAL.load_asset(path)
    except Exception as e:
        P("ERR", path, e)
        return
    if not m:
        P("MISSING", path)
        return
    size = None
    low = None
    bb = None
    try:
        bb = m.get_bounding_box()
    except Exception:
        bb = None
    if bb is not None:
        try:
            mn = bb.get_editor_property("min")
            mx = bb.get_editor_property("max")
            size = (mx.x - mn.x, mx.y - mn.y, mx.z - mn.z)
            low = (mn.x, mn.y, mn.z)
        except Exception:
            size = None
    if size is None:
        try:
            b = m.get_bounds()
            ext = b.get_editor_property("box_extent")
            org = b.get_editor_property("origin")
            size = (ext.x * 2, ext.y * 2, ext.z * 2)
            low = (org.x - ext.x, org.y - ext.y, org.z - ext.z)
        except Exception as e:
            P("NOBOX", path, e)
            return
    P("%-52s %.1f x %.1f x %.1f   minz %.1f  minx %.1f  miny %.1f" % (
        m.get_name(), size[0], size[1], size[2], low[2], low[0], low[1]))


folder = "/Game/Scene_Bazaar_Vol1/Assets"
paths = EAL.list_assets(folder, recursive=True, include_folder=False)
for p in sorted(paths):
    a = None
    try:
        a = EAL.load_asset(p)
    except Exception:
        continue
    if isinstance(a, unreal.StaticMesh):
        measure(p)

open(unreal.Paths.project_dir() + "Saved/measure_bazaar.log", "w").write("\n".join(LOG))
unreal.log("[MEASURE] done %d meshes" % len(LOG))

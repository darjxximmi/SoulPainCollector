"""Dump every actor in L_Greel_Map (label, class, transform, mesh footprint) to JSON."""
import json
import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
import os
LES.load_level(os.environ.get("GREEL_LEVEL", "/Game/Maps/L_Greel_Map_v2"))

rows = []
for a in EAS.get_all_level_actors():
    try:
        lbl = a.get_actor_label()
    except Exception:
        lbl = ""
    loc = a.get_actor_location()
    fwd = a.get_actor_forward_vector()
    foot = [0.0, 0.0]
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        m = smc.static_mesh
        if m:
            e = m.get_bounds().box_extent
            s = smc.get_editor_property("relative_scale3d")
            foot = [e.x * abs(s.x) * 2.0 / 100.0, e.y * abs(s.y) * 2.0 / 100.0]
    rows.append({"l": lbl, "c": a.get_class().get_name(),
                 "x": round(loc.x / 100.0, 1), "y": round(loc.y / 100.0, 1), "z": round(loc.z / 100.0, 1),
                 "f": [round(foot[0], 1), round(foot[1], 1)],
                 "yaw": round(a.get_actor_rotation().yaw, 1)})

open(unreal.Paths.project_dir() + "Saved/greel_actors.json", "w").write(json.dumps(rows))
unreal.log("[GREELDUMP] actors %d" % len(rows))

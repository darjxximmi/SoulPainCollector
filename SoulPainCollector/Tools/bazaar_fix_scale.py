import json

ST = "editor_toolset.toolsets.scene.SceneTools."
AT = "editor_toolset.toolsets.actor.ActorTools."
OT = "editor_toolset.toolsets.object.ObjectTools."

FIX = {"_Body": 1.0, "_Drape": 1.0, "_Carpet": 1.0, "CenterCarpet": 1.0}


def call(n, a):
    return execute_tool(n, json.dumps(a))


def run():
    out = {"fixed": [], "failed": []}
    acts = call(ST + "find_actors", {"name": "Baz_", "tag": "", "collision_channels": []})["returnValue"]
    for a in acts:
        lbl = call(AT + "get_label", {"actor": a})["returnValue"]
        hit = None
        for key, zs in FIX.items():
            if key in lbl:
                hit = zs
        if hit is None:
            continue
        try:
            comps = call(AT + "get_components", {"actor": a})["returnValue"]
            comp = comps[0]
            cur = call(OT + "get_properties", {"instance": comp,
                                              "properties": ["RelativeScale3D"]})["returnValue"]
            sc = json.loads(cur)["RelativeScale3D"]
            call(OT + "set_properties", {"instance": comp, "values": json.dumps(
                {"RelativeScale3D": {"x": sc["x"], "y": sc["y"], "z": hit}})})
            out["fixed"].append(lbl)
        except Exception as exc:
            out["failed"].append(lbl + " | " + str(exc)[:80])
    return out

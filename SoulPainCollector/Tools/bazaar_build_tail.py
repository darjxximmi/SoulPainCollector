def call(n, a):
    return execute_tool(n, json.dumps(a))


def label_of(actor, label):
    for key in ("label", "new_label", "name"):
        try:
            call(AT + "set_label", {"actor": actor, key: label})
            return True
        except Exception:
            continue
    return False


def remove(pattern):
    n = 0
    try:
        acts = call(ST + "find_actors", {"name": pattern, "tag": "", "collision_channels": []})["returnValue"]
    except Exception:
        return 0
    for a in acts:
        for tool, args in (("delete_actor", {"actor": a}),
                           ("delete_actors", {"actors": [a]}),
                           ("destroy_actor", {"actor": a})):
            try:
                call(AT + tool, args)
                n += 1
                break
            except Exception:
                continue
    return n


def run():
    out = {"deleted": 0, "added": 0, "failed": []}
    out["deleted"] += remove("BLK_Stall_")
    out["deleted"] += remove("TST_")
    for (path, label, x, y, z, yaw, sx, sy, sz) in OPS:
        try:
            r = call(ST + "add_to_scene_from_asset", {
                "asset_path": path,
                "name": label,
                "xform": {"location": {"x": x, "y": y, "z": z},
                          "rotation": {"pitch": 0, "yaw": yaw, "roll": 0},
                          "scale": {"x": sx, "y": sy, "z": sz}}})
            actor = r["returnValue"]
            label_of(actor, label)
            out["added"] += 1
        except Exception as exc:
            out["failed"].append(label + " | " + str(exc)[:90])
    return out

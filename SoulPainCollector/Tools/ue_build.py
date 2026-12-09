# Runs one named build task inside the editor through the MCP script tool.
# Usage: python Tools/ue_build.py <task>
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcp_call as m

INNER = r'''
import json

BPT = "editor_toolset.toolsets.blueprint.BlueprintTools"
AT  = "editor_toolset.toolsets.asset.AssetTools"
OT  = "editor_toolset.toolsets.object.ObjectTools"

def bt(tool, args):
    return execute_tool(BPT + "." + tool, json.dumps(args))

def at(tool, args):
    return execute_tool(AT + "." + tool, json.dumps(args))

def ot(tool, args):
    return execute_tool(OT + "." + tool, json.dumps(args))

def bpref(bp_path):
    name = bp_path.split("/")[-1]
    return {"refPath": bp_path + "." + name}

def gpath(bp_path):
    name = bp_path.split("/")[-1]
    return {"refPath": bp_path + "." + name + ":EventGraph"}

def clear_graph(g):
    nodes = bt("find_nodes", {"graph": g, "title": ""}).get("returnValue") or []
    for n in nodes:
        bt("delete_node", {"node": n})
    return len(nodes)

def node_info(node):
    return bt("get_node_infos", {"nodes": [node]})["returnValue"][0]

def find_event(g, name):
    for cand in bt("find_nodes", {"graph": g, "title": name}).get("returnValue") or []:
        info = node_info(cand)
        if str(info["type_id"]).startswith("AddEvent"):
            return cand, info
    return None, None

def connect(out_info, out_name, in_info, in_name):
    out_pin = None
    for p in out_info["output_pins"]:
        if p["name"] == out_name:
            out_pin = p["pin_id"]
    in_pin = None
    for p in in_info["input_pins"]:
        if p["name"] == in_name:
            in_pin = p["pin_id"]
    if out_pin is None or in_pin is None:
        raise RuntimeError("pin not found: " + str(out_name) + " -> " + str(in_name))
    bt("connect_pins", {"output_pin": out_pin, "input_pin": in_pin})

def wire_timer(g, event_name, time):
    """Attach the graph's free Set Timer by Event node to a custom event."""
    ev, ev_info = find_event(g, event_name)
    if ev is None:
        raise RuntimeError("event not found: " + event_name)
    for cand in bt("find_nodes", {"graph": g, "title": "Set Timer by Event"}).get("returnValue") or []:
        info = node_info(cand)
        delegate = None
        for p in info["input_pins"]:
            if p["name"] == "Delegate":
                delegate = p
        if delegate is None or delegate["connected_pins"]:
            continue
        connect(ev_info, "OutputDelegate", info, "Delegate")
        for p in info["input_pins"]:
            if p["name"] == "Time":
                bt("set_pin_value", {"pin": p["pin_id"], "value": str(time)})
        return "wired"
    return "no free timer node"

def arrange(g):
    nodes = bt("find_nodes", {"graph": g, "title": ""}).get("returnValue") or []
    if nodes:
        bt("arrange_nodes", {"nodes": nodes})
    return len(nodes)

def compile_bp(path):
    return bt("compile_blueprint", {"blueprint": bpref(path)})

def bp_vars(path):
    return bt("list_variables", {"blueprint": bpref(path)}).get("returnValue")

def build_part8():
    out = {}
    combat = "/Game/Prototype/Blueprints/Combat"

    # --- BP_Enemy_Caster -------------------------------------------------
    caster = combat + "/BP_Enemy_Caster"
    if not at("exists", {"path": caster + ".BP_Enemy_Caster"}).get("returnValue"):
        out["caster_dup"] = at("duplicate", {"path": combat + "/BP_Crystal",
                                             "new_path": caster})
    cdo = bt("get_default_object", {"blueprint": bpref(caster)})["returnValue"]
    try:
        ot("set_properties", {"instance": cdo,
                              "values": {"ContactDamage": 0.0, "AttackCooldown": 1.0}})
        out["caster_values"] = "set"
    except RuntimeError as e:
        out["caster_values"] = "error: " + str(e)[:200]

    g = gpath(caster)
    out["caster_cleared"] = clear_graph(g)
    code = (
        '(event EventTick (DeltaSeconds)\n'
        '  (Utilities|FlowControl|DoOnce false\n'
        '    (:Completed\n'
        '      (Utilities|Time|SetTimerbyEvent :Time 2.2 :bLooping true))))\n'
        '\n'
        '(event Custom|FireBolt\n'
        '  (bind player (Game|GetPlayerCharacter 0))\n'
        '  (bind dist (Transformation|GetDistanceTo :self self :OtherActor player))\n'
        '  (if (< dist 2000.0)\n'
                '    (bind here (Transformation|GetActorLocation :self self))\n'
        '    (bind up (+ here (Math|Vector|MakeVector 0.0 0.0 120.0)))\n'
        '    (bind target (Transformation|GetActorLocation :self player))\n'
        '    (bind aim (Math|Rotator|FindLookatRotation up target))\n'
        '    (bind bolt (Game|SpawnActorfromClass'
        ' "/Game/Prototype/Blueprints/Combat/BP_EnemyBolt.BP_EnemyBolt_C"'
        ' (Math|Transform|MakeTransform up aim)))))\n')
    bt("write_graph_dsl", {"graph": g, "code": code})
    out["caster_timer"] = wire_timer(g, "FireBolt", 2.2)
    out["caster_nodes"] = arrange(g)
    out["caster_compile"] = str(compile_bp(caster))[:300]

    # --- BP_EnemyBolt ----------------------------------------------------
    bolt = combat + "/BP_EnemyBolt"
    if not at("exists", {"path": bolt + ".BP_EnemyBolt"}).get("returnValue"):
        out["bolt_dup"] = at("duplicate", {"path": combat + "/BP_Bullet",
                                           "new_path": bolt})
    bdo = bt("get_default_object", {"blueprint": bpref(bolt)})["returnValue"]
    try:
        ot("set_properties", {"instance": bdo, "values": {"Damage": 8.0}})
        out["bolt_damage"] = "set"
    except RuntimeError as e:
        out["bolt_damage"] = "error: " + str(e)[:200]
    gb = gpath(bolt)
    out["bolt_cleared"] = clear_graph(gb)
    tail = (
        '  (bind _self self)\n'
        '  (if (Actor|ActorHasTag OtherActor "Player")\n'
        '    (Game|Damage|ApplyDamage OtherActor (Variables|Default|GetDamage) 0 _self)\n'
        '    (Actor|DestroyActor _self)\n'
        '    (else\n'
        '      (Actor|DestroyActor _self))))\n')
    head = '(event EventBeginPlay\n  (Actor|SetLifeSpan :InLifespan 3.0))\n\n'
    variants = [
        head + '(event Collision|EventActorBeginOverlap (OtherActor)\n' + tail,
        head + '(event AddEvent|Collision|EventActorBeginOverlap (OtherActor)\n' + tail,
    ]
    wrote = None
    for i, code in enumerate(variants):
        try:
            bt("write_graph_dsl", {"graph": gb, "code": code})
            wrote = i
            break
        except RuntimeError:
            clear_graph(gb)
    out["bolt_variant"] = wrote
    out["bolt_nodes"] = arrange(gb)
    out["bolt_compile"] = str(compile_bp(bolt))[:300]

    # --- BP_Enemy_Rusher values -----------------------------------------
    rusher = combat + "/BP_Enemy_Rusher"
    rdo = bt("get_default_object", {"blueprint": bpref(rusher)})["returnValue"]
    try:
        ot("set_properties", {"instance": rdo,
                              "values": {"ContactDamage": 15.0, "AttackCooldown": 0.8}})
        out["rusher_values"] = "set"
    except RuntimeError as e:
        out["rusher_values"] = "error: " + str(e)[:200]
    out["rusher_compile"] = str(compile_bp(rusher))[:200]
    return out

BOX = "/Game/UI/Dialogue/Widgets/WBP_DialogueBox"
TRIG = "/Game/Blueprints/BP_DialogueTrigger_NEW"

def call_node_id(g, dispatcher):
    for tid in bt("find_node_types", {"graph": g, "type_id_filter": dispatcher,
                                      "context_pins": []}).get("returnValue") or []:
        name = tid if isinstance(tid, str) else (tid.get("typeId") or "")
        if "Call" in name and "Unbind" not in name and "Bind" not in name:
            return name
    return None

def build_part9():
    out = {}
    box = BOX + "/WBP_DialogueBox"
    trig = TRIG + "/BP_DialogueTrigger_NEW"
    gb = {"refPath": BOX + ".WBP_DialogueBox:EventGraph"}
    gt = {"refPath": TRIG + ".BP_DialogueTrigger_NEW:EventGraph"}

    # widget: dispatcher + call at the end of FinishScene
    names = []
    for d in bt("list_event_dispatchers", {"blueprint": bpref(BOX)}).get("returnValue") or []:
        names.append(d["refPath"].split(":")[-1] if isinstance(d, dict) else str(d))
    out["dispatchers"] = names
    if "OnSceneFinished" not in names:
        bt("add_event_dispatcher", {"blueprint": bpref(BOX), "name": "OnSceneFinished"})
    out["call_id"] = call_node_id(gb, "OnSceneFinished")
    enable = None
    remove = None
    for n in bt("find_nodes", {"graph": gb, "title": ""}).get("returnValue") or []:
        info = node_info(n)
        tid = str(info["type_id"])
        if "EnableInput" in tid:
            enable = info
        if "RemoveFromParent" in tid:
            remove = info
    if enable is None or remove is None:
        out["widget"] = "enable/remove node missing"
        return out
    call = bt("create_node", {"graph": gb,
                              "type_id": out["call_id"],
                              "pos": {"x": 900, "y": 1200}})["returnValue"]
    call_info = node_info(call)
    # EnableInput -> Call -> RemoveFromParent
    enable_then = [p for p in enable["output_pins"] if p["name"] == "then"][0]
    remove_exec = [p for p in remove["input_pins"] if p["name"] == "execute"][0]
    if remove_exec["connected_pins"]:
        bt("break_pins", {"output_pin": remove_exec["connected_pins"][0],
                          "input_pin": remove_exec["pin_id"]})
    connect(enable, "then", call_info, "execute")
    connect(call_info, "then", {"input_pins": [remove_exec], "output_pins": []}, "execute")
    out["widget"] = "call inserted"
    out["widget_compile"] = str(compile_bp(BOX))[:200]
    return out

def build_part9b():
    out = {}
    trig = TRIG + "/BP_DialogueTrigger_NEW"
    gt = {"refPath": TRIG + ".BP_DialogueTrigger_NEW:EventGraph"}
    names = []
    for d in bt("list_event_dispatchers", {"blueprint": bpref(TRIG)}).get("returnValue") or []:
        names.append(d["refPath"].split(":")[-1] if isinstance(d, dict) else str(d))
    if "OnDialogueFinished" not in names:
        bt("add_event_dispatcher", {"blueprint": bpref(TRIG), "name": "OnDialogueFinished"})
    out["dispatchers"] = names
    out["bind_ids"] = [t for t in bt("find_node_types", {"graph": gt, "type_id_filter": "OnSceneFinished",
                                                          "context_pins": []}).get("returnValue") or []]
    out["own_event"] = [node_info(n)["type_id"] for n in bt("find_nodes", {"graph": gt, "title": "OnDialogueFinished"}).get("returnValue") or []]
    return out

def build_part9c():
    out = {}
    gt = {"refPath": TRIG + ".BP_DialogueTrigger_NEW:EventGraph"}
    call_id = "Default|CallOnDialogueFinished"
    bind_id = "Default|BindEventtoOnSceneFinished"
    ev = bt("create_node", {"graph": gt, "type_id": "AddEvent|Custom|OnDialogueFinished",
                            "pos": {"x": 0, "y": 2200}})["returnValue"]
    call = bt("create_node", {"graph": gt, "type_id": call_id,
                              "pos": {"x": 400, "y": 2200}})["returnValue"]
    bind = bt("create_node", {"graph": gt, "type_id": bind_id,
                              "pos": {"x": 400, "y": 2600}})["returnValue"]
    out["bind_pins"] = {
        "in": [p["name"] for p in node_info(bind)["input_pins"]],
        "out": [p["name"] for p in node_info(bind)["output_pins"]],
    }
    out["ev_pins"] = {
        "in": [p["name"] for p in node_info(ev)["input_pins"]],
        "out": [p["name"] for p in node_info(ev)["output_pins"]],
    }
    return out

def build_part9d():
    out = {}
    gt = {"refPath": TRIG + ".BP_DialogueTrigger_NEW:EventGraph"}

    # remove the loose nodes made by earlier attempts
    for n in bt("find_nodes", {"graph": gt, "title": ""}).get("returnValue") or []:
        tid = str(node_info(n)["type_id"])
        if tid in ("AddEvent|Custom|CustomEvent", "|CallOnDialogueFinished",
                   "|BindEventtoOnSceneFinished", "Default|CallOnDialogueFinished",
                   "Default|BindEventtoOnSceneFinished"):
            bt("delete_node", {"node": n})

    ev = bt("add_event", {"blueprint": bpref(TRIG), "event_name": "OnDialogueFinished",
                          "position": {"x": 0, "y": 2400}})["returnValue"]
    ev_info = node_info(ev)
    call = bt("create_node", {"graph": gt, "type_id": "Default|CallOnDialogueFinished",
                              "pos": {"x": 400, "y": 2400}})["returnValue"]
    connect(ev_info, "then", node_info(call), "execute")

    bind = bt("create_node", {"graph": gt, "type_id": "Default|BindEventtoOnSceneFinished",
                              "pos": {"x": 700, "y": 2700}})["returnValue"]
    found = {"bind": node_info(bind), "ev": ev_info}
    for n in bt("find_nodes", {"graph": gt, "title": ""}).get("returnValue") or []:
        info = node_info(n)
        tid = str(info["type_id"]).lower()
        if "addtoviewport" in tid:
            found["add"] = info
        if "disableinput" in tid:
            found["disable"] = info
    if len(found) < 4:
        out["found"] = sorted(found.keys())
        return out

    getw = bt("create_node", {"graph": gt, "type_id": "Variables|Default|GetDialogueWidget",
                              "pos": {"x": 150, "y": 2600}})["returnValue"]
    connect(node_info(getw), "DialogueWidget", found["bind"], "self")
    connect(found["ev"], "OutputDelegate", found["bind"], "Delegate")

    # StartScene: AddToViewport -> Bind -> DisableInput
    disable_exec = [p for p in found["disable"]["input_pins"] if p["name"] == "execute"][0]
    if disable_exec["connected_pins"]:
        bt("break_pins", {"output_pin": disable_exec["connected_pins"][0],
                          "input_pin": disable_exec["pin_id"]})
    connect(found["add"], "then", found["bind"], "execute")
    connect(found["bind"], "then", found["disable"], "execute")
    out["nodes"] = arrange(gt)
    out["compile"] = str(compile_bp(TRIG))[:300]
    out["dsl"] = bt("read_graph_dsl", {"graph": gt})["returnValue"][:900]
    return out

def build_part9e():
    out = {}
    gt = {"refPath": TRIG + ".BP_DialogueTrigger_NEW:EventGraph"}
    for n in bt("find_nodes", {"graph": gt, "title": ""}).get("returnValue") or []:
        tid = str(node_info(n)["type_id"])
        if tid.startswith("AddEvent|Custom|CustomEvent") or tid.endswith("|CallOnDialogueFinished"):
            bt("delete_node", {"node": n})

    ev = bt("add_event", {"blueprint": bpref(TRIG), "event_name": "SceneFinished",
                          "position": {"x": 0, "y": 2400}})["returnValue"]
    ev_info = node_info(ev)
    call = bt("create_node", {"graph": gt, "type_id": "Default|CallOnDialogueFinished",
                              "pos": {"x": 400, "y": 2400}})["returnValue"]
    connect(ev_info, "then", node_info(call), "execute")

    bind = None
    for n in bt("find_nodes", {"graph": gt, "title": ""}).get("returnValue") or []:
        info = node_info(n)
        if "BindEventtoOnSceneFinished" in str(info["type_id"]):
            bind = info
    if bind is None:
        return {"error": "bind node missing"}
    for p in bind["input_pins"]:
        if p["name"] == "Delegate" and p["connected_pins"]:
            bt("break_pins", {"output_pin": p["connected_pins"][0], "input_pin": p["pin_id"]})
    connect(ev_info, "OutputDelegate", bind, "Delegate")
    out["nodes"] = arrange(gt)
    out["compile"] = str(compile_bp(TRIG))[:300]
    out["dsl"] = bt("read_graph_dsl", {"graph": gt})["returnValue"][:1000]
    return out

TASKS = {"part8": build_part8, "part9": build_part9, "part9b": build_part9b, "part9c": build_part9c, "part9d": build_part9d, "part9e": build_part9e}

def run():
    return TASKS["__TASK__"]()
'''


def main():
    task = sys.argv[1]
    script = INNER.replace("__TASK__", task)
    m.init()
    out = m.call("editor_toolset.toolsets.programmatic.ProgrammaticToolset",
                 "execute_tool_script", {"script": script})
    try:
        parsed = json.loads(out)
        val = parsed.get("returnValue", parsed)
        try:
            val = json.loads(val)
        except Exception:
            pass
        print(json.dumps(val, indent=1)[:6000])
    except Exception:
        print(out[:6000])


main()

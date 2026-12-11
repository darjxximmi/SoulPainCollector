# Section 6.5: the caster's laser cannon graph (FireLaser + looping timer).
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

CAST = "/Game/Greel/Animations/Meshy_AI_RiggedCrystalMonster_20261209_animated_ue5_mannequin_mage_soell_cast_1_Anim"
WALK = "/Game/Greel/Animations/Meshy_AI_RiggedCrystalMonster_20261209_animated_ue5_mannequin_Slow_Orc_Walk"

INNER = r'''
import json

BPT = "editor_toolset.toolsets.blueprint.BlueprintTools"
AT  = "editor_toolset.toolsets.asset.AssetTools"

CAST = "__CAST__"
WALK = "__WALK__"

def bt(tool, args):
    return execute_tool(BPT + "." + tool, json.dumps(args))

def at(tool, args):
    return execute_tool(AT + "." + tool, json.dumps(args))

def node_info(node):
    return bt("get_node_infos", {"nodes": [node]})["returnValue"][0]

def connect(out_info, out_name, in_info, in_name):
    op = None
    for p in out_info["output_pins"]:
        if p["name"] == out_name:
            op = p["pin_id"]
    ip = None
    for p in in_info["input_pins"]:
        if p["name"] == in_name:
            ip = p["pin_id"]
    if op is None or ip is None:
        raise RuntimeError("pin not found " + out_name + " -> " + in_name)
    bt("connect_pins", {"output_pin": op, "input_pin": ip})

def build():
    BP = "/Game/Prototype/Blueprints/Greel/BP_Enemy_Caster_Greel"
    BPREF = {"refPath": BP + ".BP_Enemy_Caster_Greel"}
    G = {"refPath": BP + ".BP_Enemy_Caster_Greel:EventGraph"}

    code = (
        '(event Custom|FireLaser\n'
        '  (bind player (Game|GetPlayerCharacter 0))\n'
        '  (bind dist (Transformation|GetDistanceTo :self self :OtherActor player))\n'
        '  (if (< dist (Variables|Default|GetAttackRange))\n'
        '    (bind mesh (Variables|Character|GetMesh))\n'
        '    (bind core (Transformation|GetSocketLocation :self mesh :InSocketName "Core"))\n'
        '    (Components|Animation|PlayAnimation mesh CAST_BP false)\n'
        '    (Niagara|SpawnSystematLocation NS_STAR core (Math|Rotator|MakeRotator 0.0 0.0 0.0)'
        ' (Math|Vector|MakeVector 1.0 1.0 1.0) true true 0 true)\n'
        '    (Utilities|FlowControl|Delay (Variables|Default|GetChargeTime))\n'
        '    (Game|SpawnActorfromClass'
        ' "/Game/Prototype/Blueprints/Greel/BP_LaserBeam.BP_LaserBeam_C"'
        ' (Transformation|GetSocketTransform :self mesh :InSocketName "Core"))\n'
        '    (Components|Animation|PlayAnimation mesh WALK_BP true)))\n'
    )
    code = code.replace("CAST_BP", '"' + CAST + "." + CAST.split("/")[-1] + '"')
    code = code.replace("WALK_BP", '"' + WALK + "." + WALK.split("/")[-1] + '"')
    code = code.replace("NS_STAR",
                        '"/Game/FreeNiagaraPack/Effects/NS_StarTrack_Medium.NS_StarTrack_Medium"')

    out = {}
    bt("write_graph_dsl", {"graph": G, "code": code})
    out["written"] = "ok"

    fire = None
    for cand in bt("find_nodes", {"graph": G, "title": "FireLaser"}).get("returnValue") or []:
        info = node_info(cand)
        if str(info["type_id"]).startswith("AddEvent"):
            fire = info
            break
    if fire is None:
        raise RuntimeError("FireLaser event not found")
    out["fire_type"] = fire["type_id"]

    # the timer node: the DSL cannot write a parent call, so it is created here
    timer = bt("create_node", {"graph": G,
                               "type_id": "Utilities|Time|SetTimerbyEvent",
                               "pos": {"x": 900, "y": -400}})["returnValue"]
    out["timer_node"] = timer

    bp_node = None
    for cand in bt("find_nodes", {"graph": G, "title": "BeginPlay"}).get("returnValue") or []:
        info = node_info(cand)
        if str(info["type_id"]) == "EventBeginPlay":
            bp_node = info
    chain_head = None
    if bp_node is not None:
        bp_exec = [p for p in bp_node["output_pins"] if p["type_id"] == "Exec"][0]
        if bp_exec["connected_pins"]:
            ref = bp_exec["connected_pins"][0]["node"]["refPath"]
            chain_head = node_info({"refPath": ref})
    out["parent_call"] = chain_head["type_id"] if chain_head else None
    timer_info = node_info(timer)
    if chain_head is not None:
        head_exec = [p for p in chain_head["output_pins"] if p["type_id"] == "Exec"][0]
        timer_exec = [p for p in timer_info["input_pins"] if p["type_id"] == "Exec"][0]
        if not timer_exec["connected_pins"]:
            bt("connect_pins", {"output_pin": head_exec["pin_id"],
                                "input_pin": timer_exec["pin_id"]})
            out["beginplay_chain"] = "linked"

    timers = [timer]
    for cand in timers:
        info = node_info(cand)
        delegate = [p for p in info["input_pins"] if p["name"] == "Delegate"][0]
        if delegate["connected_pins"]:
            continue
        connect(fire, "OutputDelegate", info, "Delegate")
        for p in info["input_pins"]:
            if p["name"] == "Time":
                bt("set_pin_value", {"pin": p["pin_id"], "value": "2.5"})
            if p["name"] == "Looping":
                bt("set_pin_value", {"pin": p["pin_id"], "value": "true"})
        out["timer"] = "wired"

    nodes = bt("find_nodes", {"graph": G, "title": ""}).get("returnValue") or []
    if nodes:
        bt("arrange_nodes", {"nodes": nodes})
    out["nodes"] = len(nodes)
    out["compile"] = str(bt("compile_blueprint", {"blueprint": BPREF}))[:600]
    out["save"] = str(at("save_assets", {"asset_paths": [BP]}))[:200]
    out["dsl"] = bt("read_graph_dsl", {"graph": G}).get("returnValue")
    return out

def run():
    return build()
'''

INNER = INNER.replace("__CAST__", CAST).replace("__WALK__", WALK)

m.init()
res = m.call("editor_toolset.toolsets.programmatic.ProgrammaticToolset",
             "execute_tool_script", {"script": INNER})
try:
    val = json.loads(res).get("returnValue", res)
    try:
        val = json.loads(val)
    except Exception:
        pass
    print(json.dumps(val, indent=1)[:7000])
except Exception:
    print(res[:6000])

"""6.6 BP_LaserBeam: duplicate the bolt, write the graph, sprites."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcp_call as m

BP = "/Game/Prototype/Blueprints/Greel/BP_LaserBeam"
REF = BP + ".BP_LaserBeam"
GRAPH = {"refPath": REF + ":EventGraph"}

CODE = (
    '(event EventBeginPlay\n'
    '  (Actor|SetLifeSpan 3.0)\n'
    '  (Variables|Default|SetDamage 20.0)\n'
    '  (Game|Components|ProjectileMovement|SetVelocityinLocalSpace'
    ' (Variables|Default|GetProjectileMovement)'
    ' (Math|Vector|MakeVector 2400.0 0.0 0.0)))\n'
    '\n'
    '(event Collision|EventActorBeginOverlap (OtherActor)\n'
    '  (bind _self self)\n'
    '  (bind at (Transformation|GetActorLocation _self))\n'
    '  (if (Actor|ActorHasTag OtherActor "Player")\n'
    '    (Game|Damage|ApplyDamage OtherActor (Variables|Default|GetDamage) 0 _self)\n'
    '    (Niagara|SpawnSystematLocation :SystemTemplate '
    '"/Game/FreeStylizedLaserBeamVFX/VFX/Hit/NS_Hit_01.NS_Hit_01" :Location at)\n'
    '    (Actor|DestroyActor _self)\n'
    '    (else\n'
    '      (Niagara|SpawnSystematLocation :SystemTemplate '
    '"/Game/FreeStylizedLaserBeamVFX/VFX/Hit/NS_Hit_01.NS_Hit_01" :Location at)\n'
    '      (Actor|DestroyActor _self))))\n'
)


def bt(tool, args):
    return m.call("editor_toolset.toolsets.blueprint.BlueprintTools", tool, args)


def at(tool, args):
    return m.call("editor_toolset.toolsets.asset.AssetTools", tool, args)


def ot(tool, args):
    return m.call("editor_toolset.toolsets.object.ObjectTools", tool, args)


def build():
    out = {}
    if not json.loads(at("exists", {"path": REF}))["returnValue"]:
        out["dup"] = at("duplicate",
                        {"path": "/Game/Prototype/Blueprints/Combat/BP_EnemyBolt",
                         "new_path": BP})
    out["vars"] = json.loads(bt("list_variables", {"blueprint": {"refPath": REF}}))["returnValue"]
    cdo = json.loads(bt("get_default_object", {"blueprint": {"refPath": REF}}))["returnValue"]
    out["damage"] = ot("get_properties", {"instance": cdo, "properties": ["Damage"]})

    nodes = json.loads(bt("find_nodes", {"graph": GRAPH, "title": ""}))["returnValue"] or []
    for n in nodes:
        bt("delete_node", {"node": n})
    out["cleared"] = len(nodes)

    out["write"] = bt("write_graph_dsl", {"graph": GRAPH, "code": CODE})[:400]
    nodes = json.loads(bt("find_nodes", {"graph": GRAPH, "title": ""}))["returnValue"] or []
    out["nodes"] = len(nodes)
    if nodes:
        bt("arrange_nodes", {"nodes": nodes})
    out["compile"] = bt("compile_blueprint", {"blueprint": {"refPath": REF}})[:400]
    return out


if __name__ == "__main__":
    m.init()
    res = build()
    print(json.dumps(res, indent=1)[:2500])

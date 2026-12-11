# FireDualPistols with the documented IsValid / Flip-Flop free two-branch form.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
G = {"refPath": P + ":EventGraph"}
BULLET = "/Game/Prototype/Blueprints/BP_HeroBullet.BP_HeroBullet_C"

SHOT = ('(Game|SpawnActorfromClass :Class "%s" '
        ':SpawnTransform (Math|Transform|MakeTransform '
        ':Location (Transformation|GetWorldLocation (Variables|Default|GetMuzzle%s)) '
        ':Rotation (Math|Rotator|FindLookatRotation (Transformation|GetWorldLocation (Variables|Default|GetMuzzle%s)) '
        '(Transformation|GetActorLocation (Variables|Default|GetBestTarget)))) '
        ':CollisionHandlingOverride "AlwaysSpawn" :Owner self)')


def branch(side, flag, setter):
    return """(if (Variables|Default|Get%s)
        %s
        (Components|Activation|Activate (Variables|Default|GetFlash%s))
        (Variables|Default|Set%s %s)
        (else
          %s
          (Components|Activation|Activate (Variables|Default|GetFlash%s))
          (Variables|Default|Set%s %s)))""" % (
        flag, SHOT % (BULLET, side, side), side, flag, setter,
        SHOT % (BULLET, "L" if side == "R" else "R", "L" if side == "R" else "R"),
        "L" if side == "R" else "R", flag, "false" if setter == "true" else "true")


DSL = """(event Custom|FireDualPistols
  (Utilities|IsValid (Variables|Default|GetBestTarget)
    (:"Is Valid"
      %s)
    (:"Is Not Valid")))
""" % branch("R", "RightShot", "false")

m.init()
found = json.loads(m.call(B, "find_nodes", {"graph": G, "title": "FireDualPistols"}))["returnValue"]
for f in found:
    for n in {x["node"]["refPath"] for x in json.loads(m.call(B, "get_connected_subgraph", {"node": f}))["returnValue"]}:
        m.call(B, "delete_node", {"node": {"refPath": n}})
m.call(B, "add_event", {"blueprint": {"refPath": P}, "event_name": "FireDualPistols"})
print(m.call(B, "write_graph_dsl", {"graph": G, "code": DSL}).replace("\r\n", " ")[:300])
d = m.call(B, "read_graph_dsl", {"graph": G})
i = d.find("(event Custom|FireDualPistols")
print(d[i:i + 1400].replace("\\n", "\n") if i >= 0 else "MISSING")
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:300])
print("save", m.call(AS, "save_assets", {"asset_paths": [P]})[:60])

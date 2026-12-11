# Probe: find the DSL form that builds the two pistol branches.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
G = {"refPath": P + ":EventGraph"}
BULLET = "/Game/Prototype/Blueprints/BP_HeroBullet.BP_HeroBullet_C"

SHOT = ('(Game|SpawnActorfromClass :Class "%s" '
        ':SpawnTransform (Math|Transform|MakeTransform '
        ':Location (Transformation|GetWorldLocation (Variables|Default|GetMuzzleR)) '
        ':Rotation (Math|Rotator|FindLookatRotation (Transformation|GetWorldLocation (Variables|Default|GetMuzzleR)) '
        '(Transformation|GetActorLocation (Variables|Default|GetBestTarget)))) '
        ':CollisionHandlingOverride "AlwaysSpawn" :Owner self)') % BULLET

VARIANTS = {
    "spawn_only": "(if (Utilities|IsValid (Variables|Default|GetBestTarget))\n  %s)" % SHOT,
    "spawn_flash": "(if (Utilities|IsValid (Variables|Default|GetBestTarget))\n  %s\n  (Components|Activation|Activate (Variables|Default|GetFlashR)))" % SHOT,
    "nested": ("(if (Variables|Default|GetRightShot)\n  %s\n  (else\n    (Components|Activation|Activate (Variables|Default|GetFlashL))))" % SHOT),
}

m.init()
which = sys.argv[1]
body = VARIANTS[which]
found = json.loads(m.call(B, "find_nodes", {"graph": G, "title": "FireDualPistols"}))["returnValue"]
for f in found:
    sub = json.loads(m.call(B, "get_connected_subgraph", {"node": f}))["returnValue"]
    for n in {x["node"]["refPath"] for x in sub}:
        m.call(B, "delete_node", {"node": {"refPath": n}})
m.call(B, "add_event", {"blueprint": {"refPath": P}, "event_name": "FireDualPistols"})
code = "(event Custom|FireDualPistols\n  " + body.replace("\n", "\n  ") + ")\n"
print(m.call(B, "write_graph_dsl", {"graph": G, "code": code}).replace("\r\n", " ")[:300])
d = m.call(B, "read_graph_dsl", {"graph": G})
i = d.find("(event Custom|FireDualPistols")
print(d[i:i + 700].replace("\\n", "\n"))

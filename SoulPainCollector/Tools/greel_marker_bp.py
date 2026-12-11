# Create /Game/Prototype/Blueprints/Greel/BP_SpawnMarker_Greel (Actor with a visible billboard).
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
A = "editor_toolset.toolsets.actor.ActorTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
O = "editor_toolset.toolsets.object.ObjectTools"
DIR = "/Game/Prototype/Blueprints/Greel"
NAME = "BP_SpawnMarker_Greel"
PATH = DIR + "/" + NAME + "." + NAME

m.init()
ex = m.call(AS, "exists", {"path": PATH})
print("exists", ex[:120])
if "false" in ex.lower():
    print("create", m.call(B, "create", {"folder_path": DIR, "asset_name": NAME, "asset_type": {"refPath": "/Script/Engine.Actor"}})[:300])
print("parent", m.call(B, "get_parent", {"blueprint": {"refPath": PATH}})[:150])
try:
    comp = m.call(A, "add_component", {"owner": {"refPath": PATH}, "component_type": {"refPath": "/Script/Engine.BillboardComponent"}, "name": "Marker"})
    print("component", comp[:200])
    if comp.startswith("{"):
        comp_ref = json.loads(comp)["returnValue"]["refPath"]
        print("sprite", m.call(O, "set_properties", {"instance": {"refPath": comp_ref}, "values": json.dumps({"sprite": "/Engine/EditorResources/S_Actor.S_Actor"})})[:200])
except Exception as e:
    print("component error", e)
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": PATH}})[:150])
print("save", m.call(AS, "save_assets", {"asset_paths": [PATH]})[:80])

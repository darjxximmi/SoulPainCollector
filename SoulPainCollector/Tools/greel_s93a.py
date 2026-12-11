# 9.3 BP_LightProjectile: actor, four components, LightDamage variable.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
D = "/Game/Prototype/Blueprints/Greel"
LP = D + "/BP_LightProjectile.BP_LightProjectile"

m.init()
print(m.call(B, "create", {"asset_name": "BP_LightProjectile", "asset_type": "/Script/Engine.Actor",
                           "folder_path": D})[:200])

COMPS = [("Sphere", "/Script/Engine.SphereComponent"),
         ("Mesh", "/Script/Engine.StaticMeshComponent"),
         ("Movement", "/Script/Engine.ProjectileMovementComponent"),
         ("Trail", "/Script/Engine.NiagaraComponent")]
for name, cls in COMPS:
    print(name, m.call(B, "add_component", {"blueprint": {"refPath": LP}, "component_name": name,
                                            "component_type": {"refPath": cls}}).replace("\r\n", " ")[:160])

print("var", m.call(B, "add_variable", {"blueprint": {"refPath": LP}, "variable_name": "LightDamage",
                                        "variable_type": {"category": "float"}})[:160])

g = {"refPath": LP + ":EventGraph"}
for t in ("BeginOverlap", "SetLifeSpan", "SetVelocity", "MakeVector", "SetActorLocation"):
    r = json.loads(m.call(B, "find_node_types", {"graph": g, "type_id_filter": t, "context_pins": []}))["returnValue"]
    print(t, r[:6])

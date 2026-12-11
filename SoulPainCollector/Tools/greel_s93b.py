# 9.3 BP_LightProjectile: add its four components and the LightDamage variable.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
D = "/Game/Prototype/Blueprints/Greel"
LP = {"refPath": D + "/BP_LightProjectile.BP_LightProjectile"}

COMPS = [("Sphere", "SphereComponent", None),
         ("Mesh", "StaticMeshComponent", None),
         ("Movement", "ProjectileMovementComponent", None),
         ("Trail", "NiagaraComponent", None)]

m.init()
for name, cls, parent in COMPS:
    print(name, m.call(AR, "add_component", {"owner": LP, "component_type": cls, "name": name})[:160])
    if parent:
        print(" parent", m.call(AR, "set_parent_component",
                                {"owner": LP, "component": name, "parent": parent})[:120])

print("var", m.call(B, "add_variable", {"blueprint": LP, "name": "LightDamage",
                                        "variable_type": {"category": "float"}})[:160])
print("compile", m.call(B, "compile_blueprint", {"blueprint": LP})[:300])

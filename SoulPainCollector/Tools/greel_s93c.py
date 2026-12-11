# 9.3 BP_LightProjectile: components as object refs, LightDamage variable.
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
D = "/Game/Prototype/Blueprints/Greel"
LP = {"refPath": D + "/BP_LightProjectile.BP_LightProjectile"}

COMPS = [("Sphere", "/Script/Engine.SphereComponent"),
         ("Mesh", "/Script/Engine.StaticMeshComponent"),
         ("Movement", "/Script/Engine.ProjectileMovementComponent"),
         ("Trail", "/Script/Engine.NiagaraComponent")]

m.init()
for name, cls in COMPS:
    print(name, m.call(AR, "add_component",
                       {"owner": LP, "component_type": {"refPath": cls}, "name": name})[:200])

print("var", m.call(B, "add_variable", {"blueprint": LP, "name": "LightDamage",
                                        "type_name": "float", "container_type": "None"})[:200])
print("vars", m.call(B, "list_variables", {"blueprint": LP})[:200])
print("compile", m.call(B, "compile_blueprint", {"blueprint": LP})[:300])

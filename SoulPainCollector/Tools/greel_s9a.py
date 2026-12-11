# 9.1 BP_CathedralBoss: Core / HitSphere / Health components and the six variables.
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
D = "/Game/Prototype/Blueprints/Greel"
BOSS = {"refPath": D + "/BP_CathedralBoss.BP_CathedralBoss"}

COMPS = [("Core", "/Script/Engine.SceneComponent"),
         ("HitSphere", "/Script/Engine.SphereComponent"),
         ("Health", "/Game/Prototype/Blueprints/Greel/BPC_Health_Greel.BPC_Health_Greel_C")]
VARS = [("bAttacking", "bool"), ("bPhase2", "bool"), ("AttackInterval", "float"),
        ("RingCount", "int"), ("SpinOffset", "float"), ("LightDamage", "float")]

m.init()
for name, cls in COMPS:
    print(name, m.call(AR, "add_component",
                       {"owner": BOSS, "component_type": {"refPath": cls}, "name": name})[:180])
for name, t in VARS:
    print(name, m.call(B, "add_variable", {"blueprint": BOSS, "name": name, "type_name": t})[:120])
print("vars", m.call(B, "list_variables", {"blueprint": BOSS})[:300])
print("compile", m.call(B, "compile_blueprint", {"blueprint": BOSS})[:300])

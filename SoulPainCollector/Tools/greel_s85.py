# 8.5 BP_HeroBullet: actor, components, Damage, overlap damage and 2 s lifespan.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
D = "/Game/Prototype/Blueprints"
BP = D + "/BP_HeroBullet.BP_HeroBullet"

DSL = """(event Collision|EventActorBeginOverlap (OtherActor)
  (if (Actor|ActorHasTag OtherActor "Enemy")
    (Game|Damage|ApplyDamage OtherActor (Variables|Default|GetDamage) 0.0 self)
  (Niagara|SpawnSystematLocation "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit1.NS_Free_Magic_Hit1" (Transformation|GetActorLocation self))
  (Actor|DestroyActor self)))

(event EventBeginPlay
  (Actor|SetLifeSpan self 2.0))
"""

m.init()
print(m.call(B, "create", {"asset_name": "BP_HeroBullet", "asset_type": "/Script/Engine.Actor",
                           "folder_path": D})[:200])
owner = {"refPath": BP}
for name, cls in (("Sphere", "/Script/Engine.SphereComponent"),
                  ("Mesh", "/Script/Engine.StaticMeshComponent"),
                  ("Movement", "/Script/Engine.ProjectileMovementComponent")):
    print(name, m.call(AR, "add_component", {"owner": owner, "component_type": {"refPath": cls},
                                             "name": name})[:140])
print("var", m.call(B, "add_variable", {"blueprint": owner, "name": "Damage", "type_name": "float"})[:120])
print(m.call(B, "write_graph_dsl", {"graph": {"refPath": BP + ":EventGraph"}, "code": DSL}).replace("\r\n", " ")[:400])
print("compile", m.call(B, "compile_blueprint", {"blueprint": owner})[:300])
print("save", m.call(AS, "save_assets", {"asset_paths": [BP]})[:120])

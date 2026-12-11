# Finds level actors that use each Greel blueprint class.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

CLASSES = [
    "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel",
    "/Game/Prototype/Blueprints/Greel/BP_WaveDirector_Greel",
    "/Game/Prototype/Blueprints/Greel/BP_Enemy_Melee_A",
    "/Game/Prototype/Blueprints/Greel/BP_Enemy_Melee_B",
    "/Game/Prototype/Blueprints/Greel/BP_Enemy_Caster_Greel",
    "/Game/Prototype/Blueprints/Greel/BP_EnemyBase_Greel",
    "/Game/Prototype/Blueprints/Greel/BP_CathedralBoss",
    "/Game/Prototype/Blueprints/Greel/BP_CathedralBossTrigger",
    "/Game/Prototype/Blueprints/Greel/BP_SpawnMarker_Greel",
    "/Game/Prototype/Blueprints/Greel/BP_ZoneGate",
    "/Game/Prototype/Blueprints/Greel/BP_LaserBeam",
    "/Game/Prototype/Blueprints/Greel/BP_LightProjectile",
    "/Game/Prototype/Blueprints/Greel/BPC_Health_Greel",
    "/Game/Prototype/Blueprints/Combat/BP_WaveManager",
    "/Game/Prototype/Blueprints/Combat/BP_ZoneWaveManager",
    "/Game/Prototype/Blueprints/Combat/BP_Enemy_Caster",
    "/Game/Prototype/Blueprints/Combat/BP_Enemy_Rusher",
    "/Game/Prototype/Blueprints/Combat/BP_EnemyBase",
    "/Game/Prototype/Blueprints/Combat/BP_Crystal",
    "/Game/Prototype/Blueprints/Combat/BP_Shard",
    "/Game/Prototype/Blueprints/BP_Hero",
]

m.init()
out = {}
for c in CLASSES:
    path = c + "." + c.rsplit("/", 1)[1] + "_C"
    raw = m.call("editor_toolset.toolsets.scene.SceneTools", "find_actors",
                 {"name": "", "tag": "", "collision_channels": [],
                  "actor_type": {"refPath": path}})
    try:
        refs = [r["refPath"] for r in json.loads(raw)["returnValue"]]
    except Exception:
        refs = ["ERR " + str(raw)[:200]]
    out[c] = refs
    print("%-70s %d" % (c, len(refs)))
    for r in refs:
        print("    ", r)
json.dump(out, open(os.path.join(os.environ.get("TEMP", "/tmp"), "greel_found.json"), "w"), indent=1)

# Inventory: parent, variables, functions, dispatchers and components of every Greel blueprint.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

BPS = ["BP_ZoneWaveManager_Greel", "BP_CathedralBoss"]
BP = "/Game/Prototype/Blueprints/Greel/"

INNER = r'''
import json

BPT = "editor_toolset.toolsets.blueprint.BlueprintTools"
AT = "editor_toolset.toolsets.asset.AssetTools"
ART = "editor_toolset.toolsets.actor.ActorTools"

def bt(tool, args):
    return execute_tool(BPT + "." + tool, json.dumps(args))

def art(tool, args):
    return execute_tool(ART + "." + tool, json.dumps(args))

def run():
    out = {}
    for name in __NAMES__:
        p = "__BP__" + name
        ref = {"refPath": p + "." + name}
        info = {}
        info["parent"] = str(bt("get_parent", {"blueprint": ref}))[:200]
        info["vars"] = str(bt("list_variables", {"blueprint": ref}))[:900]
        info["funcs"] = str(bt("list_functions", {"blueprint": ref}))[:700]
        info["disp"] = str(bt("list_event_dispatchers", {"blueprint": ref}))[:500]
        info["graphs"] = str(bt("list_graphs", {"blueprint": ref}))[:500]
        cdo = {"refPath": p + ".Default__" + name + "_C"}
        info["comps"] = str(art("get_components", {"actor": cdo}))[:800]
        out[name] = info
    return out
'''

INNER = INNER.replace("__NAMES__", json.dumps(BPS)).replace("__BP__", BP)

m.init()
res = m.call("editor_toolset.toolsets.programmatic.ProgrammaticToolset",
             "execute_tool_script", {"script": INNER})
try:
    val = json.loads(res).get("returnValue", res)
    try:
        val = json.loads(val)
    except Exception:
        pass
    print(json.dumps(val, indent=1)[:9000])
except Exception:
    print(res[:4000])

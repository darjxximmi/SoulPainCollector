# Probe: read blueprint component templates through the SubobjectDataSubsystem.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

INNER = r'''
import unreal

def run():
    out = {}
    bp = unreal.load_asset("/Game/Prototype/Blueprints/Greel/BP_LaserBeam")
    out["bp"] = bp.get_name()
    out["has_subsys"] = hasattr(unreal, "SubobjectDataSubsystem")
    out["has_lib"] = hasattr(unreal, "SubobjectDataBlueprintFunctionLibrary")
    try:
        subsys = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        handles = subsys.k2_gather_subobject_data_for_blueprint(bp)
        lib = unreal.SubobjectDataBlueprintFunctionLibrary
        items = []
        for h in handles:
            try:
                obj = lib.get_object(h)
                items.append({
                    "var": str(lib.get_variable_name(h)),
                    "obj": obj.get_name() if obj else None,
                    "class": obj.get_class().get_name() if obj else None,
                    "display": str(lib.get_display_name(h)),
                })
            except Exception as exc:
                items.append({"err": str(exc)[:200]})
        out["items"] = items
    except Exception as exc:
        out["items_err"] = str(exc)[:400]
    return out
'''

m.init()
res = m.call("editor_toolset.toolsets.programmatic.ProgrammaticToolset",
             "execute_tool_script", {"script": INNER})
try:
    val = json.loads(res).get("returnValue", res)
    try:
        val = json.loads(val)
    except Exception:
        pass
    print(json.dumps(val, indent=1)[:6000])
except Exception:
    print(res[:4000])

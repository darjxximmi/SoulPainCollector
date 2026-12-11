# Prints a summary of the actors in the current level (runs inside the editor).
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

SCRIPT = r'''
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows = []
for a in eas.get_all_level_actors():
    try:
        lbl = a.get_actor_label()
    except Exception:
        lbl = ""
    try:
        cls = a.get_class().get_name()
    except Exception:
        cls = "?"
    try:
        path = a.get_class().get_path_name()
    except Exception:
        path = "?"
    rows.append({"l": lbl, "c": cls, "p": path})
print("TOTAL", len(rows))
kinds = {}
for r in rows:
    kinds[r["p"]] = kinds.get(r["p"], 0) + 1
print(json.dumps(sorted(kinds.items(), key=lambda kv: -kv[1]), indent=0))
print("---BP_ACTORS")
for r in rows:
    if "Prototype" in r["p"] or "Blueprint" in r["p"] or r["p"].startswith("/Game/Greel"):
        print(r["l"], "|", r["c"], "|", r["p"])
'''

m.init()
print(m.call("editor_toolset.toolsets.programmatic.ProgrammaticToolset", "execute_tool_script", {"script": SCRIPT}))

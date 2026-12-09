# Captures the Event Graph and function graphs of several Blueprints, plus their
# variables and event dispatchers, into one manifest.
# Usage: python Tools/bp_capture_set.py <out dir> <asset path> [asset path ...]
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcp_call as m
import bp_graph_shot as shot

BP = "editor_toolset.toolsets.blueprint.BlueprintTools"
SLATE = "SlateInspectorToolset.SlateInspectorToolset"


def list_after(lines, header):
    """Names of the listitem rows under a My Blueprint header (FUNCTIONS, etc.)."""
    out = []
    inside = False
    for ln in lines:
        s = ln.strip()
        if s.startswith('text "') and s[6:].rstrip('"') == header:
            inside = True
            continue
        if inside:
            if s.startswith("listitem ") or s.startswith("treeview") or s.startswith("text \""):
                mm = re.match(r'listitem "(.*?)"', s)
                if mm:
                    out.append(mm.group(1).replace("\\r", " ").replace("\\n", " ").strip())
                elif not s.startswith("listitem "):
                    break
    return out


def main():
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    m.init()
    manifest = {}
    for asset in sys.argv[2:]:
        name = asset.rsplit("/", 1)[-1]
        entry = {"asset": asset, "graphs": [], "variables": None, "dispatchers": None}
        try:
            v = m.call(BP, "list_variables", {"blueprint": {"refPath": asset}})
            entry["variables"] = v[:2000]
        except Exception as e:
            entry["variables"] = "ERR " + str(e)[:120]
        try:
            v = m.call(BP, "list_event_dispatchers", {"blueprint": {"refPath": asset}})
            entry["dispatchers"] = v[:1200]
        except Exception as e:
            entry["dispatchers"] = "ERR " + str(e)[:120]
        try:
            cap = shot.capture(asset, "EventGraph", os.path.join(out_dir, name + "_EventGraph.png"))
            entry["graphs"].append(cap)
        except Exception as e:
            entry["graphs"].append({"graph": "EventGraph", "error": str(e)[:200]})

        txt = shot.snapshot()
        funcs = list_after(txt.splitlines(), "FUNCTIONS")
        entry["functions"] = funcs
        for fn in funcs[:3]:
            try:
                lines = shot.snapshot().splitlines()
                i, r = shot.find(lines, 'listitem "' + fn + '"')
                if i is None:
                    continue
                m.call(SLATE, "Click", {"ref": shot.ref_of(lines[i]), "doubleClick": True})
                time.sleep(1.2)
                cap = shot.capture(asset, fn, os.path.join(out_dir, name + "_" + fn + ".png"))
                entry["graphs"].append(cap)
            except Exception as e:
                entry["graphs"].append({"graph": fn, "error": str(e)[:200]})
        manifest[name] = entry
    open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8").write(json.dumps(manifest, indent=1))
    print(json.dumps(manifest, indent=1))


main()

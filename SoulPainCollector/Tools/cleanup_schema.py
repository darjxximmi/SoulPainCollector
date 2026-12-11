# Prints the actor and asset tool schemas.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
for name in ("editor_toolset.toolsets.actor.ActorTools", "editor_toolset.toolsets.asset.AssetTools"):
    d = m.call("", "describe_toolset", {"toolset_name": name})
    try:
        data = json.loads(d)
    except Exception:
        print("RAW", name, str(d)[:800])
        continue
    print("=== " + name)
    for t in data.get("tools", []):
        print("- %s :: %s" % (t["name"], (t.get("description") or "")[:200].replace("\n", " ")))
        print("  in:", json.dumps(t.get("inputSchema", {}))[:600])

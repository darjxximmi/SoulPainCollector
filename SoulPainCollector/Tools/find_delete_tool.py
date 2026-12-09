# Lists every editor tool whose name mentions delete/destroy/remove/spawn/add.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
raw = m.call("", "list_toolsets", {})
print(str(raw)[:200])
names = []
try:
    for line in str(raw).splitlines():
        line = line.strip()
        if line.startswith("- "):
            names.append(line[2:].split(":")[0].strip())
except Exception:
    pass
print("toolsets:", len(names))
for n in names:
    d = m.call("", "describe_toolset", {"toolset_name": n})
    try:
        tools = json.loads(d).get("tools", [])
    except Exception:
        continue
    for t in tools:
        tn = t["name"].lower()
        if any(k in tn for k in ("delete", "destroy", "remove", "spawn", "duplicate")):
            print("%-45s %s" % (n, t["name"]))

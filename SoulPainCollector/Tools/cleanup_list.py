# Lists toolsets and the tools that mention level, actor, asset or delete.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
raw = m.call("", "list_toolsets", {})
print(str(raw)[:400])
names = []
for line in str(raw).splitlines():
    line = line.strip()
    if line.startswith("- "):
        names.append(line[2:].split(":")[0].strip())
print("toolsets:", len(names), names)
keys = ("level", "actor", "asset", "delete", "map", "save")
for n in names:
    d = m.call("", "describe_toolset", {"toolset_name": n})
    try:
        tools = json.loads(d).get("tools", [])
    except Exception:
        print("bad toolset", n, str(d)[:200])
        continue
    for t in tools:
        tn = t["name"].lower()
        if any(k in tn for k in keys):
            print("%-28s %-45s %s" % (n, t["name"], (t.get("description") or "")[:90]))

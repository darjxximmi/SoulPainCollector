# Lists every editor tool whose name or toolset mentions screen/capture/image/graph/slate/blueprint.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

KEYS = ("screen", "capture", "image", "graph", "slate", "blueprint", "viewport", "thumbnail")

m.init()
raw = m.call("", "list_toolsets", {})
names = []
for line in str(raw).splitlines():
    line = line.strip()
    if line.startswith("- "):
        names.append(line[2:].split(":")[0].strip())
print("toolsets:", len(names))
for n in names:
    low = n.lower()
    if any(k in low for k in KEYS):
        print("TOOLSET", n)
    d = m.call("", "describe_toolset", {"toolset_name": n})
    try:
        tools = json.loads(d).get("tools", [])
    except Exception:
        continue
    for t in tools:
        tn = t["name"].lower()
        if any(k in tn for k in KEYS):
            print("%-45s %s" % (n, t["name"]))

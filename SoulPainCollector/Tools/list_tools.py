import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

m.init()
res = m._post({"method": "tools/list", "params": {}})
names = [t["name"] for t in res["result"]["tools"]]
print(len(names))
content = m.call("editor_toolset.toolsets.blueprint.BlueprintTools", "describe_toolset",
                 {"toolset_name": "editor_toolset.toolsets.blueprint.BlueprintTools"})
print(content[:4000])

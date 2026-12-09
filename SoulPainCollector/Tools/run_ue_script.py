# Runs an in-editor tool script (a .py file that defines run()) through the editor MCP.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

TOOLSET = "editor_toolset.toolsets.programmatic.ProgrammaticToolset"


def main():
    path = sys.argv[1]
    script = open(path, encoding="utf-8").read()
    m.init()
    out = m.call(TOOLSET, "execute_tool_script", {"script": script})
    try:
        parsed = json.loads(out)
        if isinstance(parsed, dict) and "returnValue" in parsed:
            val = parsed["returnValue"]
            try:
                val = json.loads(val)
            except Exception:
                pass
            print(json.dumps(val, indent=1)[:6000])
            return
    except Exception:
        pass
    print(out[:6000])


main()

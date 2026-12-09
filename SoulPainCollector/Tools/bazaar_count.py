# Counts the bazaar actors in the open level and prints their labels.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

ST = "editor_toolset.toolsets.scene.SceneTools"
AT = "editor_toolset.toolsets.actor.ActorTools"

m.init()
raw = m.call(ST, "find_actors", {"name": "Baz_", "tag": "", "collision_channels": []})
try:
    acts = json.loads(raw)["returnValue"]
except Exception:
    print("RAW:", str(raw)[:400])
    raise SystemExit(1)
labels = []
for a in acts:
    r = m.call(AT, "get_label", {"actor": a})
    try:
        labels.append(json.loads(r)["returnValue"])
    except Exception:
        labels.append("?" + r[:40])
print("count", len(labels))
print("unique", len(set(labels)))
for l in sorted(labels):
    print(" ", l)

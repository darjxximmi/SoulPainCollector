import json, sys
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
B = 'editor_toolset.toolsets.blueprint.BlueprintTools'

def clean(base, entry_suffix):
    nodes = json.loads(m.call(B, 'find_nodes', {'graph': {'refPath': base}, 'title': ''}))['returnValue']
    allrefs = {n['refPath'] for n in nodes}
    sub = json.loads(m.call(B, 'get_connected_subgraph', {'node': {'refPath': base + '.' + entry_suffix}}))['returnValue']
    seen = set()
    for n in sub:
        seen.add(n['refPath'] if 'refPath' in n else n['node']['refPath'])
        for p in n.get('input_pins', []) + n.get('output_pins', []):
            for c in p.get('connected_pins', []):
                seen.add(c['node']['refPath'])
    extra = sorted(allrefs - seen)
    for r in extra:
        print('delete', r.split('.')[-1], m.call(B, 'delete_node', {'node': {'refPath': r}})[:40])
    return len(allrefs), len(extra)

if __name__ == '__main__':
    print(clean(sys.argv[1], sys.argv[2]))

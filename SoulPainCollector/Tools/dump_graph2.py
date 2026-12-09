import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
TS = 'editor_toolset.toolsets.blueprint.BlueprintTools'
graph = {'refPath': sys.argv[1]}

def post(tool, args):
    r = m._post({'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {
        'toolset_name': TS, 'tool_name': tool, 'arguments': args}}})
    return json.loads(r['result']['content'][0]['text'])['returnValue']

nodes = post('find_nodes', {'graph': graph, 'title': ''})
print('found', len(nodes))
nodes = [n['refPath'] for n in nodes]
infos = []
for i in range(0, len(nodes), 20):
    infos.extend(post('get_node_infos', {'nodes': [{'refPath': r} for r in nodes[i:i+20]]}))
for info in infos:
    ref = info['node']['refPath']
    print('\n==', ref.split(':')[-1], '|', info.get('type_id'))
    for p in info.get('output_pins', []):
        if p.get('type_id') != 'Exec':
            continue
        dests = ['%s[%s]' % (c['node']['refPath'].split(':')[-1], c.get('index_id','?')) for c in (p.get('connected_pins') or [])]
        print('   OUT %-12s -> %s' % (p.get('name'), ', '.join(dests) or 'NONE'))
    for p in info.get('input_pins', []):
        if p.get('type_id') != 'Exec':
            continue
        srcs = ['%s[%s]' % (c['node']['refPath'].split(':')[-1], c.get('index_id','?')) for c in (p.get('connected_pins') or [])]
        print('   IN  %-12s <- %s' % (p.get('name'), ', '.join(srcs) or 'NONE'))

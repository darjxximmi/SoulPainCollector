import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
TS = 'editor_toolset.toolsets.blueprint.BlueprintTools'
G = '/Game/Blueprints/BP_DialogueTrigger.BP_DialogueTrigger:EventGraph'
def post(tool, args):
    r = m._post({'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {
        'toolset_name': TS, 'tool_name': tool, 'arguments': args}}})
    return json.loads(r['result']['content'][0]['text'])['returnValue']
nodes = post('find_nodes', {'graph': {'refPath': G}, 'title': ''})
refs = [n['refPath'] for n in nodes]
infos = []
for i in range(0, len(refs), 20):
    infos.extend(post('get_node_infos', {'nodes': [{'refPath': r} for r in refs[i:i+20]]}))
for info in infos:
    ref = info['node']['refPath'].split('.')[-1]
    tid = info.get('type_id') or ''
    if 'CreateWidget' not in tid and 'DoOnce' not in tid:
        continue
    print('\n==', ref, '|', tid)
    for p in info.get('input_pins', []):
        conns = [c['node']['refPath'].split('.')[-1] for c in (p.get('connected_pins') or [])]
        print('   IN [%d] %-14s %-30s %-14s <- %s' % (p['pin_id']['index_id'], p.get('name'), p.get('type_id'), (p.get('value') or '')[:14], conns))

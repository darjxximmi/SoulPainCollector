import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
TS = 'editor_toolset.toolsets.blueprint.BlueprintTools'
graph = {'refPath': '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox:BuildLetters'}

def post(tool, args):
    r = m._post({'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {
        'toolset_name': TS, 'tool_name': tool, 'arguments': args}}})
    txt = r['result']['content'][0]['text']
    return json.loads(txt)['returnValue']

entries = post('find_nodes', {'graph': graph, 'title': '', 'entry_points_only': True})

seen = {}
def short(ref):
    return ref.split(':')[-1].split('.')[-1]

def walk(ref):
    if ref in seen:
        return
    info = post('get_node_infos', {'nodes': [{'refPath': ref}]})[0]
    seen[ref] = info
    for p in info.get('output_pins', []):
        if p.get('type_id') != 'Exec':
            continue
        for c in p.get('connected_pins') or []:
            walk(c['node']['refPath'])

for e in entries:
    walk(e['refPath'])

print('nodes', len(seen))
print('--- exec wiring ---')
for ref, info in seen.items():
    out = []
    for p in info.get('output_pins', []):
        if p.get('type_id') != 'Exec':
            continue
        dests = ['%s/%s' % (short(c['node']['refPath']), c.get('pin_id', {}).get('index_id', '?'))
                 for c in (p.get('connected_pins') or [])]
        out.append('%s(%d)->%s' % (p.get('name'), p.get('pin_id', {}).get('index_id', -1), ','.join(dests) or 'NONE'))
    print('%-42s %-28s %s' % (short(ref), (info.get('type_id') or '')[:28], ' | '.join(out)))

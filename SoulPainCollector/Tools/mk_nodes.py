import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
TS = 'editor_toolset.toolsets.blueprint.BlueprintTools'
G = {'refPath': '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox:BuildLetters'}
def post(tool, args):
    r = m._post({'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {
        'toolset_name': TS, 'tool_name': tool, 'arguments': args}}})
    return r['result']['content'][0]['text']
made = {}
for tid, pos in [('Utilities|FlowControl|WhileLoop', (900, 300)),
                 ('|GetLoopIdx', (600, 300)),
                 ('|SetLoopIdx', (700, 300)),
                 ('Math|Integer|int+int', (600, 500))]:
    out = post('create_node', {'graph': G, 'type_id': tid, 'pos': {'x': pos[0], 'y': pos[1]}})
    print(tid, out)

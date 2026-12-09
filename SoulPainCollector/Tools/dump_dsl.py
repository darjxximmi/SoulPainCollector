import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
TS = 'editor_toolset.toolsets.blueprint.BlueprintTools'


def post(tool, args):
    r = m._post({'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {
        'toolset_name': TS, 'tool_name': tool, 'arguments': args}}})
    return json.loads(r['result']['content'][0]['text'])['returnValue']


BP = '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox'
graphs = ['EventGraph', 'BuildLetters', 'TypeNext', 'Show', 'FinishLine',
          'AutoNext', 'OnClicked', 'Reveal']
for g in sys.argv[1:] or graphs:
    try:
        txt = post('read_graph_dsl', {'graph': {'refPath': BP + ':' + g}})
    except Exception as e:
        print('##', g, 'ERR', e)
        continue
    print('\n\n########', g)
    print(txt)

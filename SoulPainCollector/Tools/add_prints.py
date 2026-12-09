import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
TS = 'editor_toolset.toolsets.blueprint.BlueprintTools'
G = '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox:BuildLetters'
def N(s): return {'refPath': G + '.' + s}
def post(tool, args):
    r = m._post({'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {
        'toolset_name': TS, 'tool_name': tool, 'arguments': args}}})
    return r['result']['content'][0]['text']
def pin(d, i, n): return {'direction': d, 'index_id': i, 'node': N(n)}

mk = json.loads(post('create_node', {'graph': {'refPath': G}, 'type_id': 'Development|PrintString',
                                     'pos': {'x': 1500, 'y': 700}}))['returnValue']['refPath'].split('.')[-1]
print('done node', mk)
for ref, text in [('K2Node_CallFunction_1', 'BL'), (mk, 'BLDONE')]:
    info = json.loads(post('get_node_infos', {'nodes': [{'refPath': N(ref)}]}))[0]
    idx = [p['pin_id']['index_id'] for p in info['input_pins'] if p.get('name') == 'InString'][0]
    ex = [p['pin_id']['index_id'] for p in info['input_pins'] if p.get('name') == 'execute'][0]
    print(ref, 'set', post('set_pin_value', {'pin': pin('EGPD_Input', idx, ref), 'value': text}))
    if text == 'BL':
        post('break_pins', {'output_pin': pin('EGPD_Output', 0, 'K2Node_FunctionEntry_0'),
                            'input_pin': pin('EGPD_Input', 0, 'K2Node_CallFunction_22')})
        post('connect_pins', {'output_pin': pin('EGPD_Output', 0, 'K2Node_FunctionEntry_0'),
                              'input_pin': pin('EGPD_Input', ex, ref)})
        post('connect_pins', {'output_pin': pin('EGPD_Output', 0, ref),
                              'input_pin': pin('EGPD_Input', 0, 'K2Node_CallFunction_22')})
    else:
        post('connect_pins', {'output_pin': pin('EGPD_Output', 3, 'K2Node_MacroInstance_27'),
                              'input_pin': pin('EGPD_Input', ex, ref)})
print('compile', post('compile_blueprint', {'blueprint': {'refPath': '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox'}}))
print('save', m.call('editor_toolset.toolsets.asset.AssetTools', 'save_assets', {'asset_paths': ['/Game/UI/Dialogue/Widgets/WBP_DialogueBox']}))

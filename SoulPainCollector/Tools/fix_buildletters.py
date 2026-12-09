import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
TS = 'editor_toolset.toolsets.blueprint.BlueprintTools'
G = '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox:BuildLetters'

def N(short):
    return {'refPath': G + '.' + short}

def post(tool, args):
    r = m._post({'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {
        'toolset_name': TS, 'tool_name': tool, 'arguments': args}}})
    return r['result']['content'][0]['text']

fe = json.loads(post('create_node', {'graph': {'refPath': G}, 'type_id': 'Utilities|Array|ForEachLoop',
                                     'pos': {'x': 900, 'y': 0}}))['returnValue']['refPath'].split('.')[-1]
print('foreach node', fe)

def cp(out_node, out_idx, in_node, in_idx, tag):
    print('connect', tag, '->', post('connect_pins', {
        'output_pin': {'direction': 'EGPD_Output', 'index_id': out_idx, 'node': N(out_node)},
        'input_pin': {'direction': 'EGPD_Input', 'index_id': in_idx, 'node': N(in_node)}}))

def bp(out_node, out_idx, in_node, in_idx, tag):
    print('break', tag, '->', post('break_pins', {
        'output_pin': {'direction': 'EGPD_Output', 'index_id': out_idx, 'node': N(out_node)},
        'input_pin': {'direction': 'EGPD_Input', 'index_id': in_idx, 'node': N(in_node)}}))

bp('K2Node_VariableSet_30', 0, 'K2Node_SwitchString_2', 0, 'SetCurCh->switch exec')
bp('K2Node_VariableGet_46', 0, 'K2Node_SwitchString_2', 1, 'CurCh->switch selection')
bp('K2Node_CallFunction_24', 0, 'K2Node_MacroInstance_4', 0, 'addword->forloop')

cp('K2Node_CallFunction_24', 0, fe, 0, 'addword->foreach')
cp(fe, 0, 'K2Node_SwitchString_2', 0, 'foreach body->switch')
cp(fe, 1, 'K2Node_SwitchString_2', 1, 'char->switch selection')
cp('K2Node_CallFunction_23', 0, fe, 1, 'charArray->foreach array')

for n in ['K2Node_MacroInstance_4', 'K2Node_IfThenElse_0', 'K2Node_PromotableOperator_3',
          'K2Node_GetArrayItem_3', 'K2Node_VariableSet_30', 'K2Node_VariableGet_46',
          'K2Node_CallArrayFunction_9']:
    print('delete', n, '->', post('delete_node', {'node': N(n)}))

print('compile', post('compile_blueprint', {'blueprint': {'refPath': '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox'}}))

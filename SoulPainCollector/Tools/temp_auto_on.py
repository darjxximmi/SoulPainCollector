import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
TS = 'editor_toolset.toolsets.blueprint.BlueprintTools'
G = '/Game/Blueprints/BP_DialogueTrigger.BP_DialogueTrigger:EventGraph'
N = '/Game/Blueprints/BP_DialogueTrigger.BP_DialogueTrigger:EventGraph.K2Node_CreateWidget_0'
def post(tool, args):
    r = m._post({'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {
        'toolset_name': TS, 'tool_name': tool, 'arguments': args}}})
    return r['result']['content'][0]['text']
pin_out = {'direction': 'EGPD_Output', 'index_id': 0, 'node': {'refPath': '/Game/Blueprints/BP_DialogueTrigger.BP_DialogueTrigger:EventGraph.K2Node_VariableGet_1'}}
pin_in = {'direction': 'EGPD_Input', 'index_id': 4, 'node': {'refPath': N}}
print('break', post('break_pins', {'output_pin': pin_out, 'input_pin': pin_in}))
print('set', post('set_pin_value', {'pin': pin_in, 'value': 'true'}))
print('compile', post('compile_blueprint', {'blueprint': {'refPath': '/Game/Blueprints/BP_DialogueTrigger.BP_DialogueTrigger'}}))

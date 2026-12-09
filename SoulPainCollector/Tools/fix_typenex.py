import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
TS = 'editor_toolset.toolsets.blueprint.BlueprintTools'
EV = '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox:EventGraph'
def E(s): return {'refPath': EV + '.' + s}
def post(tool, args):
    r = m._post({'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {
        'toolset_name': TS, 'tool_name': tool, 'arguments': args}}})
    return r['result']['content'][0]['text']
def p(d, i, n): return {'direction': d, 'index_id': i, 'node': n}

# TypeNext: set the timer BEFORE incrementing RevealIndex so the delay math
# reads Letters[RevealIndex] while the index is still valid.
print('b1', post('break_pins', {'output_pin': p('EGPD_Output', 0, E('K2Node_CallFunction_26')),
                                'input_pin': p('EGPD_Input', 0, E('K2Node_MacroInstance_1'))}))
print('b2', post('break_pins', {'output_pin': p('EGPD_Output', 0, E('K2Node_MacroInstance_1')),
                                'input_pin': p('EGPD_Input', 0, E('K2Node_CallFunction_32'))}))
print('c1', post('connect_pins', {'output_pin': p('EGPD_Output', 0, E('K2Node_CallFunction_26')),
                                  'input_pin': p('EGPD_Input', 0, E('K2Node_CallFunction_32'))}))
print('c2', post('connect_pins', {'output_pin': p('EGPD_Output', 0, E('K2Node_VariableSet_7')),
                                  'input_pin': p('EGPD_Input', 0, E('K2Node_MacroInstance_1'))}))

# FinishLine: restore the AutoHold-driven delay (undo the 2.0s test literal).
FL = '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox:FinishLine'
def F(s): return {'refPath': FL + '.' + s}
print('r1', post('connect_pins', {'output_pin': p('EGPD_Output', 0, F('K2Node_VariableGet_3')),
                                  'input_pin': p('EGPD_Input', 2, F('K2Node_CallFunction_2'))}))

# Trigger: restore bAuto variable instead of the forced true literal.
TR = '/Game/Blueprints/BP_DialogueTrigger.BP_DialogueTrigger:EventGraph'
def T(s): return {'refPath': TR + '.' + s}
print('r2', post('connect_pins', {'output_pin': p('EGPD_Output', 0, T('K2Node_VariableGet_1')),
                                  'input_pin': p('EGPD_Input', 4, T('K2Node_CreateWidget_0'))}))
print('compile bp', post('compile_blueprint', {'blueprint': {'refPath': '/Game/UI/Dialogue/Widgets/WBP_DialogueBox.WBP_DialogueBox'}}))
print('compile trg', post('compile_blueprint', {'blueprint': {'refPath': '/Game/Blueprints/BP_DialogueTrigger.BP_DialogueTrigger'}}))
print('save', m.call('editor_toolset.toolsets.asset.AssetTools', 'save_assets',
                     {'asset_paths': ['/Game/UI/Dialogue/Widgets/WBP_DialogueBox', '/Game/Blueprints/BP_DialogueTrigger']}))

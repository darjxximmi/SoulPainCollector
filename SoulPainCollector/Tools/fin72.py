import json,sys
sys.path.insert(0,'Tools')
import mcp_call as m
B='editor_toolset.toolsets.blueprint.BlueprintTools'
A='editor_toolset.toolsets.asset.AssetTools'
D='/Game/Prototype/Blueprints/Greel'
DIR=D+'/BP_WaveDirector_Greel.BP_WaveDirector_Greel'
GATE=D+'/BP_ZoneGate.BP_ZoneGate'
h={'refPath':DIR+':HandleZoneCleared'}
def pins_of(ref):
    d=json.loads(m.call(B,'get_node_infos',{'nodes':[{'refPath':ref}]}))['returnValue'][0]
    out={}
    for p in d.get('input_pins',[])+d.get('output_pins',[]):
        out.setdefault(p['name'],p['pin_id'])
    return out
def connect(a,an,b,bn):
    pa,pb=pins_of(a),pins_of(b)
    print('connect',an,'->',bn,m.call(B,'connect_pins',{'output_pin':pa[an],'input_pin':pb[bn]})[:60])
m.init()
cast=json.loads(m.call(B,'find_nodes',{'graph':h,'title':'Cast'}))['returnValue'][0]['refPath']
openrefs=[x['refPath'] for x in json.loads(m.call(B,'find_nodes',{'graph':h,'title':'Open'}))['returnValue']]
print([r.split('.')[-1] for r in openrefs], list(pins_of(cast)))
connect(cast,'AsBP Zone Gate',openrefs[0],'self')
print('compile',m.call(B,'compile_blueprint',{'blueprint':{'refPath':DIR}})[:300])
print(json.loads(m.call(B,'read_graph_dsl',{'graph':h}))['returnValue'])
print(m.call(A,'save_assets',{'asset_paths':[DIR,GATE]})[:80])

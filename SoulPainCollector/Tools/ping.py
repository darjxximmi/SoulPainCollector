import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
print('level', m.call('editor_toolset.toolsets.scene.SceneTools','get_current_level',{}))

import sys, json
sys.path.insert(0, 'Tools')
import mcp_call as m
m.init()
r = m._post({'method': 'tools/call', 'params': {'name': 'list_toolsets', 'arguments': {}}})
txt = '\n'.join(c['text'] for c in r['result']['content'] if c.get('type') == 'text')
names = [l[2:].split(':')[0] for l in txt.splitlines() if l.startswith('- ')]
for n in names:
    try:
        d = json.loads(m._post({'method': 'tools/call', 'params': {'name': 'describe_toolset', 'arguments': {'toolset_name': n}}})['result']['content'][0]['text'])
    except Exception:
        continue
    for t in d.get('tools', []):
        tn = t['name'].lower()
        if 'python' in tn or 'console' in tn or 'exec' in tn or 'script' in tn:
            print(n, '->', t['name'])

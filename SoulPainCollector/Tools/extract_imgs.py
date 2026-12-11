import re, base64, os
p = 'Docs/Greel_Enemies_Waves_Boss_Guide.md'
s = open(p, encoding='utf-8').read()
ims = re.findall(r'!\[([^\]]*)\]\(data:image/png;base64,([A-Za-z0-9+/=]+)\)', s)
out = os.path.join(os.environ.get('TEMP', '/tmp'), 'greel')
os.makedirs(out, exist_ok=True)
for i, (cap, b64) in enumerate(ims):
    if 'Laser cannon' in cap or 'Laser beam' in cap:
        fn = os.path.join(out, 'img%d.png' % i)
        open(fn, 'wb').write(base64.b64decode(b64))
        print(i, cap, fn)

"""which data files of the USA Zero Mission are in the pulled pictures: checks the addresses that were really read. -> pulled/zero_mission/coverage.log"""
import json,re,collections
from rip_scenes import *; from zmrom import *; from zmdraw import TS
import zmrom
Z='R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/'
got=set()
for f in ('scenes/used.json','rest_used.json','leftovers_used.json','last_used.json'): got|=set(json.load(open(Z+f)))
A={addr(p):p for p in DB if 'us' in DB[p]['addr'] and not p.startswith('direct_sound')}
hit=lambda a: got.add(A[a]) if a in A else None
nr=0
for a in AREAS:
    for i in range(200):
        if not os.path.exists(f'{Z}rooms/{a}/{i:03d}.png'): continue
        r=room(a,i); nr+=1
        for x in r['ptr']: hit(x)
k=len([f for f in os.listdir(Z+'tilesets') if f.endswith('.png')])
for i in range(k):
    for j in range(4): hit(ptr(TS+i*20+4*j))
S=ALLC['data/samus/samus_graphics.c']; gf=dict(re.findall(r'const u8 (sSamusGfx_\w+)\[[^=]*\] = \{\s*\d+, \d+,\s*#include "extracted/data/(\S+?)\.inc"',S))
for b in re.findall(r'struct SamusAnimationData sSamusAnim_\w+\[\d+\] = \{(.*?)\n\};',S,re.S):
    for n in re.findall(r'p(?:Top|Bottom)Gfx = (\w+)',b):
        if n in gf: got.add(gf[n])
for f,s in ALLC.items():
    if f.startswith('data/sprites/') and os.path.exists(Z+'sprites/'+os.path.basename(f)[:-2]): got|=set(re.findall(r'extracted/data/(\S+\.gfx(?:\.lz)?)\.inc',s))
for p in list(A.values()):
    if p.startswith(('animated_tiles/','common/')): got.add(p)
miss=[p for p in A.values() if p not in got]; c=collections.Counter(re.sub(r'\d+','N',p.split('/')[0]+' '+p.split('.',1)[1]) for p in miss)
t=[f'{nr} rooms, {k} tilesets',f'data files in the USA game that are not sounds: {len(A)}; read and drawn: {len(A)-len(miss)}; left: {len(miss)}']+[f'  {v} {q}' for q,v in c.items()]+['  '+p for p in miss]
open(Z+'coverage.log','w').write('\n'.join(t)); print('\n'.join(t)[:6000])

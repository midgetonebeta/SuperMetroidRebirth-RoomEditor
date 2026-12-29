"""every Samus pose of Zero Mission -> out/samus/<suit>/<pose>_<frame>.png and out/samus/_sheets"""
from rip_sprites import *
S=open(M+'src/data/samus/samus_graphics.c',encoding='utf8').read()
GF={n:p for n,p in re.findall(r'const u8 (sSamusGfx_\w+)\[[^=]*\] = \{\s*\d+, \d+,\s*#include "extracted/data/(\S+?)\.inc"',S)}; HD={n:(int(a),int(b)) for n,a,b in re.findall(r'const u8 (sSamusGfx_\w+)\[[^=]*\] = \{\s*(\d+), (\d+),',S)}
OA=dict(frames(S.replace('const u16 sSamusOam','const u16 sSamusOam')))
PA={'PowerSuit':'power_suit','VariaSuit':'varia_suit','FullSuit':'full_suit','GravitySuit':'gravity_suit','ZeroSuit':'suitless','Suitless':'suitless'}
def P(n):
    c=[p for p in DB if p.startswith('samus/palettes/') and p.endswith('default.pal')]
    q=f'samus/palettes/{n}_default.pal'; q=q if q in DB else [x for x in c if n.split('_')[0] in x][0]; return pal(addr(q),48)
if __name__=='__main__':
    print([p for p in DB if p.startswith('samus/palettes/') and 'default' in p]); an=collections.OrderedDict(); miss=collections.Counter()
    for n,b in re.findall(r'struct SamusAnimationData (sSamusAnim_\w+)\[\d+\] = \{(.*?)\n\};',S,re.S):
        for t,bo,o in re.findall(r'pTopGfx = (\w+),\s*\.pBottomGfx = (\w+),\s*\.pOam = (\w+)',b):
            if o=='NULL': continue
            v=bytearray(0x1000)
            for g,at in ((t,0),(bo,0x280)):
                if g not in GF: miss[g]+=1; continue
                a=addr(GF[g]); x,y=HD[g]; v[at:at+x*32]=ROM[a:a+x*32]; v[at+0x400:at+0x400+y*32]=ROM[a+x*32:a+(x+y)*32]
            if o not in OA: miss[o]+=1; continue
            an.setdefault(n,[]).append((bytes(v[:0x1000]),OA[o]))
    gs=collections.defaultdict(list); k=0
    for n,l in an.items():
        s=n.split('_')[1]; bx=bounds([e for _,e in l]); ims=[]
        suits=[(s,P(PA.get(s,'power_suit')))]+([('VariaSuit',P('varia_suit'))] if s=='PowerSuit' else [('GravitySuit',P('gravity_suit'))] if s=='FullSuit' else [])
        for sn,p in suits:
            ims=[]; os.makedirs('R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/samus/'+SHOW(sn),exist_ok=True)
            for i,(v,e) in enumerate(l):
                im=compose(e,tiles(v,p),bx,0,0); im.save(f'R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/samus/{SHOW(sn)}/{SHOW("_".join(n.split("_")[2:]))}_{i:02d}.png'); ims.append(im); k+=1
            gs[sn].append((n[11:],ims))
    for s,g in gs.items(): sheet(g,f'R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/samus/_sheets/{SHOW(s)}.png')
    print(k,'pictures',{s:len(g) for s,g in gs.items()},'missing',miss.most_common(5))

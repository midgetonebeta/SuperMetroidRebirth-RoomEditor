"""Samus' glow effects (speed booster, shinespark, screw attack), the five test rooms and unused layers"""
from rip_rest import *; from zmdraw import TSet; import zmdraw
from PIL import Image
S=ALLC['data/samus/samus_graphics.c']; used=set()
gf={n:(p,int(a),int(b)) for n,a,b,p in re.findall(r'const u8 (sSamusEffectGfx_\w+)\[[^=]*\] = \{\s*(\d+), (\d+),\s*#include "extracted/data/(\S+?)\.inc"',S)}; OA=dict(FR['data/samus/samus_graphics.c'])
for suit in ('power_suit_default','power_suit_speedboost','varia_suit_speedboost','full_suit_default','full_suit_speedboost','gravity_suit_speedboost'):
    f=f'samus/palettes/{suit}.pal'; P=C(ROM[addr(f):addr(f)+size(f)]); P=(P+P)[:32] if len(P)<32 else P; gr=[]; k=0
    for n,b in re.findall(r'struct SamusEffectAnimationData (sSamusEffectAnim_\w+)\[\d+\] = \{(.*?)\n\};',S,re.S):
        l=[]; ims=[]
        for g,o in re.findall(r'pGraphics = (\w+),\s*\.pOam = (\w+)',b):
            if g not in gf or o not in OA: continue
            v=bytearray(0x1000); p,a,c=gf[g]; d=ROM[addr(p):]
            v[0x840:0x840+a*32]=d[:a*32]; v[0xC40:0xC40+c*32]=d[a*32:(a+c)*32]; used.add(p); l.append((bytes(v),OA[o]))
        if not l: continue
        bx=bounds([e for _,e in l]); os.makedirs(f'{Z}effects/samus_glow/{suit}',exist_ok=True)
        for i,(v,e) in enumerate(l):
            im=compose(e,tiles(v,P),bx,0,0); im.save(f'{Z}effects/samus_glow/{suit}/{SHOW(n[17:])}_{i:02d}.png'); ims.append(im); k+=1
        gr.append((n[17:],ims))
    sheet(gr,f'{Z}effects/_sheets/samus_glow_{suit}.png',700); print(suit,k)
t=TSet(0); os.makedirs(Z+'rooms_test',exist_ok=True)
for i in range(5):
    o=None
    for l in ('bg2','bg1'):
        p=f'rooms/test/test_{i}_{l}.rle'; w,h,g=rle(addr(p)); used.add(p)
        if o is None: o=Image.new('RGBA',(w*16,h*16),(0,0,0,255))
        for y in range(h):
            for x in range(w): b=t.block(g[y][x]); o.paste(b,(x*16,y*16),b) if (x*16<o.width and y*16<o.height) else None
    p=f'rooms/test/test_{i}_clipdata.rle'; rle(addr(p)); used.add(p); o.convert('RGB').save(f'{Z}rooms_test/{i:03d}.png'); print(i,o.size)
# layers no room switches on, drawn with the blocks of the room whose number they carry
for a,i,l in (('tourian',10,0),('chozodia',11,2),('chozodia',16,2),('chozodia',18,2),('chozodia',26,0),('chozodia',36,0),('chozodia',58,0)):
    p=next(x for x in DB if x.startswith(f'rooms/{a}/{a}_{i}_bg{l}')); w,h,g=rle(addr(p)); q=TSet(room(a,i)['tileset']); o=Image.new('RGBA',(w*16,h*16)); [o.paste(q.block(g[y][x]),(x*16,y*16)) for y in range(h) for x in range(w)]
    os.makedirs(Z+'unused_layers',exist_ok=True); o.save(f'{Z}unused_layers/{a}_{i}_bg{l}.png'); used.add(p); print(a,i,l,o.size,o.getbbox())
json.dump(sorted(used|{'close_up/eyes.tt'}),open(Z+'last_used.json','w'))

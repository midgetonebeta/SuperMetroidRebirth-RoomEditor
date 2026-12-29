"""Fusion: block sheets of all tilesets (glow as gif), letters, every packed picture not used elsewhere, raw menu art, colour lists, recorded instruments
-> pulled/fusion/tilesets, leftovers, palettes, instruments"""
import mfrom,os,sys,shutil,struct,pickle,wave,bisect
from mfrom import *
import zmdraw
from zmdraw import TSet
from rip_sprites import tiles
from PIL import Image
import numpy as np
from concurrent.futures import ProcessPoolExecutor
Z='R:/GameDev/SuperMetroidRebirth/pulled/fusion/'; u=zmrom.u32; N=len(ROM); PTR=sorted({v-0x8000000 for v in struct.unpack('<%dI'%(N//4),ROM) if 0x82f0000<=v<0x8000000+N})
_B=pickle.load(open('fz.pkl','rb'))[0]; _S={ptr(TS+20*k+4*j) for k in range(98) for j in range(4)}
for _n,_c in zip(mfrom.AR,mfrom.CNT):
    for _i in range(_c):
        try: _S|=set(room(_n,_i)['ptr'])
        except IndexError: break
PTR=sorted(x for x in _S|set(_B) if x>0)      # where a known piece of data starts
def tset(k):
    if not 0<ptr(TS+k*20)<N: return None
    try: t=TSet(k)
    except Exception as e: return f'tileset {k}: BAD {e}'
    j=bisect.bisect_right(PTR,t.tm+16); n=min(1023,max(8,(PTR[j]-t.tm-2)//8)); ap=ROM[TS+k*20+17]
    def dr():
        o=Image.new('RGBA',(512,(n+31)//32*16)); [o.paste(t.block(i),(i%32*16,i//32*16)) for i in range(1,n)]; return o
    dr().save(f'{Z}tilesets/tileset_{k:02d}.png'); g=0
    if ap:
        e=0x3E3764+8*ap; ty,sp,c=ROM[e],ROM[e+1],ROM[e+2]; p=ptr(e+4); fr=[]
        for r in range(max(1,c)): t.pal[0xF0:0x100]=pal(p+32*r,16); t.cache={}; fr.append(dr())
        if ty==2: fr+=fr[-2:0:-1]
        if len({f.tobytes() for f in fr})>1:
            bg=[Image.new('RGBA',f.size,(24,24,36,255)) for f in fr]; [a.alpha_composite(f) for a,f in zip(bg,fr)]; bg[0].save(f'{Z}tilesets/tileset_{k:02d}_glow.gif',save_all=True,append_images=bg[1:],duration=max(30,sp*17),loop=0); g=len(fr)
    return f'tileset {k}: {n} blocks'+(f', glow {g} steps' if g else '')
def tsheet(b,p,path,W=32,row=None):
    n=len(b)//32
    if row is None:
        h=np.bincount(np.frombuffer(b[:n*32],np.uint8)&15,minlength=16)[1:]; best=-1; row=0
        for r in range(len(p)//16):
            q=[p[r*16+i+1] for i in range(15) if h[i]]; s=len(set(q))
            if s>best: best=s; row=r
    t=tiles(b,p); o=Image.new('RGBA',(W*8,(n+W-1)//W*8)); [o.paste(t(i,row),(i%W*8,i//W*8)) for i in range(n)]
    if o.getbbox(): os.makedirs(os.path.dirname(path),exist_ok=True); o.save(path); return 1
    return 0
PP=[(0x588000,0x58b000,0x5822f0),(0x578000,0x582000,0x57bec4),(0x56c000,0x577fff,0x5657a8),(0x5e4000,0x5eac00,0x5f5254),(0x654000,0x659000,0x6591e4),(0x662000,0x663000,0x663820),(0x739000,0x73c000,0x73c4e4),(0x75e000,0x760000,0x749a80),(0x794000,0x79a000,0x74a758)]
if __name__=='__main__':
    for d in ('tilesets','leftovers','palettes','instruments'): shutil.rmtree(Z+d,ignore_errors=True); os.makedirs(Z+d)
    with ProcessPoolExecutor(4) as p: L=[x for x in p.map(tset,range(98)) if x]
    _,left,_=pickle.load(open('fcover.pkl','rb')); k=0
    for a,q in ((0x576904,0x576804),(0x577024,0x576844),(0x578750,0x576884)): left=[x for x in left if x!=a]; tsheet(zmrom.lz(a),pal(q,16),f'{Z}leftovers/packed_{a:06x}.png',32,0)
    for a in left: q=[c for lo,hi,c in PP if lo<=a<hi][0]; k+=tsheet(zmrom.lz(a),pal(q,128),f'{Z}leftovers/packed_{a:06x}.png')
    G=[(i*17,)*3 for i in range(16)]
    for a,n,q,nm in ((0x58b524,0x2180,pal(0x58b464,16),'menu_pictures'),(0x58eb78,0x1e00,pal(0x592b74,128),'title_effects'),(0x747900,0x1d00,pal(0x7478a0,48),'boot_letters'),(0x74aa00,0x4180,G,'credits_letters')): tsheet(ROM[a:a+n],q,f'{Z}leftovers/{nm}.png')
    for i in range(6): tsheet(ROM[0x682fac+0x8000*i:0x682fac+0x8000*(i+1)],G,f'{Z}leftovers/letters_{i+1}.png',64,0)
    # colour lists: everything the code or a table loads as colours
    calls=pickle.load(open('fcode.pkl','rb')); C={}
    for x in calls:
        if x[2]=='dma' and x[3] and x[4] and 0x8000000<x[3]<0x8800000 and 0x5000000<=x[4]<0x5000400: C[x[3]-0x8000000]=min(256,max(16,(x[5]&0xffff)*(2 if x[5]>>26&1 else 1)))
    for i in range(98): 
        if 0<ptr(TS+20*i+4)<N: C[ptr(TS+20*i+4)]=224
    for i in range(191):
        g,p=ptr(0x79A5D8+4*i),ptr(0x79A8D4+4*i)
        if p>0: C[p]=16*max(1,min(8,(p-g+0x7ff)//0x800 if 0<p-g<=0x8000 else 1))
    for i in range(33): C[ptr(0x3E3764+8*i+4)]=16*max(1,ROM[0x3E3764+8*i+2])
    for a in (0x28dd7c,0x28dd9c,0x28ddbc,0x28dddc,0x2b4344,0x2b43c4,*range(0x749d58,0x74a758,0x200)): C[a]=16 if a<0x700000 else 224
    for a in range(0x28ddfc,0x28f91c,32): C.setdefault(a,16)
    for a,n in C.items():
        n=n//16*16
        if a+2*n>N: continue
        q=pal(a,n); o=Image.new('RGB',(16,n//16)); o.putdata(q); o.resize((256,n),0).save(f'{Z}palettes/{a:06x}.png')
    # recorded sounds
    w=0; seen=set()
    for i in range(0,N//4):
        a=u(i*4)-0x8000000
        if not 0xA9000<=a<0x28b000 or a%4 or a in seen: continue
        ty,f,lp,n=u(a),u(a+4)//1024,u(a+8),u(a+12)
        if ty in(0,0x40000000) and 1000<f<80000 and 16<n<0x40000 and lp<=n and a+16+n<=0x28b000:
            seen.add(a); q=wave.open(f'{Z}instruments/{a:06x}.wav','wb'); q.setparams((1,1,f,0,'NONE','')); q.writeframes(bytes((b+128)&255 for b in ROM[a+16:a+16+n])); q.close(); w+=1
    L.append(f'packed leftovers {k} of {len(left)}, colour lists {len(C)}, instruments {w}, bytes {sum(u(a+12)+16 for a in seen)}'); open(Z+'leftovers.log','w').write('\n'.join(L)); print(L[-1]); print([x for x in L if 'BAD' in x][:5],sum('glow' in x for x in L),'glow',len(L)-1,'tilesets')

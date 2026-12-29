"""Fusion screens: for every tile map in the ROM finds the pictures and colours that fit it (tiles must join up smoothly).
-> pulled/fusion/screens/<map address>.png + screens.log"""
import mfrom,pickle,os,shutil,struct,sys
from mfrom import ROM
import zmrom,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
from rip_fusion_scenes import maplike
OUT='R:/GameDev/SuperMetroidRebirth/pulled/fusion/screens/'
B,refs=pickle.load(open('fz.pkl','rb')); calls=pickle.load(open('fcode.pkl','rb')); lz=zmrom.lz; CH={}
def tiles(a,big=False):
    if (a,big) not in CH:
        d=np.frombuffer(lz(a),np.uint8); 
        if big: d=d[:len(d)//64*64].reshape(-1,8,8)
        else: d=d[:len(d)//32*32]; d=np.stack([d&15,d>>4],1).reshape(-1,8,8)
        CH[a,big]=d
    return CH[a,big]
def pal(a,n=256):
    v=np.frombuffer(ROM[a:a+2*n],'<u2').astype(int); p=np.stack([(v>>k&31)*255//31 for k in(0,5,10)],1); q=np.zeros((256,3),int); q[:len(p)]=p; return q
def build(m,t,off=0):
    """map (h,w) of u16, tiles -> colour number picture, -1 where empty; off = first tile number of this block"""
    h,w=m.shape; i=(m&0x3FF).astype(int)-off; ok=(i>=0)&(i<len(t)); T=t[np.where(ok,i,0)].astype(int)       # h,w,8,8
    fx=(m&0x400)>0; fy=(m&0x800)>0; T=np.where(fx[...,None,None],T[...,::-1],T); T=np.where(fy[...,None,None],T[...,::-1,:],T)
    r=(m>>12).astype(int)[...,None,None]*16; T=np.where((T>0)&ok[...,None,None],T+r,-1); return T.transpose(0,2,1,3).reshape(h*8,w*8),ok
def cost(I,P):
    """difference over tile borders / difference of random neighbours: low = fits"""
    c=np.where(I[...,None]>=0,P[np.maximum(I,0)],0); d=np.abs(c[7:-1:8]-c[8::8]).sum(2); e=np.abs(c[:,7:-1:8]-c[:,8::8]).sum(2)
    f=np.abs(c-np.roll(c,(37,53),(0,1))).sum(2); b=(I[7:-1:8]>=0)|(I[8::8]>=0); g=(I[:,7:-1:8]>=0)|(I[:,8::8]>=0)
    n=b.sum()+g.sum(); return 9 if n<300 else ((d[b].sum()+e[g].sum())/n+3)/(f[(I>=0)].mean()+3) if (I>=0).any() else 9
def shapes(b):
    m=np.frombuffer(b,'<u2'); 
    if len(m)<=1024: return [('256x%d'%(len(m)//32*8),m.reshape(-1,32))]
    s=m.reshape(-1,32,32); r=[('tall',np.concatenate(s,0))]
    if len(s)==2: r.append(('wide',np.concatenate(s,1)))
    if len(s)==4: r.append(('quad',np.concatenate([np.concatenate(s[:2],1),np.concatenate(s[2:],1)],0)))
    return r
# colours loaded into the background half, by function
FP={}; FM={}
PALS=set()
for x in calls:
    if x[2]=='dma' and x[3] and x[4] and 0x5000000<=x[4]<0x5000200 and 0x8000000<x[3]<0x8800000: FP.setdefault(x[0],[]).append((x[3]-0x8000000,(x[4]-0x5000000)//2,min(256,(x[5]&0xFFFF)*(2 if x[5]>>26&1 else 1)))); PALS.add(x[3]-0x8000000)
    if x[2] in(19376,19380) and x[3]: FM.setdefault(x[3]-0x8000000,set()).add(x[0])
def palettes(a,g):
    r=[]
    for f in FM.get(a,()): 
        if f in FP:
            p=np.zeros((256,3),int)
            for s,o,n in FP[f]: q=pal(s,n); p[o:o+n]=q[:min(n,256-o)]
            r.append((f'fn {f:x}',p))
    # colours that lie next to the picture or the map
    for e in sorted(PALS,key=lambda s:min(abs(s-a),abs(s-g)))[:6]: r.append((f'pal {e:x}',pal(e)))
    for z in (a,g):
        e=(z+B[z][1]+3)//4*4; r.append((f'after {z:x}',pal(e))); r.append((f'before {z:x}',pal(z-0x200)))
    return r
def one(a):
    b=lz(a); S=shapes(b); best=(99,); G=[g for g in GFX if abs(g-a)<0x50000]; R=[]
    for nm,m in S:
        hi=np.unique(m&0x3FF); 
        for g in G:
            t=tiles(g); n=len(t)
            for off in {0,*[o for o in (128,256,512,640) if hi.max()>=o]}:
                c=((hi>=off)&(hi<off+n)).mean()
                if c<.5: continue
                I,ok=build(m,t,off); w=(I>=0).mean()
                if w<.02: continue
                for pn,P in palettes(a,g)[:3]: R.append((cost(I,P)+(1-c)*.5,nm,g,off,pn))
    if not R: return a,None
    R.sort(key=lambda r:r[0]); k=R[0]; m=dict(S)[k[1]]; I,_=build(m,tiles(k[2]),k[3]); ps=palettes(a,k[2])
    ps=[(cost(I,P),i,pn,P) for i,(pn,P) in enumerate(ps)]; fn=[p for p in ps if p[2].startswith('fn')]; q=min(fn or ps,key=lambda x:x[0]); P=q[3]
    c=np.where(I[...,None]>=0,P[np.maximum(I,0)],0).astype(np.uint8); A=((I>=0)*255).astype(np.uint8); Image.fromarray(np.dstack([c,A]),'RGBA').save(f'{OUT}{a:06x}.png')
    alt=[r for r in R if r[2]!=k[2]][:1]
    return a,(round(float(k[0]),3),k[1],hex(k[2]),k[3],q[2],round(float(alt[0][0]),3) if alt else None)
ROOMMAPS=set()
for n,c in zip(mfrom.AR,mfrom.CNT):
    for i in range(c):
        try: ROOMMAPS|={q+4 for q in mfrom.room(n,i)['ptr']}
        except Exception: break
MAPS=[a for a in sorted(B) if maplike(lz(a)) and a not in ROOMMAPS and a!=0x598898]; GFX=[a for a in B if B[a][0]>=0x800 and a not in MAPS and a not in ROOMMAPS]
if __name__=='__main__':
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT); print(len(MAPS),'maps',len(GFX),'pictures')
    with ProcessPoolExecutor(5) as p: R=list(p.map(one,MAPS))
    open(OUT+'../screens.log','w').write('\n'.join(f'{a:06x} {r}' for a,r in R)); pickle.dump(R,open('fmaps.pkl','wb')); print(sum(r is None for _,r in R),'without picture'); u={int(r[2],16) for _,r in R if r}; print('picture blocks used',len(u)); print('left',[(hex(g),hex(B[g][0])) for g in GFX if g not in u][:200])

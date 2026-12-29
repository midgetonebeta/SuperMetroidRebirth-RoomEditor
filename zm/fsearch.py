import sys; from rip_fusion_screens import *
from concurrent.futures import ProcessPoolExecutor
def info(m):
    x=np.frombuffer(lz(m),'<u2'); t=x&0x3FF; return f'{m:x} tiles {np.unique(t)[:3]}..{t.max()} rows {sorted(set((x>>12).tolist()))}'
def gs(a):          # gfx search: (map, palette addr)
    m,pa=a; r=[]; b=lz(m)
    for g_ in B:
        if B[g_][0]<0x1000 or abs(g_-m)>0x60000: continue
        d=lz(g_)
        for off in (0,0x800,0x1000,0x1800,0x2000,0x4000,0x5000,0x6000):
            v=bytearray(0x10000); v[off:off+len(d)]=d; im=pic(v,ROM[pa:pa+512],b,0); f=(np.asarray(im)[...,3]>0).mean()
            if f>.03: r.append((rough(im)-f,round(rough(im),2),round(f,2),hex(g_),hex(off)))
    return hex(m),sorted(r)[:5]
def ps(a):          # palette search
    n,lo,hi=a; gf,_,ms=SC[n]; v,_=load(gf,[]); r=[]; bs=[lz(m) for m in ms]
    for p in range(lo,hi,0x20): r.append((round(sum(min(rough(pic(v,ROM[p:p+512],b,c)) for c in ((0,) if k==0 else (2,))) for k,b in enumerate(bs)),2),hex(p)))
    return n,sorted(r)[:4]
if __name__=='__main__':
    for m in (0x75de04,0x75e414,0x75e6fc,0x75e100,0x677914,0x677c90,0x73cfac,0x73d380,0x73d5ec,0x753e80,0x658be0,0x6593e4,0x5f65d8,0x5f5454,0x662804,0x598190,0x598d2c,0x5995c8,0x5999ec,0x58abe4): print(info(m))
    with ProcessPoolExecutor(5) as p:
        A=p.map(ps,[(f'ending_picture_{i}',0x749600,0x74ae00) for i in range(1,6)]); C=p.map(gs,[(0x73cfac,0x7476a0),(0x73d380,0x73db84),(0x73d5ec,0x73db84),(0x658be0,0x6591e4),(0x6593e4,0x6599a4),(0x5f65d8,0x5f4ed4-0x80),(0x5f5454,0x5f5054),(0x662804,0x663820-0x180),(0x598190,0x598818),(0x598d2c,0x598b2c),(0x5995c8,0x598b2c),(0x5999ec,0x598b2c),(0x58abe4,0x5823d0)])
        for x in A: print(x)
        for x in C: print(x)

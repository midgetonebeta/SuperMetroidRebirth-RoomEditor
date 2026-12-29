"""Made from rip_layers.py for Fusion. Zero Mission layers the first pass left out: far backgrounds, front layers (water, haze), moving tiles.
py -3.12 rip_layers.py -> pulled/fusion/backgrounds, front_layers, moving_tiles, rooms_full and layers.log"""
import mfrom
from mfrom import *
from zmdraw import *
TS=mfrom.TS; AREAS=mfrom.AR; room=mfrom.room
CT_=dict(zip(mfrom.AR,mfrom.CNT)); area=lambda n:(0,CT_[n])
import os,collections
from concurrent.futures import ProcessPoolExecutor
OUT='R:/GameDev/SuperMetroidRebirth/pulled/fusion/'
ENT=[(ROM[0x3C8D58+8*k],ROM[0x3C8D59+8*k],ROM[0x3C8D5A+8*k] if k else 0,ptr(0x3C8D5C+8*k)) for k in range(71)]; SETS=0x3C8F90
def seq(t,n): return list(range(n))+list(range(n-2,0,-1)) if t==2 else list(range(n))
class T2(TSet):
    """tileset with the moving tiles in place; f = step of the animation"""
    def __init__(s,n,f=0):
        super().__init__(n); v=bytearray(s.v); st=ROM[TS+n*20+16]; s.anim=st
        s.back=pal(s.p,1)[0]
        for k in range(16):
            t,fps,c,p=ENT[ROM[SETS+st*48+3*k]]; q=seq(t,c) if c else [0]; a=p+q[f%len(q)]*128
            v[0x4000+k*128:0x4080+k*128]=ROM[a:a+128]
            if k>=12: v[0xFF60-(15-k)*128:0xFFE0-(15-k)*128]=ROM[a:a+128]
        s.v=bytes(v)
def screen(t,m,size,base):
    """text background: m = u16 list, size 0..3 as in BGxCNT"""
    W,H=(64 if size&1 else 32),(64 if size&2 else 32); im=Image.new('RGBA',(W*8,H*8)); c={}
    for i,x in enumerate(m[:W*H]):
        s,q=divmod(i,1024); sx,sy=(s%2,s//2) if size&1 else (0,s)
        if x not in c: c[x]=t.ch(x,base)
        im.paste(c[x],((sx*32+q%32)*8,(sy*32+q//32)*8))
    return im
def lzmap(p):
    d=lz(p+4); return ROM[p],struct.unpack('<%dH'%(len(d)//2),d)
def moving(t,m,base=0x8000):
    """does this map use a tile that moves?"""
    if not t.anim: return False
    on={k for k in range(16) if ENT[ROM[SETS+t.anim*48+3*k]][2]}; r=set()
    for k in on:
        r|={(0x4000+k*128+32*j-base)//32 for j in range(4)}
        if k>=12: r|={(0xFF60-(15-k)*128+32*j-base)//32 for j in range(4)}
    return any((x&0x3FF) in r for x in m)
def steps(n):
    st=ROM[TS+n*20+16]; e=[ENT[ROM[SETS+st*48+3*k]] for k in range(16)]; c=[len(seq(x[0],x[2])) for x in e if x[2]]; ms=[x[1] for x in e if x[2]]
    return (max(c),max(20,round(1000*min(ms)/60))) if c else (1,100)
def gif(ims,path,ms):
    p=[]
    for im in ims:
        a=im.getchannel('A'); q=im.convert('RGB').quantize(255); q.paste(255,mask=a.point(lambda v:255 if v<128 else 0)); p.append(q)
    p[0].save(path,save_all=True,append_images=p[1:],duration=ms,loop=0,transparency=255,disposal=2)
def mk(p): os.makedirs(os.path.dirname(p),exist_ok=True); return p
def far(a):
    """one far background or front layer"""
    ts,p,kind,name=a; n,ms=steps(ts); t=T2(ts); size,m=lzmap(p); im=screen(t,m,size,0x8000)
    if not im.getbbox(): return None
    im.save(mk(OUT+f'{kind}/{name}.png')); g=0
    if moving(t,m) and n>1: gif([screen(T2(ts,f),m,size,0x8000) for f in range(n)],OUT+f'{kind}/{name}.gif',ms); g=1
    return f'{kind} {name} {im.size} {"moves" if g else ""}'
def full(a):
    n,i=a; r=room(n,i); t=T2(r['tileset']); W,H,cl=rle(r['ptr'][3]); S=(W*16,H*16); L=Image.new('RGBA',S); Q=Image.new('RGBA',S); old=Image.new('RGBA',S)
    for k in (2,1,0):
        if r['props'][k]&0x10:
            w,h,g=rle(r['ptr'][k])
            for y in range(min(h,H)):
                for x in range(min(w,W)):
                    m=g[y][x]; b=t.block(m)
                    if k==0 and moving(t,[u16((TM(m-0x400) if m>=0x400 else t.tm+2+m*8)+2*q) for q in range(4)] if m else [],0x4000): Q.paste(b,(x*16,y*16),b)     # liquid, rain: half see-through in rooms_full, left out of rooms/
                    else: L.paste(b,(x*16,y*16),b)
    o=Image.new('RGBA',S,(0,0,0,255)); o.alpha_composite(L); o.convert('RGB').save(OUT+f'rooms/{n}/{i:03d}.png'); out=Image.new('RGBA',S,(0,0,0,255))
    s,m=lzmap(r['ptr'][4]); f=screen(t,m,s,0x8000); bot=r['props'][3]==0x46; y0=(S[1]-32-f.height) if bot else 32
    for y in range(y0 if bot else 32-f.height,S[1],f.height):
        for x in range(32-f.width,S[0],f.width): out.paste(f,(x,y),f)
    out.alpha_composite(L); Q.putalpha(Q.getchannel('A').point(lambda v:v*5//8)); out.alpha_composite(Q); fy=ROM[r['e']+56]
    if r['props'][0]&0x40 and r['props'][0]!=0x45:
        s,m=lzmap(r['ptr'][0]); f=screen(t,m,s,0x8000)
        if len({c[:3] for _,c in f.getcolors(9999) or [] if c[3]})<2: out.convert('RGB').save(mk(OUT+f'rooms_full/{n}/{i:03d}.png')); return 1      # one plain colour = heat or darkness mask, left out
        f.putalpha(f.getchannel('A').point(lambda v:v//2)); bb=f.getbbox()
        y=fy*16-bb[1] if fy<H else S[1]-32-bb[3]; F=Image.new('RGBA',S); f=f.crop((0,bb[1],f.width,bb[3])); y+=bb[1]
        for x in range(32,S[0],f.width): F.paste(f,(x,max(0,y)))
        out.alpha_composite(F)
    out.convert('RGB').save(mk(OUT+f'rooms_full/{n}/{i:03d}.png')); return 1
def blocks(ts):
    """16x16 blocks that move, as a strip of frames and a gif"""
    n,ms=steps(ts)
    if n<2: return []
    T=[T2(ts,f) for f in range(n)]; t=T[0]; r=[]; cnt=ROM[t.tm] if 0 else 0
    end=min([x for x in STARTS if x>t.tm]+[t.tm+0x2002]); 
    for m in range(1,min(1023,(end-t.tm-2)//8)):
        e=[u16(t.tm+2+m*8+2*k) for k in range(4)]
        if any((x&0x3FF)<64 and moving(t,[x],0x4000) for x in e):
            im=[q.block(m) for q in T]
            if len({i.tobytes() for i in im})<2: continue
            s=Image.new('RGBA',(16*n,16)); [s.paste(i,(16*k,0)) for k,i in enumerate(im)]
            s.save(mk(OUT+f'moving_tiles/tileset_{ts:02d}/block_{m:03d}.png')); r.append(im)
    if r:
        C=16; F=[]
        for f in range(n):
            o=Image.new('RGBA',(C*18,(len(r)+C-1)//C*18)); [o.paste(q[f],(k%C*18,k//C*18)) for k,q in enumerate(r)]; F.append(o)
        gif(F,OUT+f'moving_tiles/tileset_{ts:02d}.gif',ms)
    return [f'moving_tiles tileset_{ts:02d} {len(r)} blocks {n} frames {ms} ms']
from rip_fusion_leftovers import PTR as STARTS
def full2(a):
    try: return full(a)
    except Exception as e: return f'BAD {a} {type(e).__name__} {e}'
def far2(a):
    try: return far(a)
    except Exception as e: return f'BAD {a} {type(e).__name__} {e}'
if __name__=='__main__':
    import sys; part=sys.argv[1]
    J=[];F={};U=set()
    for n in AREAS:
        for i in range(CT_[n]):
            try: r=room(n,i)
            except IndexError: break
            ts=r['tileset']
            if ts>=98 or not all(0<p<len(ROM) for p in r['ptr']): continue
            U.add(ts); F.setdefault((ts,r['ptr'][4],'backgrounds'),f'{n}_{i:03d}')
            if r['props'][0]&0x40: F.setdefault((ts,r['ptr'][0],'front_layers'),f'{n}_{i:03d}')
            J.append((n,i))
    with ProcessPoolExecutor(3) as p:
        if part=='far': R=list(p.map(far2,[(a,b,c,d) for (a,b,c),d in F.items()],chunksize=4)); R=[x or 'empty' for x in R]
        elif part=='blocks': R=sum(p.map(blocks,range(98)),[])
        else: R=list(p.map(full2,J,chunksize=8))
    bad=[x for x in R if str(x).startswith('BAD')]; open(OUT+f'layers_{part}.log','w').write('\n'.join(map(str,R))); print(part,len(R),'bad',len(bad)); print('\n'.join(bad[:6]))

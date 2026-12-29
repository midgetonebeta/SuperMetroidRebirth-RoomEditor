"""Zero Mission layers the first pass left out: far backgrounds, front layers (water, haze), moving tiles.
py -3.12 rip_layers.py -> pulled/zero_mission/backgrounds, front_layers, moving_tiles, rooms_full and layers.log"""
from zmdraw import *
import os,collections
from concurrent.futures import ProcessPoolExecutor
OUT='R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/'
TG=addr('animated_tiles/tiles.gfx') if 'animated_tiles/tiles.gfx' in DB else None
def anim():
    a=[x-4 for x in find32(TG) if u32(x-4)==0][0]; ent=[]
    while 0<=ptr(a+8*len(ent)+4)<len(ROM) and TG<=ptr(a+8*len(ent)+4)<TG+0x10000 and ROM[a+8*len(ent)]<8: e=a+8*len(ent); ent.append((ROM[e],ROM[e+1],ROM[e+2],ptr(e+4)))
    return ent,a+8*len(ent)
ENT,SETS=anim()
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
        s,m=lzmap(r['ptr'][0]); f=screen(t,m,s,0x8000); f.putalpha(f.getchannel('A').point(lambda v:v//2)); bb=f.getbbox()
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
STARTS=sorted(int(e['addr']['us'],16) for e in DB.values() if 'us' in e['addr'])
if __name__=='__main__':
    J=[];seen={};F={};U=set()
    for n in AREAS:
        for i in range(area(n)[1]):
            r=room(n,i); ts=r['tileset']; U.add(ts); F.setdefault((ts,r['ptr'][4],'backgrounds'),f'{n}_{i:03d}')
            if r['props'][0]&0x40: F.setdefault((ts,r['ptr'][0],'front_layers'),f'{n}_{i:03d}')
            J.append((n,i))
    with ProcessPoolExecutor(4) as p:
        A=[x for x in p.map(far,[(a,b,c,d) for (a,b,c),d in F.items()],chunksize=4) if x]; B=sum(p.map(blocks,sorted(U)),[]); C=sum(p.map(full,J,chunksize=8))
    a=addr('animated_tiles/tanks.gfx'); t=TSet(1); tk=0
    for m in range(1664//8):            # energy tank, missiles... in the wall: 4 frames each
        e=[u16(CT+m*8+2*k) for k in range(4)]; ty=((e[0]&0x3FF)-65)//4
        if 0<=ty<4 and all(65+4*ty<=(x&0x3FF)<69+4*ty for x in e):
            ims=[]
            for f in range(4):
                v=bytearray(t.v); v[0x4820+ty*128:0x48A0+ty*128]=ROM[a+ty*512+f*128:a+ty*512+f*128+128]; t.v=bytes(v); t.cache={}; ims.append(t.block(0x400+m))
            o=Image.new('RGBA',(64,16)); [o.paste(q,(16*k,0)) for k,q in enumerate(ims)]; o.save(mk(OUT+f'moving_tiles/tanks/tank_{ty}_{m:03d}.png')); gif(ims,OUT+f'moving_tiles/tanks/tank_{ty}_{m:03d}.gif',67); tk+=1
    B.append(f'tanks {tk}')
    open(OUT+'layers.log','w').write('\n'.join(A+B)); print(len(A),'layers',sum('moves' in x for x in A),'move;',B,C,'rooms')

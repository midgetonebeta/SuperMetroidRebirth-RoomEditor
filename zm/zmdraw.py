from zmrom import *
from PIL import Image
CG=addr('common/common_tiles.gfx'); CP=addr('common/common_tiles.pal')
def pal(a,n): return [tuple(((u16(a+2*i)>>s&31)*255+15)//31 for s in(0,5,10)) for i in range(n)]
class TSet:
    def __init__(s,n):
        e=TS+n*20; s.gfx,s.p,s.bg,s.tm=[ptr(e+4*k) for k in range(4)]
        v=bytearray(0x10000); g=lz(s.gfx); v[0x5800:0x5800+len(g)]=g; v[0x4800:0x5800]=ROM[CG:CG+0x1000]
        b=lz(s.bg); o=0xFDE0-len(b); v[o:o+len(b)]=b; s.v=bytes(v)
        c=pal(CP,48); q=pal(s.p,14*16); s.pal=(c+q[16:])[:256]; s.pal+= [(0,0,0)]*(256-len(s.pal))
        s.cache={}
    def ch(s,t,base):
        a=base+(t&0x3FF)*32; im=Image.new('RGBA',(8,8)); px=im.load(); P=(t>>12)*16
        for y in range(8):
            for x in range(8):
                b=s.v[a+y*4+x//2] if a+y*4+x//2<65536 else 0; c=b>>4 if x&1 else b&15
                if c: px[7-x if t&0x400 else x,7-y if t&0x800 else y]=s.pal[P+c]+(255,)
        return im
    def block(s,m):
        """16x16 picture of a metatile"""
        if m not in s.cache:
            im=Image.new('RGBA',(16,16))
            if m:
                a=(TM(m-0x400) if m>=0x400 else s.tm+2+m*8)
                for k in range(4): im.paste(s.ch(u16(a+2*k),0x4000),(k%2*8,k//2*8))
            s.cache[m]=im
        return s.cache[m]
CT=addr('common/common_tilemap.tt'); TM=lambda m:CT+m*8
def draw(n,i):
    r=room(n,i); t=TSet(r['tileset']); W,H,cl=rle(r['ptr'][3]); out=Image.new('RGBA',(W*16,H*16),(0,0,0,255)); L={}
    for k in (2,1,0):
        if r['props'][k]&0x10:
            w,h,g=rle(r['ptr'][k]); L[k]=g
            for y in range(min(h,H)):
                for x in range(min(w,W)):
                    b=t.block(g[y][x]); out.paste(b,(x*16,y*16),b)
    return r,t,out,cl,L
if __name__=='__main__':
    import sys
    ims=[draw(a,int(b))[2] for a,b in (x.split(':') for x in sys.argv[2:])]
    o=Image.new('RGB',(sum(i.width for i in ims)+20*len(ims),max(i.height for i in ims)),(90,0,90)); x=0
    for i in ims: o.paste(i.convert('RGB'),(x,0)); x+=i.width+20
    o.save(sys.argv[1]); print(o.size)

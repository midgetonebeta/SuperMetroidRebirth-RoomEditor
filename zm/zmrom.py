"""Reads rooms out of Antonio's own Zero Mission (USA) ROM. Tables found by searching, formats from the metroidret/mzm notes."""
import struct,json,re
ROM=open('R:/GameDev/SuperMetroidRebirth/game/Metroid - Zero Mission (USA).gba','rb').read()
M='R:/GameDev/SuperMetroidRebirth/zm/mzm/'
DB={e['path']:e for e in json.load(open(M+'database.json'))}
addr=lambda p:int(DB[p]['addr']['us'],16)
u16=lambda a:struct.unpack_from('<H',ROM,a)[0]
u32=lambda a:struct.unpack_from('<I',ROM,a)[0]
ptr=lambda a:u32(a)-0x8000000
def lz(a):
    assert ROM[a]==0x10,hex(a); n=u32(a)>>8; a+=4; o=bytearray()
    while len(o)<n:
        f=ROM[a]; a+=1
        for b in range(7,-1,-1):
            if len(o)>=n: break
            if f>>b&1:
                v=ROM[a]<<8|ROM[a+1]; a+=2; d=(v&0xFFF)+1
                for _ in range((v>>12)+3): o.append(o[-d])
            else: o.append(ROM[a]); a+=1
    return bytes(o[:n])
def rle(a):
    w,h=ROM[a],ROM[a+1]; a+=2; o=bytearray(0x3000)
    for ps in (0,1):
        d=ps; big=ROM[a]!=1; a+=1
        while True:
            v=ROM[a]; a+=1
            if big: v=v<<8|ROM[a]; a+=1
            if not v: break
            hi=0x8000 if big else 0x80
            if v&hi:
                v&=hi-1; o[d:d+2*v:2]=bytes([ROM[a]])*v; d+=2*v; a+=1
            else: o[d:d+2*v:2]=ROM[a:a+v]; d+=2*v; a+=v
    g=struct.unpack('<%dH'%(w*h),o[:2*w*h]); return w,h,[list(g[y*w:y*w+w]) for y in range(h)]
def find32(v):
    p=struct.pack('<I',v+0x8000000); i=ROM.find(p); r=[]
    while i>=0:
        if i%4==0: r.append(i)
        i=ROM.find(p,i+1)
    return r
AREAS=['brinstar','kraid','norfair','ridley','tourian','crateria','chozodia']
def area(n):
    """address of room 0's entry and number of rooms"""
    p='rooms/%s/%s_%d_clipdata.gfx'; a=[x for x in find32(addr(p%(n,n,0)))][0]-20
    c=0
    while p%(n,n,c) in DB and ptr(a+c*60+20)==addr(p%(n,n,c)): c+=1
    return a,c
def room(n,i):
    e=area(n)[0]+i*60; r=dict(tileset=ROM[e],props=list(ROM[e+1:e+5]),e=e,effect=ROM[e+55],mapx=ROM[e+53],mapy=ROM[e+54],scroll=ROM[e+28],trans=ROM[e+29])
    r['ptr']=[ptr(e+8+4*k) for k in range(5)]
    s=ptr(e+32); r['sprites']=[]
    while ROM[s]!=255: r['sprites'].append((ROM[s+1],ROM[s],ROM[s+2])); s+=3
    r['spriteset']=ROM[e+36]; return r
TS=[x for x in find32(addr('rooms/test/tileset_0.tm')) if ptr(x-12)==addr('rooms/test/tileset_0_tiles.gfx.lz')][0]-12
if __name__=='__main__':
    print(hex(TS))
    for n in AREAS: print(n,[hex(x) if k==0 else x for k,x in enumerate(area(n))])

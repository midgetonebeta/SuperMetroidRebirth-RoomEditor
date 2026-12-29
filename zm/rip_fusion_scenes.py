"""Fusion's menus, story scenes, endings: follows the loads found by fcode.py and draws what stands in video memory.
-> pulled/fusion/scenes/<function>_<map>.png, scenes.log"""
import mfrom,pickle,os,shutil,struct,re
from mfrom import ROM
import zmrom
from PIL import Image
OUT='R:/GameDev/SuperMetroidRebirth/pulled/fusion/scenes/'
B,refs=pickle.load(open('fz.pkl','rb')); calls=pickle.load(open('fcode.pkl','rb')); lz=zmrom.lz
def colours(p): return [tuple(((v>>k&31)*255+15)//31 for k in(0,5,10)) for v in struct.unpack('<%dH'%(len(p)//2),p)]
def maplike(b):
    """tile map or picture?"""
    if len(b) not in (0x500,0x600,0x800,0x1000,0x2000): return False
    m=struct.unpack('<%dH'%(len(b)//2),b); st=sum(1 for x,y in zip(m,m[1:]) if (y&0xFFF)-(x&0xFFF) in(0,1,-1)); return st>len(m)*.45 and len({x>>12 for x in m})<=12
class St:
    def __init__(s): s.v=bytearray(0x18000); s.p=bytearray(0x400); s.w=bytearray(0x40000)
def mapimg(v,p,m,char,tall=False,big=False):
    P=colours(bytes(p[:0x200])); n=len(m)//2; ch={}; two=n>1024; im=Image.new('RGBA',(512 if two and not tall else 256,8*((n+31)//32) if (tall or not two) else 256*((n+2047)//2048))); bad=0
    for i in range(n):
        x=m[2*i]|m[2*i+1]<<8
        if x not in ch:
            q=Image.new('RGBA',(8,8)); px=q.load(); a=char*0x4000+(x&0x3FF)*(64 if big else 32)
            for y in range(8):
                for X in range(8):
                    o=a+(y*8+X if big else y*4+X//2)
                    if o>=0x10000: continue
                    z=v[o]; c=z if big else (z>>4 if X&1 else z&15)
                    if c: px[7-X if x&0x400 else X,7-y if x&0x800 else y]=P[c if big else (x>>12)*16+c]+(255,)
            ch[x]=q
        s,k=divmod(i,1024)
        cx,cy=(k%32+32*(s&1),k//32+32*(s>>1)) if two and not tall else (i%32,i//32)
        im.paste(ch[x],(cx*8,cy*8))
    return im
def score(v,m,char,big=False):
    """how many of the used tiles hold something at this place, how many are cut off"""
    t={(m[2*i]|m[2*i+1]<<8)&0x3FF for i in range(len(m)//2)}; w=64 if big else 32
    return sum(1 for x in t if char*0x4000+x*w+w<=0x10000 and any(v[char*0x4000+x*w:char*0x4000+x*w+w]))/max(1,len(t))
import numpy as np
def rough(im):
    """edges at the 8-pixel tile borders compared with the edges inside the tiles: about 1 = the tiles fit together, 2 and more = scrambled"""
    a=np.asarray(im.convert('RGBA')).astype(int); on=a[...,3]>0; a=a[...,:3]; r=[]
    for ax in (0,1):
        d=np.abs(np.diff(a,axis=ax)).sum(2); m=(on[1:]&on[:-1]) if ax==0 else (on[:,1:]&on[:,:-1]); k=np.arange(d.shape[ax])%8==7
        e,i=(d[k][m[k]],d[~k][m[~k]]) if ax==0 else (d[:,k][m[:,k]],d[:,~k][m[:,~k]])
        r.append((e.mean()+4)/(i.mean()+4) if len(e)>50 and len(i)>50 else 9)
    return sum(r)/2
LOG=[]; left=[]; used=set(); snaps=[]
def main():
    st=St(); cur=None; pend={}; dirty=False; seen=set(); obj=[]
    def flush():
        nonlocal pend,obj
        for o,(src,m) in sorted(pend.items()):
            if src==0x598898: continue        # text window, same in every scene
            cand=[]
            for big in (False,True):
                for c in range(4):
                    f=score(st.v,m,c,big)
                    if f>.4: j=mapimg(st.v,st.p,m,c,False,big); cand.append((rough(j)/(.3+f)+(.25 if big else 0),c,big,j))
            if not cand: LOG.append(f'{cur:05x}_{src:06x}: no tiles for it'); left.append(src); continue
            q,c,big,im=min(cand,key=lambda x:x[0]); q=rough(im)
            if len(m)>0x800:          # wide or tall? take the one whose rows fit together better
                t=mapimg(st.v,st.p,m,c,True,big); 
                def jump(i,box,ax):
                    a=i.convert('RGB').crop(box[0]).tobytes(); b=i.convert('RGB').crop(box[1]).tobytes(); return sum(abs(x-y) for x,y in zip(a,b))/max(1,len(a))
                if jump(im,((255,0,256,256),(256,0,257,256)),0)>jump(t,((0,255,256,256),(0,256,256,257)),1): im=t
            k=len(im.convert('RGB').getcolors(99999) or [0]*9)
            b=im.tobytes()
            if k<2 or not im.getbbox() or b in seen: continue
            if q>1.7: left.append(src)
            seen.add(b); im.save(f'{OUT}{cur:05x}_{src:06x}.png'); LOG.append(f'{cur:05x}_{src:06x} at {o:x} char {c} {"8bpp " if big else ""}rough {q:.2f} {im.size} colours {k}')
        pend={}
        if obj: snaps.append((cur,bytes(st.v[0x10000:]),bytes(st.p[0x200:]),obj)); obj=[]
    G=[]
    for x in calls:
        if x[0]!=cur:
            if cur is not None: flush()
            cur=x[0]; G=[]
        if x[2]=='dma':
            s,d,t=x[3:6]
            if not s or not d or t is None: continue
            n=(t&0xFFFF or 0x10000)*(4 if t>>26&1 else 2); fill=t>>24&1; kind='dma'
        elif x[2] in(19376,19380): s,d,n,kind=x[3],x[4],0,'lz'
        else: continue
        if not s or d is None: continue
        if 0x8000000<=s<0x8800000:
            a=s-0x8000000
            if kind=='lz':
                if a not in B: continue
                b=lz(a); used.add(a)
            else: b=ROM[a:a+n]*(1 if not fill else 1)
            if kind=='dma' and fill: b=b[:4]*(n//4)
            if not (kind=='dma' and fill): used.add(a)
        elif 0x2000000<=s<0x2040000 and kind=='dma': b=bytes(st.w[s-0x2000000:s-0x2000000+n]); a=0
        else: continue
        if 0x2000000<=d<0x2040000: st.w[d-0x2000000:d-0x2000000+len(b)]=b; st.w=st.w[:0x40000]; continue
        if 0x5000000<=d<0x5000400: o=d-0x5000000; st.p[o:o+len(b)]=b; st.p=st.p[:0x400]; continue
        if not 0x6000000<=d<0x6018000: continue
        o=d-0x6000000
        if o<0x10000 and any(p<o+len(b) and o<p+len(q[1]) for p,q in pend.items()): flush()
        st.v[o:o+len(b)]=b; st.v=st.v[:0x18000]
        if o>=0x10000: obj.append(a)
        elif maplike(b) and o%0x800==0: pend[o]=(a,b)
        else: G.append((o,len(b)))
    flush()
if __name__=='__main__':
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT); main(); open(OUT+'../scenes.log','w').write('\n'.join(LOG)); pickle.dump((snaps,sorted(used),left),open('fscenes.pkl','wb')); print(len(LOG),'pictures',len(snaps),'object steps',len(used&set(B)),'of',len(B),'blocks; scrambled',len(left))

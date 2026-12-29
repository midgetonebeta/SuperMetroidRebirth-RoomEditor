"""For the room editor: py -3.12 rip_editor_layers.py zero_mission|fusion
rooms_clear/  the rooms with see-through openings (rooms/ has them black)
rooms_bg.json which far background each room has in the game, and if it hangs at the bottom (skies)
background_parts/<background>/  each rock, pillar, crystal of a background as a piece of its own
back_decor/<area>/  the decoration that stands behind the walls of the rooms, cut apart the same way"""
import sys,os,json,shutil,hashlib
G=sys.argv[1]
if G=='fusion': import rip_fusion_layers as R
else: import rip_layers as R
from PIL import Image
import numpy as np
from concurrent.futures import ProcessPoolExecutor
OUT=R.OUT; ROM=R.ROM
def mk(p): os.makedirs(os.path.dirname(p),exist_ok=True); return p
def parts(im,wrap,c,lo,hi):
    """cuts a clear picture into the things in it; c = pixels that still count as touching"""
    W,H=im.size; a=np.array(im)
    if wrap: a=np.tile(a,(2,2,1))
    h,w=a.shape[0]//c,a.shape[1]//c; m=(a[:h*c,:w*c,3].reshape(h,c,w,c).max((1,3))>0); seen=np.zeros_like(m); o={}
    for y0,x0 in zip(*np.nonzero(m)):
        if seen[y0,x0]: continue
        q=[(y0,x0)]; seen[y0,x0]=1; l=[]
        while q:
            y,x=q.pop(); l.append((y,x))
            for v in (y-1,y,y+1):
                for u in (x-1,x,x+1):
                    if 0<=v<h and 0<=u<w and m[v,u] and not seen[v,u]: seen[v,u]=1; q.append((v,u))
        l=np.array(l); (t,s),(b,r)=l.min(0),l.max(0)+1
        if wrap and (t==0 or s==0 or b==h or r==w): continue          # cut off at the edge, its whole twin is further in
        k=np.zeros((b-t,r-s),bool); k[l[:,0]-t,l[:,1]-s]=1; p=a[t*c:b*c,s*c:r*c].copy(); p[~k.repeat(c,0).repeat(c,1)]=0
        i=Image.fromarray(p); i=i.crop(i.getbbox())
        if not(lo<=max(i.size) and max(i.size)<=hi and (np.array(i)[...,3]>0).sum()>=lo*lo//3): continue
        o.setdefault(hashlib.md5(i.tobytes()+bytes(str(i.size),'ascii')).hexdigest(),i)
    return o
def one(a):
    n,i=a
    try:
        r=R.room(n,i); t=R.T2(r['tileset']); W,H,_=R.rle(r['ptr'][3]); L=Image.new('RGBA',(W*16,H*16)); back=None
        for k in (2,1,0):
            if r['props'][k]&0x10:
                w,h,g=R.rle(r['ptr'][k])
                for y in range(min(h,H)):
                    for x in range(min(w,W)):
                        m=g[y][x]; b=t.block(m)
                        if k==0 and R.moving(t,[R.u16((R.TM(m-0x400) if m>=0x400 else t.tm+2+m*8)+2*q) for q in range(4)] if m else [],0x4000): continue
                        L.paste(b,(x*16,y*16),b)
            if k==2:
                back=L.copy(); q=np.array(back)
                for y in range(0,H*16,16):               # plain one-colour filler blocks are no decoration
                    for x in range(0,W*16,16):
                        z=q[y:y+16,x:x+16]
                        if (z==z[0,0]).all(): z[:]=0
                back=Image.fromarray(q)
        L.save(mk(OUT+f'rooms_clear/{n}/{i:03d}.png')); d=parts(back,False,8,16,320) if back.getbbox() else {}
        return (f'{n}/{i:03d}',(r['tileset'],r['ptr'][4]),r['props'][3]==0x46,n,d)
    except Exception as e: return f'BAD {n} {i} {type(e).__name__} {e}'
def bg(f):
    im=Image.open(OUT+'backgrounds/'+f).convert('RGBA'); a=np.array(im); q=a[...,:3].reshape(-1,3)[a[...,3].reshape(-1)>0]; v,c=np.unique(q,axis=0,return_counts=True); z=v[c.argmax()]
    if z.max()<=40: a[(a[...,:3]==z).all(-1)]=0; im=Image.fromarray(a)          # the dark between the rocks is a colour of its own: make it clear
    return f[:-4],parts(im,True,4,16,250)
if __name__=='__main__':
    J=[]
    for n in R.AREAS:
        for i in range(R.area(n)[1]):
            try: r=R.room(n,i)
            except IndexError: break
            if G=='fusion' and (r['tileset']>=98 or not all(0<p<len(ROM) for p in r['ptr'])): continue
            J.append((n,i))
    for d in ('rooms_clear','background_parts','back_decor'): shutil.rmtree(OUT+d,ignore_errors=True)    # this script's own folders
    with ProcessPoolExecutor(4) as p:
        A=p.map(one,J,chunksize=8); B=p.map(bg,sorted(x for x in os.listdir(OUT+'backgrounds') if x.endswith('.png'))); A,B=list(A),list(B)
    bad=[x for x in A if isinstance(x,str)]; first={}; M={}; seen={}; cnt={}; nb=0
    for x in A:
        if isinstance(x,str): continue
        k,key,bot,n,d=x; nm=k.replace('/','_')
        if key not in first: first[key]=nm if os.path.exists(OUT+f'backgrounds/{nm}.png') else None
        if first[key]: M[k]={'asset':f'{G}/backgrounds/{first[key]}','sky':bot}
        for h,i in d.items():
            if h in seen: continue
            seen[h]=1; cnt[n]=cnt.get(n,0)+1; i.save(mk(OUT+f'back_decor/{n}/{cnt[n]:03d}_{k[-3:]}r.png'))
    for f,d in B:
        for j,i in enumerate(sorted(d.values(),key=lambda i:-i.width*i.height)): i.save(mk(OUT+f'background_parts/{f}/{j+1:03d}p.png')); nb+=1
    json.dump(M,open(OUT+'rooms_bg.json','w')); print(G,len(J),'rooms bad',len(bad),bad[:3],'with background',len(M),'skies',sum(v['sky'] for v in M.values()),'| parts',nb,'of',sum(1 for _,d in B if d),'backgrounds | decor',cnt)

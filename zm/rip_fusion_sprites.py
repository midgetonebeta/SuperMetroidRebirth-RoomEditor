"""Fusion's enemies, bosses and objects: each graphics block with the animations stored behind it (list from fanims.py) -> pulled/fusion/sprites/<id>/"""
import mfrom,pickle,os,shutil,struct,bisect
from mfrom import *
from rip_sprites import tiles,compose,bounds,sheet
from rip_fusion_sprites_lib import oam
from concurrent.futures import ProcessPoolExecutor
u=zmrom.u32; GT,PT,N=0x79A5D8,0x79A8D4,191; Z='R:/GameDev/SuperMetroidRebirth/pulled/fusion/sprites/'; A=pickle.load(open('fanims.pkl','rb'))
B={}
for i in range(N):
    g,p=ptr(GT+4*i),ptr(PT+4*i)
    if g>0: B.setdefault(g,(p,[]))[1].append(i+16)
K=sorted(B); END={g:(K[j+1] if j+1<len(K) else 0x3bf000) for j,g in enumerate(K)}
own={g:[(a,n) for a,n in A if g<=a<END[g]] for g in K}; size={g:(B[g][0]-g if 0<B[g][0]-g<=0x8000 else 0x800) for g in K}; SHARE={}
for j,g in enumerate(K):
    if not own[g]:
        c=[h for h in K if own[h] and size[h]>=size[g] and abs(K.index(h)-j)<=7]
        if c: SHARE[g]=min(c,key=lambda h:(abs(size[h]-size[g]),abs(K.index(h)-j)))
def one(g):
    p,ids=B[g]; name='%03d'%ids[0]; G=ROM[g:g+size[g]]; rows=max(1,(len(G)+0x7ff)//0x800)
    v=bytearray(0x8000); v[0x800:0x4000]=ROM[0x3e419c:0x3e799c]; v[0x4000:0x4000+len(G)]=G[:0x4000]; Pl=[(0,0,0)]*32+pal(0x3e40dc,96)+pal(p,16*min(rows,8)); Pl+=[Pl[-16+k] for k in range(16)]*8; t=tiles(bytes(v),Pl[:256]); gr=[]; f=0
    for a,n in own[g] or own.get(SHARE.get(g),[]):
        l=[oam(u(a+8*k)-0x8000000) for k in range(n)]; bx=bounds(l)
        if bx[2]-bx[0]>400 or bx[3]-bx[1]>300: continue
        c={}; ims=[]
        for k,e in enumerate(l):
            q=u(a+8*k)
            if q not in c: c[q]=compose(e,t,bx,0,0)
            ims.append(c[q])
        if not any(i.getbbox() for i in ims): continue
        os.makedirs(Z+name,exist_ok=True); [im.save(f'{Z}{name}/{a:x}_{k:02d}.png') for k,im in enumerate(ims)]; f+=n; gr.append((f'{a:x}',ims))
    if gr: sheet(gr,f'{Z}_sheets/{name}.png')
    return f'{name} ids {ids} gfx {g:x} size {len(G):x} animations {len(gr)} frames {f}'+(f' (movements borrowed from {B[SHARE[g]][1][0]:03d})' if g in SHARE else '')
if __name__=='__main__':
    shutil.rmtree(Z,ignore_errors=True); os.makedirs(Z+'_sheets')      # this script's own folder
    with ProcessPoolExecutor(4) as p: R=list(p.map(one,K,chunksize=2))
    open(Z+'../sprites.log','w').write('\n'.join(R)); print(len(R),'blocks',sum(int(r.split('animations ')[1].split()[0]) for r in R),'animations',sum(int(r.split('frames ')[1].split()[0]) for r in R),'frames'); print('\n'.join(r for r in R if 'animations 0' in r or 'borrowed' in r))

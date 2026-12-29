"""Fusion's Samus: finds every run of {top picture, legs picture, layout, time} -> out_fusion/samus/"""
import mfrom,os,sys
from mfrom import *
from rip_sprites import tiles,compose,bounds,sheet
from rip_fusion_sprites_lib import oam
u=zmrom.u32; R=ROM; P=lambda v:0x8000000<v<0x8800000
def gok(v): a=v-0x8000000; return P(v) and R[a]<=32 and R[a+1]<=R[a]+2
def fr(a): return gok(u(a)) and gok(u(a+4)) and P(u(a+8)) and u(a+8)%2==0 and 0<zmrom.u16(u(a+8)-0x8000000)<=24 and 0<u(a+12)<256
def runs():
    a=0x200000; r=[]
    while a<0x7A0000:
        if fr(a):
            s=a
            while fr(a): a+=16
            if u(a)==u(a+4)==u(a+8)==0: r.append((s,(a-s)//16))
        else: a+=4
    return r
if __name__=='__main__':
    r=runs(); print(len(r),sum(n for _,n in r),[(hex(a),n) for a,n in r[:5]],[hex(a) for a,_ in r[::40]])
    SU={'fusion_suit':0x28DD7C,'varia_suit':0x28DD9C,'gravity_suit':0x28DDBC,'omega_suit':0x28DDDC}
    gr={s:[] for s in SU}; [os.makedirs('R:/GameDev/SuperMetroidRebirth/pulled/fusion/samus/'+s,exist_ok=True) for s in SU]
    for a,n in r:
        l=[]
        for k in range(n):
            v=bytearray(0x1000)
            for g,at in ((u(a+16*k),0),(u(a+16*k+4),0x280)):
                g-=0x8000000; x,y=R[g],R[g+1]; g+=2; v[at:at+x*32]=R[g:g+x*32]; v[at+0x400:at+0x400+y*32]=R[g+x*32:g+(x+y)*32]
            l.append((bytes(v[:0x1000]),oam(u(a+16*k+8)-0x8000000)))
        bx=bounds([e for _,e in l])
        for s,c in SU.items():
            ims=[compose(e,tiles(v,pal(c,16)*3),bx,0,0) for v,e in l]; gr[s].append((f'{a:x}',ims))
            for k,im in enumerate(ims): im.save(f'R:/GameDev/SuperMetroidRebirth/pulled/fusion/samus/{s}/{a:x}_{k:02d}.png')
    for s in SU: sheet(gr[s],f'R:/GameDev/SuperMetroidRebirth/pulled/fusion/samus/_sheets/{s}.png')
